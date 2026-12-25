"""Scaled-Dirichlet partial membership model: MCMC and membership-marginal WAIC (paper s. 1-2).

The latent Dirichlet vectors are written as normalised gamma variables,
U_ik = g_ik / sum_h g_ih with g_ik ~ Gamma(a_k, 1), so that
tau_ik = rho_k g_ik / sum_h rho_h g_ih (paper Eq. 1).
"""

import math
from concurrent.futures import ThreadPoolExecutor

import numba
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.special import logsumexp

from src import config

LOG_G_FLOOR = -300.0  # keeps exp(log g) representable


def zero_sum_basis(n_months: int) -> np.ndarray:
    """J x (J-1) matrix B with orthonormal columns that each sum to zero (paper s. 2.1)."""
    contrasts = np.vstack([np.ones(n_months - 1), -np.eye(n_months - 1)])
    basis, _ = np.linalg.qr(contrasts)
    return basis


@numba.njit(cache=True)
def _fit_state(log_g, rho, gram, cross, tau, v):
    """Fill tau and v = G tau; return (total weight, b'tau, tau'G tau).

    With G = Lambda Lambda' and b = Lambda z, the residual sum of squares of a fund
    is z'z - 2 b'tau + tau'G tau, so a proposal for one weight costs O(1).
    """
    k_num = log_g.shape[0]
    total = 0.0
    for k in range(k_num):
        tau[k] = rho[k] * math.exp(log_g[k])
        total += tau[k]
    bt = 0.0
    for k in range(k_num):
        tau[k] /= total
        bt += cross[k] * tau[k]
    tgt = 0.0
    for k in range(k_num):
        acc = 0.0
        for h in range(k_num):
            acc += gram[k, h] * tau[h]
        v[k] = acc
        tgt += tau[k] * acc
    return total, bt, tgt


@numba.njit(cache=True)
def _update_memberships(zz, cross, gram, q, a, rho, log_g, step, adapt, target):
    """Random-walk Metropolis on each log g_ik."""
    n, k_num = log_g.shape
    tau, v = np.empty(k_num), np.empty(k_num)
    spare_tau, spare_v = np.empty(k_num), np.empty(k_num)
    for i in range(n):
        total, bt, tgt = _fit_state(log_g[i], rho, gram, cross[i], tau, v)
        ss = zz[i] - 2.0 * bt + tgt
        for k in range(k_num):
            current = log_g[i, k]
            proposal = current + step[i, k] * np.random.standard_normal()
            accepted = 0.0
            if proposal > LOG_G_FLOOR and proposal < 50.0:
                d = rho[k] * (math.exp(proposal) - math.exp(current)) / total
                scale = 1.0 + d
                if scale > 1e-6:
                    new_ss = (
                        zz[i]
                        - 2.0 * (bt + d * cross[i, k]) / scale
                        + (tgt + 2.0 * d * v[k] + d * d * gram[k, k]) / (scale * scale)
                    )
                else:  # the dominant weight is being removed: avoid cancellation
                    log_g[i, k] = proposal
                    _, new_bt, new_tgt = _fit_state(log_g[i], rho, gram, cross[i], spare_tau, spare_v)
                    log_g[i, k] = current
                    new_ss = zz[i] - 2.0 * new_bt + new_tgt
                log_ratio = (
                    a[k] * (proposal - current)
                    - (math.exp(proposal) - math.exp(current))
                    - 0.5 * q[i] * (new_ss - ss)
                )
                if math.log(np.random.random()) < log_ratio:
                    log_g[i, k] = proposal
                    accepted = 1.0
                    total, bt, tgt = _fit_state(log_g[i], rho, gram, cross[i], tau, v)
                    ss = zz[i] - 2.0 * bt + tgt
            if adapt > 0.0:
                step[i, k] = min(max(step[i, k] * math.exp(adapt * (accepted - target)), 1e-3), 20.0)


