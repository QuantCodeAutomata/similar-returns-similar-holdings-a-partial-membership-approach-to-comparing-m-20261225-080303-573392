"""Experiment 1: fund sample, monthly return windows and later holdings overlap (paper s. 3.1 and s. 3.5)."""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import data_loader
from src import cohort, config, holdings, peers, ranking, reported, study, tables

COMPLETE_FUNDS = {  # funds with complete return windows, paper s. 3.1
    "development": {"eval_2024": 145, "eval_2025": 144},
    "held_out": {"eval_2024": 173, "eval_2025": 155},
}


def screen_summary() -> pd.DataFrame:
    """Apply the first-quarter 2022 screen and share-class rule and compare with Table 19."""
    roster = data_loader.load_roster()
    filings = data_loader.load_screen_filings(config.SCREEN_DATA_QUARTERS)
    screened = cohort.screen_funds(filings, roster)
    classes = set(roster.loc[roster["series_id"].isin(screened["series_id"]), "class_id"])
    returns = data_loader.load_nport_returns(config.SCREEN_RETURN_QUARTERS, classes)
    selected = cohort.select_share_classes(screened, roster, returns)
    study_funds = study.universe()
    rows = []
    for sample, funds in study_funds.groupby("sample"):
        passing = funds["series_id"].isin(screened["series_id"])
        chosen = funds["series_id"].isin(selected["series_id"])
        same_class = funds["class_id"].isin(selected["class_id"])
        rows.append({
            "sample": sample, "study_portfolios": len(funds), "pass_screen": int(passing.sum()),
            "with_screen_history": int(chosen.sum()), "same_share_class": int(same_class.sum()),
        })
    table = pd.DataFrame(rows)
    table["screened_portfolios_total"] = len(screened)
    table["screened_with_history_total"] = len(selected)
    return table


def family_counts() -> pd.DataFrame:
    """Portfolios per family, and those with complete return windows."""
    funds = study.universe()[["family", "sample"]].copy()
    for period in ("eval_2024", "eval_2025"):
        complete = pd.Index([]).append([peers.window_returns(period, s).index for s in peers.SAMPLES])
        funds[f"complete_{period}"] = funds.index.isin(complete)
    grouped = funds.groupby(["sample", "family"], sort=False)
    table = grouped[["complete_eval_2024", "complete_eval_2025"]].sum()
    table.insert(0, "portfolios", grouped.size())
    return table.reset_index()


def sample_summary(families: pd.DataFrame) -> pd.DataFrame:
    """Sample sizes against the paper (s. 3.1)."""
    rows = []
    for sample, group in families.groupby("sample", sort=False):
        paper = {"families": 16, "portfolios": 148} if sample == "development" else {"families": 18, "portfolios": 178}
        values = {"families": len(group), "portfolios": int(group["portfolios"].sum())}
        for period, funds in COMPLETE_FUNDS[sample].items():
            values[f"complete_funds_{period}"] = int(group[f"complete_{period}"].sum())
            paper[f"complete_funds_{period}"] = funds
        rows += [
            {"sample": sample, "quantity": name, "value": value, "paper": paper[name],
             "verdict": reported.count_verdict(value, paper[name])}
            for name, value in values.items()
        ]
    return pd.DataFrame(rows)


def eligibility() -> pd.DataFrame:
    """Eligible funds and cross-family pairs per measure and quarter, with the mean later overlap."""
    rows = []
    for sample in peers.SAMPLES:
        for measure, quarter, period in tables.cells():
            overlap = tables.later_array(period, quarter, measure, sample)
            funds, pairs = ranking.eligible_counts(overlap)
            position = reported.column(measure, quarter)
            paper_funds, paper_pairs = reported.FUNDS[sample][position], reported.PAIRS[sample][position]
            rows.append({
                "sample": sample, "measure": measure, "quarter": quarter,
                "funds": funds, "paper_funds": paper_funds, "funds_verdict": reported.count_verdict(funds, paper_funds),
                "pairs": pairs, "paper_pairs": paper_pairs, "pairs_verdict": reported.count_verdict(pairs, paper_pairs),
                "mean_overlap_pct": 100.0 * float(np.nanmean(overlap)),
            })
    return pd.DataFrame(rows)


def coverage() -> pd.DataFrame:
    """Funds meeting the 80% value-coverage rule and the median coverage per quarter."""
    rows = []
    study_funds = study.universe()
    for quarter in config.EVAL_QUARTERS:
        snapshot = holdings.snapshots_for_quarter(study.snapshots(), quarter)
        for sample, funds in study_funds.groupby("sample"):
            inside = snapshot.loc[snapshot.index.isin(funds.index)]
            for measure in peers.MEASURES:
                rows.append({
                    "sample": sample, "quarter": quarter, "measure": measure,
                    "funds_with_report": len(inside), "funds_meeting_coverage": int(inside[f"{measure}_ok"].sum()),
                    "median_coverage": float(inside[f"{measure}_coverage"].median()),
                })
    return pd.DataFrame(rows)


def benchmark_summary() -> pd.DataFrame:
    """Which series supplies each benchmark ETF."""
    roster = data_loader.load_roster().drop_duplicates("ticker").set_index("ticker")
    rows = []
    for ticker in config.ETF_TICKERS:
        source = "SEC Form N-PORT monthly total return"
        series = ticker
        if ticker == "QQQ":
            series = next(t for t in config.QQQ_PROXY_TICKERS if t in roster.index)
        rows.append({"benchmark": ticker, "series_used": series, "source": source})
    return pd.DataFrame(rows)


def plot_overlap_distribution() -> None:
    """Distribution of later held-out pair overlap under both measures."""
    figure, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for axis, (quarter, period) in zip(axes, config.EVALUATIONS):
        for measure, label in (("group", "size and industry"), ("stock", "exact stocks")):
            values = tables.later_array(period, quarter, measure, "held_out")
            values = values[np.triu_indices_from(values, 1)]
            axis.hist(100 * values[~np.isnan(values)], bins=np.arange(0, 101, 4), alpha=0.6, label=label)
        axis.set_title(f"Held-out pairs, {quarter}")
        axis.set_xlabel("later holdings overlap (%)")
    axes[0].set_ylabel("fund pairs")
    axes[0].legend()
    figure.tight_layout()
    figure.savefig(config.RESULTS_DIR / "exp1_overlap_distribution.png", dpi=150)
    plt.close(figure)


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    config.RESULTS_DIR.mkdir(exist_ok=True)
    screen_summary().to_csv(config.RESULTS_DIR / "exp1_screen.csv", index=False)
    families = family_counts()
    families.to_csv(config.RESULTS_DIR / "exp1_families.csv", index=False)
    outputs = {
        "exp1_sample": sample_summary(families), "exp1_eligibility": eligibility(),
        "exp1_coverage": coverage(), "exp1_benchmarks": benchmark_summary(),
    }
    for name, table in outputs.items():
        table.to_csv(config.RESULTS_DIR / f"{name}.csv", index=False, float_format="%.4f")
        print(f"\n{name}\n{table.to_string(index=False)}")
    plot_overlap_distribution()


if __name__ == "__main__":
    main()
