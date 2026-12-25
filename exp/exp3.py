"""Experiment 3: Sharpe returns-based style weights of all study funds (paper s. 1.3 and s. 3.3).

Long-only and signed ETF weights are fitted for every fund with a complete
window at both decision dates; only cross-sectional summaries and the funds
discussed in the paper are saved.
"""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, peers, reported, study

PERIODS = ("eval_2024", "eval_2025")
# Long-only Sharpe weights printed in the paper for funds it discusses (2026 Q1 evaluation), in percent.
CASE_WEIGHTS = {
    "CSMIX": {"IWN": 82.0, "IWO": 6.0, "XLY": 10.0},  # Columbia Small Cap Value Fund I, Appendix C
    "BPTRX": {"XLY": 100.0},  # Baron Partners Fund, Appendix C
    "GREIX": {"VNQ": 85.0},  # Goldman Sachs Real Estate Securities Fund, Figure 2
}


def weights_of(period: str, variant: str) -> pd.DataFrame:
    """Funds x ETF weights ('weights' or 'signed_weights') of both samples."""
    return pd.concat([peers.style_scores(period, sample)[variant] for sample in peers.SAMPLES])


def intercept_gap(period: str) -> float:
    """Largest gap between the centred fit and a raw-return fit with a free intercept (s. 1.3).

    For fixed weights the optimal intercept is mean(r) - w'mean(f); the gap is
    between the sum of squares of the two formulations at the fitted weights.
    """
    window_weights = peers.style_scores(period, "held_out")["weights"]
    funds = peers.window_returns(period, "held_out")
    factors = study.etf_returns(*_window(period))
    raw = funds - window_weights[factors.index] @ factors
    free_intercept = ((raw.sub(raw.mean(axis=1), axis=0)) ** 2).sum(axis=1)
    centred = funds.sub(funds.mean(axis=1), axis=0) - window_weights[factors.index] @ factors.sub(factors.mean(axis=1), axis=0)
    return float(np.abs(free_intercept - (centred**2).sum(axis=1)).max())


def _window(period: str) -> tuple[tuple[str, str], str]:
    window, decision_date = next((w, d) for name, w, d in config.PM_WINDOWS if name == period)
    return window, decision_date


def summary_table() -> pd.DataFrame:
    """Cross-sectional description of the fitted weights per window, sample and variant."""
    rows = []
    for period in PERIODS:
        factors = study.etf_returns(*_window(period))
        for sample in peers.SAMPLES:
            funds = peers.window_returns(period, sample)
            styles = peers.style_scores(period, sample)
            centred = funds.sub(funds.mean(axis=1), axis=0)
            centred_factors = factors.sub(factors.mean(axis=1), axis=0)
            for variant, key in (("long_only", "weights"), ("signed", "signed_weights")):
                weights = styles[key]
                residual = centred - weights[factors.index] @ centred_factors
                r_squared = 1.0 - (residual**2).sum(axis=1) / (centred**2).sum(axis=1)
                rows.append({
                    "period": period, "sample": sample, "variant": variant, "funds": len(weights),
                    "max_abs_sum_error": float(np.abs(weights.sum(axis=1) - 1.0).max()),
                    "min_weight": float(weights.to_numpy().min()),
                    "mean_positive_weights": float((weights > 1e-6).sum(axis=1).mean()),
                    "mean_largest_weight": float(weights.max(axis=1).mean()),
                    "mean_gross_exposure": float(weights.abs().sum(axis=1).mean()),
                    "median_r_squared": float(r_squared.median()),
                })
    return pd.DataFrame(rows)


def mean_weights() -> pd.DataFrame:
    """Cross-fund mean weight of every ETF."""
    columns = {
        f"{period}_{variant}": weights_of(period, key).mean()
        for period in PERIODS
        for variant, key in (("long_only", "weights"), ("signed", "signed_weights"))
    }
    return pd.DataFrame(columns).rename_axis("etf").reset_index()


def case_funds() -> pd.DataFrame:
    """Fitted long-only weights of the paper's example funds (percent)."""
    weights = weights_of("eval_2025", "weights")
    rows = []
    for ticker, expected in CASE_WEIGHTS.items():
        for etf, paper in expected.items():
            value = 100.0 * float(weights.loc[ticker, etf])
            rows.append({"ticker": ticker, "etf": etf, "value": value, "paper": paper,
                         "verdict": reported.verdict(value, paper)})
    return pd.DataFrame(rows)


def plot_mean_weights(table: pd.DataFrame) -> None:
    figure, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
    position = np.arange(len(table))
    for axis, variant in zip(axes, ("long_only", "signed")):
        for offset, period, label in ((-0.2, "eval_2024", "Mar 2022-Aug 2024"), (0.2, "eval_2025", "Mar 2023-Aug 2025")):
            axis.bar(position + offset, 100 * table[f"{period}_{variant}"], width=0.4, label=label)
        axis.set_ylabel("mean weight (%)")
        axis.set_title(f"Mean {variant.replace('_', '-')} Sharpe weight across funds")
        axis.axhline(0.0, color="black", linewidth=0.6)
    axes[0].legend()
    axes[1].set_xticks(position, table["etf"], rotation=45)
    axes[1].set_xlabel("benchmark ETF")
    figure.tight_layout()
    figure.savefig(config.RESULTS_DIR / "exp3_mean_weights.png", dpi=150)
    plt.close(figure)


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    config.RESULTS_DIR.mkdir(exist_ok=True)
    summary = summary_table()
    summary["intercept_identity_gap"] = [intercept_gap(period) if sample == "held_out" and variant == "long_only"
                                         else np.nan for period, sample, variant in
                                         summary[["period", "sample", "variant"]].itertuples(index=False)]
    means = mean_weights()
    outputs = {"exp3_summary": summary, "exp3_mean_weights": means, "exp3_case_funds": case_funds()}
    for name, table in outputs.items():
        table.to_csv(config.RESULTS_DIR / f"{name}.csv", index=False, float_format="%.6g")
        print(f"\n{name}\n{table.to_string(index=False)}")
    plot_mean_weights(means)


if __name__ == "__main__":
    main()