@numba.njit(cache=True)
def _update_shapes(log_g, a, step, adapt, target, prior_shape, prior_rate):
    """Metropolis on log a_k given U, then redraw the gamma totals given the new shapes."""
    n, k_num = log_g.shape
    log_u = np.empty((n, k_num))
    for i in range(n):
        top = np.max(log_g[i])
        log_u[i] = log_g[i] - top - np.log(np.sum(np.exp(log_g[i] - top)))
    sums = np.zeros(k_num)
    for i in range(n):
        sums += log_u[i]
    total_shape = a.sum()
    for k in range(k_num):
        proposal = a[k] * np.exp(step[k] * np.random.standard_normal())
        new_total = total_shape - a[k] + proposal
        log_ratio = (
            n * (math.lgamma(new_total) - math.lgamma(total_shape))
            - n * (math.lgamma(proposal) - math.lgamma(a[k]))
            + (proposal - a[k]) * sums[k]
            # Gamma(shape, rate) prior and the Jacobian of the log transform.
            + prior_shape * np.log(proposal / a[k])
            - prior_rate * (proposal - a[k])
        )
        accepted = 0.0
        if proposal > 1e-4 and np.log(np.random.random()) < log_ratio:
            a[k], total_shape, accepted = proposal, new_total, 1.0
        if adapt > 0.0:
            step[k] = min(max(step[k] * np.exp(adapt * (accepted - target)), 1e-3), 5.0)
    for i in range(n):
        scale = np.log(max(np.random.gamma(total_shape, 1.0), 1e-300))
        for k in range(k_num):
            log_g[i, k] = max(log_u[i, k] + scale, LOG_G_FLOOR)


@numba.njit(cache=True)
def _sum_squares(zz, cross, gram, log_g, rho):
    """Residual sum of squares of every fund, with the per-fund quantities behind it."""
    n, k_num = log_g.shape
    ss, totals, bt, tgt = np.empty(n), np.empty(n), np.empty(n), np.empty(n)
    v = np.empty((n, k_num))
    tau = np.empty(k_num)
    for i in range(n):
        totals[i], bt[i], tgt[i] = _fit_state(log_g[i], rho, gram, cross[i], tau, v[i])
        ss[i] = zz[i] - 2.0 * bt[i] + tgt[i]
    return ss, totals, bt, tgt, v


@numba.njit(cache=True)
def _update_scales(zz, cross, gram, q, a, log_g, log_rho, step, joint_step, adapt, target, prior_sd):
    """Metropolis on log rho_k (k < K) and a joint (rho_k c, g_ik / c) move that keeps tau fixed."""
    n, k_num = log_g.shape
    rho = np.exp(log_rho)
    ss, totals, bt, tgt, v = _sum_squares(zz, cross, gram, log_g, rho)
    for k in range(k_num - 1):
        proposal = log_rho[k] + step[k] * np.random.standard_normal()
        log_ratio = -0.5 * (proposal**2 - log_rho[k] ** 2) / prior_sd**2
        valid = True
        for i in range(n):
            d = (math.exp(proposal) - math.exp(log_rho[k])) * math.exp(log_g[i, k]) / totals[i]
            scale = 1.0 + d
            if scale <= 1e-6:
                valid = False  # would remove almost all of a fund's weight
                break
            new_ss = (
                zz[i]
                - 2.0 * (bt[i] + d * cross[i, k]) / scale
                + (tgt[i] + 2.0 * d * v[i, k] + d * d * gram[k, k]) / (scale * scale)
            )
            log_ratio -= 0.5 * q[i] * (new_ss - ss[i])
        accepted = 0.0
        if valid and math.log(np.random.random()) < log_ratio:
            log_rho[k], accepted = proposal, 1.0
            rho = np.exp(log_rho)
            ss, totals, bt, tgt, v = _sum_squares(zz, cross, gram, log_g, rho)
        if adapt > 0.0:
            step[k] = min(max(step[k] * np.exp(adapt * (accepted - target)), 1e-3), 5.0)

        shift = joint_step[k] * np.random.standard_normal()
        proposal = log_rho[k] + shift
        log_ratio = -0.5 * (proposal**2 - log_rho[k] ** 2) / prior_sd**2
        inside = True
        for i in range(n):
            if log_g[i, k] - shift <= LOG_G_FLOOR:
                inside = False
                break
            log_ratio += -a[k] * shift - np.exp(log_g[i, k]) * (np.exp(-shift) - 1.0)
        accepted = 0.0
        if inside and np.log(np.random.random()) < log_ratio:
            log_rho[k], accepted = proposal, 1.0
            rho = np.exp(log_rho)
            for i in range(n):
                log_g[i, k] -= shift
                totals[i] = np.sum(rho * np.exp(log_g[i]))
        if adapt > 0.0:
            joint_step[k] = min(max(joint_step[k] * np.exp(adapt * (accepted - target)), 1e-3), 5.0)


