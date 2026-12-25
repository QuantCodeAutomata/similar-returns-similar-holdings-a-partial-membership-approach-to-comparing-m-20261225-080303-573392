"""Held-out funds' membership weights given the development profiles (paper s. 3.4)."""

import numba
import numpy as np

from src import config

LOG_G_FLOOR = -300.0


@numba.njit(cache=True)
def _sample_fund(z, lam, a, rho, power, m_draws, burn, thin, step0, target, out):
    """Metropolis draws of one fund's tau under each development draw s (out: s x m x K).

    The state is log g with g_k ~ Gamma(a_k, 1) a priori, which gives tau the
    scaled-Dirichlet prior; the target multiplies it by (2 + S(tau)/2)^-power.
    """
    n_draws, k_num = a.shape
    for s in range(n_draws):
        log_g = np.empty(k_num)
        for k in range(k_num):
            log_g[k] = np.log(np.random.gamma(a[s, k] + 1.0, 1.0)) + np.log(np.random.random()) / a[s, k]
            log_g[k] = max(log_g[k], -30.0)
        step = np.full(k_num, step0)
        weight = rho[s] * np.exp(log_g)
        total = weight.sum()
        mu = weight @ lam[s] / total
        log_target = -power * np.log(2.0 + 0.5 * np.sum((z - mu) ** 2))
        for sweep in range(burn + m_draws * thin):
            adapt = (sweep + 1.0) ** -0.6 if sweep < burn else 0.0
            for k in range(k_num):
                proposal = log_g[k] + step[k] * np.random.standard_normal()
                accepted = 0.0
                if LOG_G_FLOOR < proposal < 50.0:
                    delta = rho[s, k] * (np.exp(proposal) - np.exp(log_g[k]))
                    new_total = total + delta
                    if new_total > 0.0:
                        new_mu = (mu * total + delta * lam[s, k]) / new_total
                        new_target = -power * np.log(2.0 + 0.5 * np.sum((z - new_mu) ** 2))
                        log_ratio = (
                            a[s, k] * (proposal - log_g[k])
                            - (np.exp(proposal) - np.exp(log_g[k]))
                            + new_target
                            - log_target
                        )
                        if np.log(np.random.random()) < log_ratio:
                            log_g[k], mu, log_target, accepted = proposal, new_mu, new_target, 1.0
                            total = np.sum(rho[s] * np.exp(log_g))
                if adapt > 0.0:
                    step[k] = min(max(step[k] * np.exp(adapt * (accepted - target)), 1e-2), 20.0)
            # Joint move of all log g: the likelihood depends on g only through tau.
            shift = 0.5 * np.random.standard_normal()
            log_ratio = a[s].sum() * shift - np.exp(log_g).sum() * (np.exp(shift) - 1.0)
            if np.log(np.random.random()) < log_ratio:
                log_g += shift
                total *= np.exp(shift)
            done = sweep - burn + 1
            if done > 0 and done % thin == 0:
                weight = rho[s] * np.exp(log_g)
                out[s, done // thin - 1] = weight / weight.sum()


@numba.njit(cache=True, parallel=True)
def _sample_all(z, lam, a, rho, power, m_draws, burn, thin, step0, target, seed, out):
    for i in numba.prange(z.shape[0]):
        np.random.seed(seed + i)
        _sample_fund(z[i], lam, a, rho, power, m_draws, burn, thin, step0, target, out[i])


def select_draws(draws: dict, per_chain: int = config.HELDOUT_DRAWS_PER_CHAIN) -> np.ndarray:
    """Indices of ``per_chain`` evenly spaced retained draws from each chain."""
    selected = []
    for chain in np.unique(draws["chain"]):
        members = np.flatnonzero(draws["chain"] == chain)
        if len(members) < per_chain:
            raise ValueError(f"chain {chain} has {len(members)} draws, need {per_chain}")
        selected.append(members[np.linspace(0, len(members) - 1, per_chain).round().astype(int)])
    return np.concatenate(selected)


def sample_memberships(
    z: np.ndarray, draws: dict, per_chain: int = config.HELDOUT_DRAWS_PER_CHAIN, m_draws: int = config.HELDOUT_M,
    burn: int = config.HELDOUT_BURN_IN, thin: int = config.HELDOUT_THIN, seed: int = config.SEED,
) -> np.ndarray:
    """tau_i^(s,m) for centred held-out returns ``z``: array funds x S x M x K."""
    z = np.ascontiguousarray(z, dtype=float)
    if not np.allclose(z.mean(axis=1), 0.0, atol=1e-8):
        raise ValueError("returns must be centred")
    selected = select_draws(draws, per_chain)
    lam, a, rho = (np.ascontiguousarray(draws[key][selected]) for key in ("lambda", "a", "rho"))
    out = np.empty((len(z), len(selected), m_draws, a.shape[1]))
    # Posterior of q_i integrated out under Gamma(2, 2): exponent 2 + (J - 1) / 2 (paper s. 3.4).
    power = config.PRIOR_Q_SHAPE + (z.shape[1] - 1) / 2.0
    _sample_all(z, lam, a, rho, power, m_draws, burn, thin, config.HELDOUT_STEP, config.TARGET_ACCEPTANCE, seed, out)
    assert np.allclose(out.sum(axis=-1), 1.0)
    return out


def membership_overlap(tau: np.ndarray) -> np.ndarray:
    """Pairwise sum_k min(tau_ik, tau_i'k), averaged over the draws.

    ``tau`` is funds x draws x K; row d of every fund belongs to the same
    development draw, so weights are paired within draws.
    """
    n = tau.shape[0]
    scores = np.empty((n, n))
    for i in range(n):
        scores[i] = np.minimum(tau, tau[i]).sum(axis=2).mean(axis=1)
    return scores
