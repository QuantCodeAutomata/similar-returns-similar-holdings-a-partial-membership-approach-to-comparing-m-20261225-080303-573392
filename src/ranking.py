"""Peer ranking, least-similar selection and portfolio concentration (paper s. 4 and Appendix D).

All functions take square arrays over the same fund order: ``scores[i, j]`` is the
similarity of peer j to focal fund i and ``overlap[i, j]`` the later holdings
overlap H, NaN where the pair is not eligible.
"""

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from src import config


def _peers(scores: np.ndarray, overlap: np.ndarray):
    """Yield (focal index, peer indices, rounded scores, overlaps) for funds with eligible peers."""
    if scores.shape != overlap.shape or scores.shape[0] != scores.shape[1]:
        raise ValueError("scores and overlap must be square matrices of the same size")
    eligible = ~np.isnan(overlap)
    np.fill_diagonal(eligible, False)
    for i in range(len(overlap)):
        peers = np.flatnonzero(eligible[i])
        if len(peers):
            values = np.round(scores[i, peers], config.TIE_DECIMALS)
            if np.isnan(values).any():
                raise ValueError("an eligible pair has no similarity score")
            yield i, peers, values, np.round(overlap[i, peers], config.TIE_DECIMALS)


def _greater(values: np.ndarray) -> np.ndarray:
    """Matrix of sign(values[a] - values[b])."""
    return np.sign(values[:, None] - values[None, :])


def pairwise_accuracy(scores: np.ndarray, overlap: np.ndarray, drop_ties_in: tuple[np.ndarray, ...] = ()) -> float:
    """Ordering accuracy in percent (Eq. 6): 1 / 0.5 / 0 per comparison, equal weight per focal fund.

    ``drop_ties_in`` lists score matrices; comparisons in which any of them ties
    the two peers are removed (the paper's tie robustness check).
    """
    per_fund = []
    for i, peers, values, truth in _peers(scores, overlap):
        comparisons = _greater(truth) > 0  # (a, b) with H_a > H_b
        for other in drop_ties_in:
            tied = np.round(other[i, peers], config.TIE_DECIMALS)
            comparisons &= tied[:, None] != tied[None, :]
        count = comparisons.sum()
        if count:
            credit = (_greater(values) + 1.0) / 2.0
            per_fund.append(credit[comparisons].sum() / count)
    return 100.0 * float(np.mean(per_fund))


def spearman(scores: np.ndarray, overlap: np.ndarray) -> float:
    """Mean over focal funds of the Spearman correlation between scores and later overlap.

    A focal fund whose peers all share one score has no ordering and contributes 0,
    the expectation of a random ordering.
    """
    per_fund = []
    for _, _, values, truth in _peers(scores, overlap):
        if len(values) < 2 or np.ptp(truth) == 0:
            continue
        if np.ptp(values) == 0:
            per_fund.append(0.0)
        else:
            per_fund.append(np.corrcoef(rankdata(values), rankdata(truth))[0, 1])
    return float(np.mean(per_fund))


def top_x_overlap(scores: np.ndarray, overlap: np.ndarray, x: int) -> float:
    """Mean later overlap (percent) of the x highest-ranked peers.

    Ties at the cut are resolved by averaging over all shortlists with equal
    weight, which gives each tied peer the mean overlap of the tied group.
    """
    per_fund = []
    for _, _, values, truth in _peers(scores, overlap):
        k = min(x, len(values))
        threshold = np.sort(values)[::-1][k - 1]
        above, tied = values > threshold, values == threshold
        total = truth[above].sum() + (k - above.sum()) * truth[tied].mean()
        per_fund.append(total / k)
    return 100.0 * float(np.mean(per_fund))


def evaluate_ranking(scores: np.ndarray, overlap: np.ndarray) -> dict:
    """Accuracy, Spearman correlation and top-x overlaps of one method."""
    result = {"accuracy": pairwise_accuracy(scores, overlap), "spearman": spearman(scores, overlap)}
    result.update({f"top{x}": top_x_overlap(scores, overlap, x) for x in config.TOP_X})
    return result


def eligible_counts(overlap: np.ndarray) -> tuple[int, int]:
    """(focal funds with at least one eligible peer, unordered eligible pairs)."""
    eligible = ~np.isnan(overlap)
    np.fill_diagonal(eligible, False)
    return int(eligible.any(axis=1).sum()), int(np.triu(eligible, 1).sum())


def least_similar(scores: np.ndarray, overlap: np.ndarray) -> dict[int, np.ndarray]:
    """L_i for every focal fund: all eligible peers sharing the lowest score."""
    return {i: peers[values == values.min()] for i, peers, values, _ in _peers(scores, overlap)}


def selected_means(selection: dict[int, np.ndarray], values: np.ndarray) -> pd.Series:
    """Per focal fund, the mean of ``values[i, j]`` over its selected peers j."""
    return pd.Series({i: values[i, peers].mean() for i, peers in selection.items()})


def concentration(weights: np.ndarray, omega: float) -> np.ndarray:
    """C[i, j] = sum_g (omega w_ig + (1 - omega) w_jg)^2 for every pair (Appendix D.1)."""
    if not 0.0 <= omega <= 1.0:
        raise ValueError("omega must lie in [0, 1]")
    gram = weights @ weights.T
    own = np.diag(gram)
    return omega**2 * own[:, None] + (1.0 - omega) ** 2 * own[None, :] + 2.0 * omega * (1.0 - omega) * gram


def percentile_of_ranks(scores: np.ndarray, overlap: np.ndarray) -> np.ndarray:
    """p = 100 (|P_i| - R + 0.5) / |P_i| (Eq. 7); R = 1 for the most similar peer, ties averaged."""
    result = np.full(overlap.shape, np.nan)
    for i, peers, values, _ in _peers(scores, overlap):
        rank = rankdata(-values)
        result[i, peers] = 100.0 * (len(peers) - rank + 0.5) / len(peers)
    return result