@numba.njit(cache=True)
def _run_chain(z, basis, k_num, n_iter, burn, thin, seed, steps, priors, target, init_tau):
    """One chain; returns the retained draws (beta, a, log rho, tau, q, log-likelihood)."""
    np.random.seed(seed)
    n, n_months = z.shape
    dims = n_months - 1
    prior_a_shape, prior_a_rate, prior_rho_sd, prior_q_shape, prior_q_rate, prior_beta_sd = priors
    y = z @ basis
    zz = np.empty(n)
    for i in range(n):
        zz[i] = np.sum(z[i] ** 2)

    a = np.ones(k_num)
    log_rho = np.zeros(k_num)
    log_g = np.empty((n, k_num))
    q = np.empty(n)
    lam_start = np.linalg.lstsq(init_tau, z)[0]
    for i in range(n):
        for k in range(k_num):
            # Gamma latents with mean sum K, proportional to the starting memberships.
            log_g[i, k] = np.log(k_num * init_tau[i, k] + 0.01)
        residual = z[i] - init_tau[i] @ lam_start
        q[i] = 1.0 / max(np.var(residual), 1e-2)
    lam = np.zeros((k_num, n_months))
    step_g = np.full((n, k_num), steps[0])
    step_a = np.full(k_num, steps[1])
    step_rho = np.full(k_num, steps[2])
    joint_step = np.full(k_num, steps[2])

    keep = (n_iter - burn) // thin
    out_beta = np.empty((keep, k_num, dims))
    out_a = np.empty((keep, k_num))
    out_log_rho = np.empty((keep, k_num))
    out_tau = np.empty((keep, n, k_num))
    out_q = np.empty((keep, n))
    out_loglik = np.empty(keep)
    tau = np.empty((n, k_num))

    for it in range(n_iter):
        adapt = (it + 1.0) ** -0.6 if it < burn else 0.0
        rho = np.exp(log_rho)
        for i in range(n):
            weight = rho * np.exp(log_g[i])
            tau[i] = weight / weight.sum()

        # Profile coefficients: b_d | rest ~ N_K(V T'Q y_d, V) (paper footnote 2).
        weighted = np.empty_like(tau)
        for i in range(n):
            weighted[i] = q[i] * tau[i]
        precision = tau.T @ weighted + np.eye(k_num) / prior_beta_sd**2
        chol = np.linalg.cholesky(precision)
        mean = np.linalg.solve(precision, weighted.T @ y)
        noise = np.empty((k_num, dims))
        for k in range(k_num):
            for d in range(dims):
                noise[k, d] = np.random.standard_normal()
        beta = mean + np.linalg.solve(chol.T, noise)
        lam = beta @ basis.T

        gram = lam @ lam.T
        cross = z @ lam.T
        _update_memberships(zz, cross, gram, q, a, rho, log_g, step_g, adapt, target)
        _update_shapes(log_g, a, step_a, adapt, target, prior_a_shape, prior_a_rate)
        _update_scales(zz, cross, gram, q, a, log_g, log_rho, step_rho, joint_step, adapt, target, prior_rho_sd)

        rho = np.exp(log_rho)
        ss = _sum_squares(zz, cross, gram, log_g, rho)[0]
        for i in range(n):
            q[i] = np.random.gamma(prior_q_shape + dims / 2.0, 1.0 / (prior_q_rate + ss[i] / 2.0))

        if it >= burn and (it - burn + 1) % thin == 0:
            s = (it - burn + 1) // thin - 1
            out_beta[s] = beta
            out_a[s] = a
            out_log_rho[s] = log_rho
            loglik = 0.0
            for i in range(n):
                weight = rho * np.exp(log_g[i])
                out_tau[s, i] = weight / weight.sum()
                out_q[s, i] = q[i]
                loglik += 0.5 * dims * np.log(q[i] / (2.0 * np.pi)) - 0.5 * q[i] * ss[i]
            out_loglik[s] = loglik
    return out_beta, out_a, out_log_rho, out_tau, out_q, out_loglik


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection of each row of ``v`` onto the probability simplex."""
    ordered = -np.sort(-v, axis=1)
    cumulative = np.cumsum(ordered, axis=1) - 1.0
    support = (ordered - cumulative / np.arange(1, v.shape[1] + 1) > 0).sum(axis=1)
    threshold = cumulative[np.arange(len(v)), support - 1] / support
    return np.clip(v - threshold[:, None], 0.0, None)


def archetypal_memberships(z: np.ndarray, n_patterns: int, seed: int) -> np.ndarray:
    """Simplex-constrained least-squares memberships, the starting point of a chain.

    Minimises ||z - tau lambda||^2 by alternating a least-squares update of the
    patterns with projected-gradient steps on the memberships, from random starts.
    Chains started from random memberships can stay in minor posterior modes.
    """
    rng = np.random.default_rng(seed)
    best_rss, best_tau = np.inf, None
    for _ in range(config.INIT_STARTS):
        tau = rng.dirichlet(np.ones(n_patterns), size=len(z))
        for _ in range(config.INIT_ITERATIONS):
            lam = np.linalg.lstsq(tau, z, rcond=None)[0]
            step = 1.0 / np.linalg.eigvalsh(lam @ lam.T)[-1]
            for _ in range(3):
                tau = _project_simplex(tau - step * (tau @ lam - z) @ lam.T)
        rss = ((tau @ lam - z) ** 2).sum()
        if rss < best_rss:
            best_rss, best_tau = rss, tau
    return best_tau


def run_chain(
    z: np.ndarray, n_patterns: int, seed: int, n_iter: int = config.N_ITERATIONS,
    burn: int = config.N_BURN_IN, thin: int = config.THIN,
) -> dict:
    """Run one MCMC chain on centred returns ``z`` (funds x months, percentage points)."""
    z = np.ascontiguousarray(z, dtype=float)
    if z.ndim != 2 or n_patterns < 2 or not np.allclose(z.mean(axis=1), 0.0, atol=1e-8):
        raise ValueError("z must be a funds x months matrix with centred rows, and K >= 2")
    basis = np.ascontiguousarray(zero_sum_basis(z.shape[1]))
    steps = (config.STEP_LOG_GAMMA, config.STEP_LOG_A, config.STEP_LOG_RHO)
    priors = (
        config.PRIOR_A_SHAPE, config.PRIOR_A_RATE, config.PRIOR_LOG_RHO_SD,
        config.PRIOR_Q_SHAPE, config.PRIOR_Q_RATE, config.PRIOR_BETA_SD,
    )
    init_tau = np.ascontiguousarray(archetypal_memberships(z, n_patterns, seed))
    beta, a, log_rho, tau, q, loglik = _run_chain(
        z, basis, n_patterns, n_iter, burn, thin, seed, steps, priors, config.TARGET_ACCEPTANCE, init_tau
    )
    return {"lambda": beta @ basis.T, "a": a, "rho": np.exp(log_rho), "tau": tau, "q": q, "loglik": loglik}


def combine_chains(chains: list[dict]) -> dict:
    """Stack chains (draw order: chain 0, chain 1, ...) and add a ``chain`` label per draw."""
    draws = {key: np.concatenate([chain[key] for chain in chains]) for key in chains[0]}
    draws["chain"] = np.repeat(np.arange(len(chains)), [len(chain["loglik"]) for chain in chains])
    return draws


def align_labels(draws: dict) -> dict:
    """Permute profile labels to the highest-likelihood draw (paper s. 2.2).

    Each draw takes the permutation minimising sum_k sum_j (lambda_pi(k)j -
    lambda_ref_kj)^2 (a linear assignment) and rho is rescaled so rho_K = 1.
    """
    reference = draws["lambda"][np.argmax(draws["loglik"])]
    aligned = {key: value.copy() for key, value in draws.items()}
    for s, profiles in enumerate(draws["lambda"]):
        cost = ((profiles[:, None, :] - reference[None, :, :]) ** 2).sum(axis=2)
        rows, columns = linear_sum_assignment(cost)
        order = np.empty(len(reference), dtype=int)
        order[columns] = rows
        aligned["lambda"][s] = profiles[order]
        aligned["a"][s] = draws["a"][s][order]
        aligned["rho"][s] = draws["rho"][s][order] / draws["rho"][s][order][-1]
        aligned["tau"][s] = draws["tau"][s][:, order]
    return aligned


@numba.njit(cache=True, nogil=True)
def _marginal_draw(z, lam, q, a, rho, centres, concentration, n_samples, n_prior, seed):
    """Log marginal likelihood of every fund for one posterior draw (importance sampling).

    The proposal is a defensive mixture of the prior Dirichlet(a) and one
    Dirichlet(a + c_m * u_m) kernel around each of the fund's posterior latent
    vectors u_m (``centres``: funds x M x K), sampled in equal strata.
    """
    np.random.seed(seed)
    n, n_months = z.shape
    k_num = a.shape[0]
    n_kernels = centres.shape[1]
    per_kernel = (n_samples - n_prior) // n_kernels
    total_samples = n_prior + per_kernel * n_kernels
    log_prior_const = math.lgamma(a.sum())
    for k in range(k_num):
        log_prior_const -= math.lgamma(a[k])
    prior_share = n_prior / total_samples
    kernel_share = per_kernel / total_samples
    out = np.empty(n)
    tilt = np.empty((k_num, n_kernels))
    base = np.empty(n_kernels)
    log_prior_share = np.log(prior_share) if prior_share > 0.0 else -np.inf
    values = np.empty(total_samples)
    log_u = np.empty(k_num)
    shape = np.empty(k_num)
    weight = np.empty(k_num)
    terms = np.empty(n_kernels + 1)
    gram = lam @ lam.T
    for i in range(n):
        cross = lam @ z[i]
        zz = z[i] @ z[i]
        for m in range(n_kernels):
            total = 0.0
            for k in range(k_num):
                tilt[k, m] = concentration[m] * centres[i, m, k]
                total += a[k] + tilt[k, m]
            # log share * density ratio kernel / prior = base + tilt . log u
            base[m] = np.log(kernel_share) + math.lgamma(total) - log_prior_const
            for k in range(k_num):
                base[m] -= math.lgamma(a[k] + tilt[k, m])
        for r in range(total_samples):
            kernel = -1 if r < n_prior else (r - n_prior) // per_kernel
            for k in range(k_num):
                shape[k] = a[k] if kernel < 0 else a[k] + tilt[k, kernel]
            top = -np.inf
            for k in range(k_num):
                # Gamma(s) = Gamma(s + 1) * U^(1/s), in logs to avoid underflow for small shapes.
                log_u[k] = np.log(np.random.gamma(shape[k] + 1.0, 1.0)) + np.log(1.0 - np.random.random()) / shape[k]
                top = max(top, log_u[k])
            norm = 0.0
            for k in range(k_num):
                norm += np.exp(log_u[k] - top)
            total = 0.0
            for k in range(k_num):
                log_u[k] -= top + np.log(norm)
                weight[k] = rho[k] * np.exp(log_u[k])
                total += weight[k]
            ss = zz
            for k in range(k_num):
                quadratic = 0.0
                for h in range(k_num):
                    quadratic += gram[k, h] * weight[h]
                ss += weight[k] / total * (quadratic / total - 2.0 * cross[k])
            # Mixture density relative to the prior Dirichlet(a).
            terms[0] = log_prior_share
            for m in range(n_kernels):
                terms[m + 1] = base[m]
            for k in range(k_num):
                for m in range(n_kernels):
                    terms[m + 1] += tilt[k, m] * log_u[k]
            peak = terms.max()
            mixture = 0.0
            for m in range(n_kernels + 1):
                mixture += np.exp(terms[m] - peak)
            values[r] = -0.5 * q[i] * ss - peak - np.log(mixture)
        peak = values.max()
        out[i] = peak + np.log(np.mean(np.exp(values - peak))) + 0.5 * (n_months - 1) * np.log(q[i] / (2.0 * np.pi))
    return out


def latent_dirichlet(tau: np.ndarray, rho: np.ndarray) -> np.ndarray:
    """Invert Eq. 1: latent Dirichlet vectors U of memberships tau (draws x funds x K)."""
    u = tau / rho[:, None, :]
    return u / u.sum(axis=2, keepdims=True)


def marginal_loglik(
    z: np.ndarray, draws: dict, n_samples: int = config.WAIC_SAMPLES, seed: int = config.SEED,
    n_threads: int = config.N_THREADS, indices: np.ndarray | None = None,
) -> np.ndarray:
    """log f_i^m(s): each fund's likelihood averaged over its membership prior, draws x funds.

    The integral over tau ~ ScaledDirichlet(a, rho) is estimated by importance
    sampling; shared parameters and the residual precision q_i stay fixed at the draw.
    ``indices`` restricts the evaluation to some draws (default: all), with the
    same proposal kernels.
    """
    u = latent_dirichlet(draws["tau"], draws["rho"])
    chain = draws.get("chain", np.zeros(len(u), dtype=int))
    # Kernels come from the same chain as the draw, so they sit on its posterior mode.
    centres = {}
    for label in np.unique(chain):
        members = np.flatnonzero(chain == label)
        picks = members[np.linspace(0, len(members) - 1, min(config.WAIC_KERNELS, len(members))).round().astype(int)]
        centres[label] = np.ascontiguousarray(u[picks].transpose(1, 0, 2))
    n_prior = int(round(config.WAIC_PRIOR_FRACTION * n_samples))

    def one(s: int) -> np.ndarray:
        kernels = centres[chain[s]]
        concentration = np.resize(np.asarray(config.WAIC_CONCENTRATIONS, dtype=float), kernels.shape[1])
        return _marginal_draw(
            z, draws["lambda"][s], draws["q"][s], draws["a"][s], draws["rho"][s],
            kernels, concentration, n_samples, n_prior, seed + s,
        )

    with ThreadPoolExecutor(n_threads) as pool:
        return np.stack(list(pool.map(one, range(len(u)) if indices is None else indices)))


def waic(log_likelihood: np.ndarray, noise_variance: np.ndarray | None = None) -> dict:
    """WAIC on the deviance scale from a draws x funds matrix of log likelihoods.

    ``noise_variance`` is the Monte Carlo variance of each fund's estimated log
    likelihood; it inflates the across-draw variance and is removed from the penalty.
    """
    if log_likelihood.ndim != 2 or len(log_likelihood) < 2:
        raise ValueError("need at least two draws")
    lppd = (logsumexp(log_likelihood, axis=0) - np.log(len(log_likelihood))).sum()
    variance = log_likelihood.var(axis=0, ddof=1)
    if noise_variance is not None:
        variance = np.clip(variance - noise_variance, 0.0, None)
    penalty = variance.sum()
    return {"waic": float(-2.0 * (lppd - penalty)), "lppd": float(lppd), "penalty": float(penalty)}


def membership_waic(z: np.ndarray, draws: dict, n_threads: int = config.N_THREADS) -> dict:
    """Membership-marginal WAIC, with the importance-sampling noise measured on replicated draws."""
    log_likelihood = marginal_loglik(z, draws, n_threads=n_threads)
    replicated = np.arange(0, len(log_likelihood), config.WAIC_REPLICATE_EVERY)
    second = marginal_loglik(z, draws, seed=config.SEED + 10_000_019, n_threads=n_threads, indices=replicated)
    noise_variance = 0.5 * ((log_likelihood[replicated] - second) ** 2).mean(axis=0)
    score = waic(log_likelihood, noise_variance)
    score["noise_penalty"] = float(noise_variance.sum())
    return score
