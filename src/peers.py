"""Similarity scores of fund pairs and the later-holdings evaluation sets (paper s. 3 and s. 4).

``period`` names a PM window of ``config.PM_WINDOWS`` and ``sample`` is
'development' or 'held_out'. Score and overlap matrices are indexed by ticker.
"""

from functools import lru_cache

import numpy as np
import pandas as pd

from src import cohort, config, fits, holdings, membership, sharpe, study

SAMPLES = ("development", "held_out")
MEASURES = holdings.MEASURES  # ('group', 'stock')
METHODS = ("pm", "sharpe", "signed_sharpe", "correlation", "random")


@lru_cache(maxsize=None)
def window_returns(period: str, sample: str) -> pd.DataFrame:
    """Raw monthly returns (percent) of the funds with a complete window."""
    window, decision_date = fits.window_of(period)
    return study.fund_panel(window, decision_date, sample)


@lru_cache(maxsize=None)
def style_scores(period: str, sample: str) -> dict[str, pd.DataFrame]:
    """Returns-only scores and ETF weights of one window (see ``sharpe.return_scores``)."""
    window, decision_date = fits.window_of(period)
    return sharpe.return_scores(window_returns(period, sample), study.etf_returns(window, decision_date))


def development_tau(period: str, n_patterns: int | None = None) -> np.ndarray:
    """Retained development memberships, funds x draws x K."""
    fit = fits.load_fit(period, n_patterns or fits.selected_k(period))
    assert list(fit["tickers"]) == list(window_returns(period, "development").index)
    return fit["tau"].transpose(1, 0, 2)


@lru_cache(maxsize=None)
def heldout_tau(period: str, n_patterns: int | None = None) -> np.ndarray:
    """Held-out memberships tau_i^(s,m), funds x (S*M) x K, cached outside the repository."""
    k_num = n_patterns or fits.selected_k(period)
    fit = fits.load_fit(period, k_num)
    z = cohort.centre(window_returns(period, "held_out")).to_numpy()
    path = config.CACHE_DIR / "pm" / f"heldout_{period}_K{k_num}.npz"
    if path.exists():
        with np.load(path) as stored:
            if (stored["z"].shape == z.shape and np.allclose(stored["z"], z, rtol=0, atol=1e-10)
                    and float(stored["waic"]) == fit["waic"]):
                return stored["tau"]
    tau = membership.sample_memberships(z, fit)
    tau = tau.reshape(len(z), -1, k_num)
    np.savez_compressed(path, z=z, tau=tau, waic=fit["waic"])
    return tau


@lru_cache(maxsize=None)
def pm_scores(period: str, sample: str, n_patterns: int | None = None) -> pd.DataFrame:
    """PM membership overlap averaged over draws (s_PM,dev or s_PM,test)."""
    tau = development_tau(period, n_patterns) if sample == "development" else heldout_tau(period, n_patterns)
    index = window_returns(period, sample).index
    return pd.DataFrame(membership.membership_overlap(tau), index=index, columns=index)


def ranking_scores(period: str, sample: str, n_patterns: int | None = None) -> dict[str, np.ndarray]:
    """Score matrices of the five ranking methods over ``window_returns(period, sample).index``."""
    styles = style_scores(period, sample)
    n = len(window_returns(period, sample))
    scores = {"pm": pm_scores(period, sample, n_patterns).to_numpy()}
    scores.update({name: styles[name].to_numpy() for name in ("sharpe", "signed_sharpe", "correlation")})
    scores["random"] = np.zeros((n, n))  # all peers tie: the tie rules give the random expectation
    return scores


def later_overlap(period: str, quarter: str, measure: str, sample: str) -> pd.DataFrame:
    """Eligible-pair later holdings overlap H (NaN = ineligible)."""
    return study.later_overlap(quarter, measure, sample, window_returns(period, sample).index)


def earlier_overlap(period: str, measure: str, sample: str) -> pd.DataFrame:
    """Overlap in the reports public at the period's decision date (paper s. 3.1.1)."""
    _, decision_date = fits.window_of(period)
    return study.earlier_overlap(decision_date, measure, sample, window_returns(period, sample).index)


def holdings_weights(period: str, quarter: str, measure: str, sample: str) -> np.ndarray:
    """Funds x keys later-holdings weights (zero rows for funds without a usable report)."""
    snapshot = holdings.snapshots_for_quarter(study.snapshots(), quarter)
    return holdings.weight_matrix(snapshot, window_returns(period, sample).index, measure)
