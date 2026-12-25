"""Experiment 7: later holdings overlap of the least-similar peer (paper s. 4.2; Tables 9-11, Figures 3 and 4)."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import peers, plots, ranking, reported, tables

QUARTER, PERIOD = "2026Q1", "eval_2025"  # evaluation shown in Figures 3 and 4
# Figure 3 cases: (label, Sharpe variant, focal, printed Sharpe-peer overlap %, printed PM-peer overlap %).
CASES = (
    ("A", "sharpe", "VDIGX", 48.1, 1.2),
    ("B", "sharpe", "SPWIX", 22.8, 68.4),
    ("C", "signed_sharpe", "BRSDX", 68.7, 3.3),
    ("D", "signed_sharpe", "SPWIX", 14.4, 68.4),
)
FIGURE_CASES = {"A": "Vanguard Dividend Growth Fund", "B": "SIMT Small Cap Growth Fund"}  # Figure 4


def claims(table: pd.DataFrame, earlier: pd.DataFrame) -> pd.DataFrame:
    """Whether the paper's method with the lowest later overlap is also the lowest here (s. 4.2)."""
    # The paper reports selection with earlier holdings below every return-based method.
    earlier = earlier.assign(paper=(earlier["method"] != "earlier_holdings").astype(float))
    groups = [(sample, table[table["sample"] == sample]) for sample in peers.SAMPLES]
    groups.append(("held_out, earlier reports", earlier))
    return pd.concat(
        [tables.paper_rankings(rows, lowest=True).assign(sample=sample) for sample, rows in groups],
        ignore_index=True,
    )


def selections() -> tuple[dict[str, pd.Series], dict[str, dict], pd.Index]:
    """Per focal fund, mean later overlap (percent) of each method's selected peers (size and industry)."""
    overlap = tables.later_array(PERIOD, QUARTER, "group", "held_out")
    scores = peers.ranking_scores(PERIOD, "held_out")
    chosen = {m: ranking.least_similar(scores[m], overlap) for m in ("pm", "sharpe", "signed_sharpe")}
    means = {m: 100.0 * ranking.selected_means(s, overlap) for m, s in chosen.items()}
    return means, chosen, peers.window_returns(PERIOD, "held_out").index


def case_table(means: dict, chosen: dict, index: pd.Index) -> pd.DataFrame:
    """Printed cases of Figure 3 next to the replicated selections."""
    rows = []
    for label, variant, focal, paper_sharpe, paper_pm in CASES:
        i = index.get_loc(focal)
        for method, paper in ((variant, paper_sharpe), ("pm", paper_pm)):
            value = float(means[method].loc[i])
            selected = chosen[method][i]
            rows.append({
                "case": label, "focal": focal, "method": method, "selected_peers": len(selected),
                "peer": index[selected[0]] if len(selected) == 1 else "tied set",
                "later_overlap_pct": value, "paper": paper, "verdict": reported.verdict(value, paper),
            })
    return pd.DataFrame(rows)


def difference_summary(means: dict) -> pd.DataFrame:
    """How often PM's selected peer has lower or higher later overlap than each Sharpe variant's."""
    rows = []
    for variant in ("sharpe", "signed_sharpe"):
        gap = means["pm"] - means[variant]
        rows.append({
            "comparison": f"pm vs {variant}", "focal_funds": len(gap), "pm_lower": int((gap < -1e-9).sum()),
            "equal": int((gap.abs() <= 1e-9).sum()), "pm_higher": int((gap > 1e-9).sum()),
            "mean_pm_pct": float(means["pm"].mean()), "mean_other_pct": float(means[variant].mean()),
        })
    return pd.DataFrame(rows)


def plot_scatter(means: dict, index: pd.Index) -> None:
    """Later overlap of the Sharpe-selected against the PM-selected peers per focal fund (Figure 3)."""
    figure, axes = plt.subplots(1, 2, figsize=(11, 5.5), sharex=True, sharey=True)
    for axis, variant in zip(axes, ("sharpe", "signed_sharpe")):
        axis.scatter(means[variant], means["pm"], s=16, alpha=0.7, label="focal fund")
        axis.plot([0, 100], [0, 100], color="black", linewidth=0.8, linestyle="--", label="equal overlap")
        for label, case_variant, focal, *_ in CASES:
            if case_variant == variant or (variant == "signed_sharpe" and label in "AB"):
                i = index.get_loc(focal)
                axis.annotate(label, (means[variant].loc[i], means["pm"].loc[i]), color="red", fontweight="bold")
        axis.set_title(f"PM versus {plots.LABELS[variant]}")
        axis.set_xlabel(f"overlap with {plots.LABELS[variant]} peer (%)")
        axis.legend(fontsize=8)
    axes[0].set_ylabel("overlap with PM peer (%)")
    plots.finish(figure, "exp7_scatter.png")


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    selection = pd.concat([tables.selection_table(s) for s in peers.SAMPLES], ignore_index=True)
    earlier = tables.earlier_selection_table()
    means, chosen, index = selections()
    tables.save({
        "exp7_selection": selection,
        "exp7_earlier_holdings": earlier,
        "exp7_claims": claims(selection, earlier),
        "exp7_cases": case_table(means, chosen, index),
        "exp7_differences": difference_summary(means),
    })
    plot_scatter(means, index)
    for label, _, focal, *_ in CASES[:2]:
        i = index.get_loc(focal)
        series = {
            f"focal ({focal})": [focal],
            "PM peer(s)": list(index[chosen["pm"][i]]),
            "Sharpe peer(s)": list(index[chosen["sharpe"][i]]),
        }
        plots.case_figure(PERIOD, QUARTER, series, f"Case {label}: {FIGURE_CASES[label]}", f"exp7_case_{label}.png")


if __name__ == "__main__":
    main()
