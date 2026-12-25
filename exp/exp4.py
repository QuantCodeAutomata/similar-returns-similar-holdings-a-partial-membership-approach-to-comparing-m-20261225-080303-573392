"""Experiment 4: held-out membership weights and PM test similarity scores (paper s. 3.4 and s. 3.4.1)."""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, fits, membership, peers, reported, study

PERIODS = ("eval_2024", "eval_2025")
CASE_PAIRS = (  # (focal, peer, printed PM similarity, printed long-only Sharpe similarity), 2026 Q1
    ("SAGAX", "BPTRX", 0.489, None),
    ("GREIX", "STSEX", 0.169, 0.097),
)
# Largest posterior-mean membership weight (percent) of funds discussed in the paper, 2026 Q1.
CASE_LARGEST_WEIGHT = {"SAGAX": 70.0, "BPTRX": 31.7, "GREIX": 64.0, "STSEX": 54.0}


def point_estimates(period: str, n_patterns: int | None = None) -> pd.DataFrame:
    """Funds x K posterior-mean membership weights of the held-out funds."""
    tau = peers.heldout_tau(period, n_patterns)
    return pd.DataFrame(tau.mean(axis=1), index=peers.window_returns(period, "held_out").index)


def monte_carlo_agreement(period: str) -> tuple[float, float]:
    """Mean and largest absolute difference between pair scores from the two halves of the M draws."""
    tau = peers.heldout_tau(period)
    funds, _, k = tau.shape
    shaped = tau.reshape(funds, -1, config.HELDOUT_M, k)
    halves = [shaped[:, :, part].reshape(funds, -1, k) for part in np.array_split(np.arange(config.HELDOUT_M), 2)]
    first, second = (membership.membership_overlap(half) for half in halves)
    upper = np.triu_indices(funds, 1)
    difference = np.abs(first[upper] - second[upper])
    return float(difference.mean()), float(difference.max())


def summary_table() -> pd.DataFrame:
    """Sampler size, spread of the memberships and of the pair scores per decision date."""
    rows = []
    for period in PERIODS:
        tau = peers.heldout_tau(period)
        estimates = tau.mean(axis=1)
        scores = peers.pm_scores(period, "held_out").to_numpy()
        pairs = scores[np.triu_indices_from(scores, 1)]
        assert np.all(tau >= 0) and np.allclose(tau.sum(axis=2), 1.0)
        assert np.all((pairs >= -1e-12) & (pairs <= 1 + 1e-12))
        mean_gap, max_gap = monte_carlo_agreement(period)
        rows.append({
            "period": period, "K": fits.selected_k(period), "funds": len(tau),
            "draws_per_fund": tau.shape[1], "mean_largest_weight": float(estimates.max(axis=1).mean()),
            "mean_pair_score": float(pairs.mean()), "min_pair_score": float(pairs.min()),
            "max_pair_score": float(pairs.max()), "half_sample_score_gap": mean_gap,
            "half_sample_score_gap_max": max_gap,
        })
    return pd.DataFrame(rows)


def mean_weight_table() -> pd.DataFrame:
    """Mean membership weight per latent pattern in the development and held-out samples."""
    rows = []
    for period in PERIODS:
        development = peers.development_tau(period).mean(axis=(0, 1))
        held_out = peers.heldout_tau(period).mean(axis=(0, 1))
        rows += [
            {"period": period, "pattern": k + 1, "development_mean": d, "held_out_mean": h}
            for k, (d, h) in enumerate(zip(development, held_out))
        ]
    return pd.DataFrame(rows)


def case_table(n_patterns: int | None = None) -> pd.DataFrame:
    """Similarity scores and largest weights of the paper's example funds (decision date 2025)."""
    pm = peers.pm_scores("eval_2025", "held_out", n_patterns)
    sharpe = peers.style_scores("eval_2025", "held_out")["sharpe"]
    estimates = point_estimates("eval_2025", n_patterns)
    rows = []
    for focal, peer, paper_pm, paper_sharpe in CASE_PAIRS:
        rows.append(_case(f"{focal}/{peer}", "pm_similarity", pm.loc[focal, peer], paper_pm))
        if paper_sharpe is not None:
            rows.append(_case(f"{focal}/{peer}", "sharpe_similarity", sharpe.loc[focal, peer], paper_sharpe))
    for ticker, paper in CASE_LARGEST_WEIGHT.items():
        rows.append(_case(ticker, "largest_membership_pct", 100.0 * estimates.loc[ticker].max(), paper))
    return pd.DataFrame(rows)


def _case(fund: str, quantity: str, value: float, paper: float) -> dict:
    return {"fund": fund, "quantity": quantity, "value": float(value), "paper": paper,
            "verdict": reported.verdict(float(value), paper)}


def plot_largest_weights() -> None:
    """Largest PM membership against largest long-only Sharpe weight per held-out fund (Figure 10)."""
    pm = point_estimates("eval_2025").max(axis=1)
    sharpe = peers.style_scores("eval_2025", "held_out")["weights"].max(axis=1)
    figure, axis = plt.subplots(figsize=(6, 6))
    axis.scatter(100 * pm, 100 * sharpe.loc[pm.index], s=16, alpha=0.7, label="held-out fund")
    axis.plot([0, 100], [0, 100], color="black", linewidth=0.8, linestyle="--", label="equality")
    families = study.families("held_out")
    gap = sharpe.loc[pm.index] - pm
    for ticker in (gap.idxmax(), gap.idxmin()):
        axis.annotate(f"{ticker} ({families.loc[ticker]})", (100 * pm[ticker], 100 * sharpe[ticker]), fontsize=8)
    axis.set_xlabel("largest PM membership weight (%)")
    axis.set_ylabel("largest long-only Sharpe ETF weight (%)")
    axis.set_title("Largest weight per held-out fund, 2026 Q1 evaluation")
    axis.legend()
    figure.tight_layout()
    figure.savefig(config.RESULTS_DIR / "exp4_largest_weights.png", dpi=150)
    plt.close(figure)


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    config.RESULTS_DIR.mkdir(exist_ok=True)
    outputs = {"exp4_summary": summary_table(), "exp4_mean_weights": mean_weight_table(), "exp4_cases": case_table(),
               "exp4_paper_k_cases": case_table(reported.SELECTED_K["eval_2025"])}
    for name, table in outputs.items():
        table.to_csv(config.RESULTS_DIR / f"{name}.csv", index=False, float_format="%.6g")
        print(f"\n{name}\n{table.to_string(index=False)}")
    plot_largest_weights()


if __name__ == "__main__":
    main()
