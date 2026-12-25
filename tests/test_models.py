"""Partial membership model, held-out sampler and Sharpe style fits (paper s. 1-3)."""

import numpy as np
import pandas as pd
import pytest

from src import membership, pm_model, sharpe


def test_zero_sum_basis_is_orthonormal_with_zero_column_sums():
    basis = pm_model.zero_sum_basis(30)
    assert basis.shape == (30, 29)
    assert np.allclose(basis.T @ basis, np.eye(29))
    assert np.allclose(basis.sum(axis=0), 0.0)
    centred = np.random.default_rng(0).normal(size=30)
    centred -= centred.mean()
    assert np.sum((basis.T @ centred) ** 2) == pytest.approx(np.sum(centred**2))


@pytest.fixture(scope="module")
def fitted_chains(synthetic_pm):
    returns, _, _ = synthetic_pm
    chains = [pm_model.run_chain(returns, 3, seed, n_iter=4000, burn=2000, thin=20) for seed in (1, 2)]
    return pm_model.align_labels(pm_model.combine_chains(chains))


def test_draws_respect_simplex_zero_sum_and_reference_scale(fitted_chains):
    draws = fitted_chains
    assert draws["tau"].shape == (200, 40, 3)
    assert np.all(draws["tau"] >= 0) and np.allclose(draws["tau"].sum(axis=2), 1.0)
    assert np.allclose(draws["lambda"].sum(axis=2), 0.0, atol=1e-8)
    assert np.allclose(draws["rho"][:, -1], 1.0)
    assert np.all(draws["a"] > 0) and np.all(draws["q"] > 0)


def test_sampler_recovers_fitted_returns_and_noise_precision(synthetic_pm, fitted_chains):
    returns, profiles, truth = synthetic_pm
    fitted = np.einsum("sik,skj->ij", fitted_chains["tau"], fitted_chains["lambda"]) / len(fitted_chains["tau"])
    assert np.sqrt(np.mean((fitted - truth @ profiles) ** 2)) < 0.4
    assert fitted_chains["q"].mean() == pytest.approx(1 / 0.5**2, rel=0.35)


def test_waic_prefers_true_number_of_patterns_over_too_few(synthetic_pm, fitted_chains):
    returns, _, _ = synthetic_pm
    too_few = pm_model.combine_chains([pm_model.run_chain(returns, 2, 3, n_iter=4000, burn=2000, thin=20)])
    scores = [
        pm_model.waic(pm_model.marginal_loglik(returns, draws, n_samples=600))["waic"]
        for draws in (too_few, fitted_chains)
    ]
    assert scores[1] < scores[0]


def test_waic_formula_on_known_matrix():
    log_likelihood = np.log(np.array([[0.2, 0.5], [0.4, 0.5]]))
    result = pm_model.waic(log_likelihood)
    assert result["lppd"] == pytest.approx(np.log(0.3) + np.log(0.5))
    assert result["penalty"] == pytest.approx(np.var(np.log([0.2, 0.4]), ddof=1))
    assert result["waic"] == pytest.approx(-2 * (result["lppd"] - result["penalty"]))


def test_align_labels_undoes_a_permutation():
    profiles = np.array([[1.0, -1.0, 0.0], [0.0, 2.0, -2.0], [-1.0, 0.0, 1.0]])
    order = [2, 0, 1]
    draws = {
        "lambda": np.stack([profiles, profiles[order]]), "a": np.array([[1.0, 2, 3], [3.0, 1, 2]]),
        "rho": np.array([[2.0, 4, 1], [1.0, 2, 4]]), "tau": np.array([[[0.1, 0.2, 0.7]], [[0.7, 0.1, 0.2]]]),
        "loglik": np.array([1.0, 0.0]),
    }
    aligned = pm_model.align_labels(draws)
    assert np.allclose(aligned["lambda"][1], profiles)
    assert np.allclose(aligned["a"][1], [1, 2, 3]) and np.allclose(aligned["rho"][1], [2, 4, 1])
    assert np.allclose(aligned["tau"][1], [[0.1, 0.2, 0.7]])


def test_held_out_sampler_finds_membership_of_a_single_pattern_fund(synthetic_pm):
    _, profiles, _ = synthetic_pm
    n_draws = 16
    draws = {
        "lambda": np.repeat(profiles[None], n_draws, axis=0), "a": np.full((n_draws, 3), 0.5),
        "rho": np.ones((n_draws, 3)), "chain": np.repeat(np.arange(4), 4),
    }
    truth = np.array([[1.0, 0.0, 0.0], [0.0, 0.5, 0.5]])
    returns = truth @ profiles
    tau = membership.sample_memberships(returns, draws, per_chain=2, m_draws=4, burn=300, thin=10)
    assert tau.shape == (2, 8, 4, 3)
    assert np.allclose(tau.mean(axis=(1, 2)), truth, atol=0.05)
    overlap = membership.membership_overlap(tau.reshape(2, 32, 3))
    assert np.allclose(np.diag(overlap), 1.0) and overlap[0, 1] < 0.1


def test_select_draws_takes_evenly_spaced_draws_from_each_chain():
    draws = {"chain": np.repeat(np.arange(4), 200)}
    selected = membership.select_draws(draws, 75)
    assert len(selected) == 300 and len(set(selected)) == 300
    assert all((draws["chain"][selected] == chain).sum() == 75 for chain in range(4))


def _factors() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    months = pd.period_range("2022-03", periods=30, freq="M")
    return pd.DataFrame(rng.normal(1.0, 4.0, (5, 30)), index=list("VWXYZ"), columns=months)


def test_long_only_weights_recover_a_mix_and_ignore_intercept():
    factors = _factors()
    funds = pd.DataFrame([0.7 * factors.loc["V"] + 0.3 * factors.loc["X"] + 2.0], index=["F"])
    weights = sharpe.style_weights(funds, factors, long_only=True)
    assert weights.loc["F", "V"] == pytest.approx(0.7, abs=1e-5)
    assert weights.loc["F", "X"] == pytest.approx(0.3, abs=1e-5)
    assert weights.min().min() >= 0 and weights.sum(axis=1).iloc[0] == pytest.approx(1.0)


def test_signed_weights_allow_short_positions_and_scores_have_expected_signs():
    factors = _factors()
    funds = pd.DataFrame(
        [1.5 * factors.loc["V"] - 0.5 * factors.loc["W"], factors.loc["Y"]], index=["F", "G"]
    )
    signed = sharpe.style_weights(funds, factors, long_only=False)
    assert signed.loc["F", "W"] == pytest.approx(-0.5, abs=1e-4)
    scores = sharpe.return_scores(funds, factors)
    assert np.allclose(np.diag(scores["sharpe"]), 1.0)
    assert (scores["signed_sharpe"].to_numpy() <= 1e-12).all()
    assert np.allclose(np.diag(scores["distance"]), 0.0) and (scores["distance"].to_numpy() <= 0).all()
    assert np.allclose(np.diag(scores["correlation"]), 1.0)
