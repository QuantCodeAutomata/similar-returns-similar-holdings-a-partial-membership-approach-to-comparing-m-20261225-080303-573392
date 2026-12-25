"""Experiment 6: held-out peer ranking, PM-Sharpe disagreements and the earlier-holdings benchmark.

Paper s. 4.1.4; Tables 6-8, Figures 1 and 2.
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import peers, plots, ranking, reported, tables

QUARTER, PERIOD = "2026Q1", "eval_2025"  # evaluation shown in Figures 1 and 2
# Figure 1 cases: (label, focal, peer, printed Sharpe percentile, printed PM percentile, printed later overlap %).
DISAGREEMENTS = (
    ("A", "SAGAX", "BPTRX", 9.4, 97.2, 18.2),
    ("B", "MFEGX", "FSELX", 5.0, 84.0, 22.0),
    ("C", "GREIX", "STSEX", 84.9, 2.4, 0.0),
    ("D", "CREAX", "STSEX", 87.0, 2.0, 0.0),
)
CASE_FIGURES = {"A": "SAGAX and BPTRX", "C": "GREIX and STSEX"}  # pairs detailed in Figure 2


def claims(table: pd.DataFrame, earlier: pd.DataFrame) -> pd.DataFrame:
    """The qualitative results of s. 4.1.4."""
    rows = []
    for metric in ("accuracy", "spearman", "top5", "top10"):
        rows += tables.claim_rows(table, metric, "pm", f"PM has the highest {metric}")
    rows += tables.claim_rows(table, "top3", "correlation", "return correlation leads the top-3 shortlists")
    for metric in ("accuracy", "spearman", "top3"):
        rows += tables.claim_rows(earlier, metric, "earlier_holdings", f"earlier holdings have the highest {metric}")
    return pd.DataFrame(rows)


def percentiles(n_patterns: int | None = None) -> tuple[pd.DataFrame, np.ndarray]:
    """One row per (focal, peer): PM and long-only Sharpe percentiles (Eq. 7) and later overlap."""
    overlap = tables.later_array(PERIOD, QUARTER, "group", "held_out")
    scores = peers.ranking_scores(PERIOD, "held_out", n_patterns)
    pm = ranking.percentile_of_ranks(scores["pm"], overlap)
    sharpe = ranking.percentile_of_ranks(scores["sharpe"], overlap)
    focal, peer = np.nonzero(~np.isnan(overlap))
    index = peers.window_returns(PERIOD, "held_out").index
    frame = pd.DataFrame({
        "focal": index[focal], "peer": index[peer], "pm": pm[focal, peer], "sharpe": sharpe[focal, peer],
        "overlap": 100.0 * overlap[focal, peer],
    })
    return frame, overlap


def disagreement_table(frame: pd.DataFrame) -> pd.DataFrame:
    """Printed cases of Figure 1 and the replicated largest gap in each direction."""
    indexed = frame.set_index(["focal", "peer"])
    rows = []
    for label, focal, peer, paper_sharpe, paper_pm, paper_overlap in DISAGREEMENTS:
        if (focal, peer) not in indexed.index:
            rows.append({"case": label, "focal": focal, "peer": peer, "quantity": "eligible pair", "value": np.nan,
                         "paper": np.nan, "verdict": "not reproduced"})
            continue
        for quantity, paper in (("sharpe", paper_sharpe), ("pm", paper_pm), ("overlap", paper_overlap)):
            value = float(indexed.loc[(focal, peer), quantity])
            name = "later_overlap_pct" if quantity == "overlap" else f"{quantity}_percentile"
            rows.append({"case": label, "focal": focal, "peer": peer, "quantity": name, "value": value,
                         "paper": paper, "verdict": reported.verdict(value, paper)})
    gap = frame["pm"] - frame["sharpe"]
    for label, position in (("largest PM above Sharpe", gap.idxmax()), ("largest Sharpe above PM", gap.idxmin())):
        case = frame.loc[position]
        for quantity in ("sharpe", "pm", "overlap"):
            name = "later_overlap_pct" if quantity == "overlap" else f"{quantity}_percentile"
            rows.append({"case": label, "focal": case["focal"], "peer": case["peer"], "quantity": name,
                         "value": float(case[quantity]), "paper": np.nan, "verdict": ""})
    return pd.DataFrame(rows)


def disagreement_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Mean later overlap by which method places the peer higher, for gaps above several sizes."""
    gap = frame["pm"] - frame["sharpe"]
    rows = []
    for threshold in (0, 25, 50, 75):
        for label, mask in (("PM higher", gap > threshold), ("Sharpe higher", gap < -threshold)):
            rows.append({"percentile_gap_above": threshold, "placed_higher_by": label, "ordered_pairs": int(mask.sum()),
                         "mean_later_overlap_pct": float(frame.loc[mask, "overlap"].mean())})
    return pd.DataFrame(rows)


def plot_percentiles(frame: pd.DataFrame) -> None:
    """PM against Sharpe percentile, coloured by later overlap (Figure 1)."""
    figure, axis = plt.subplots(figsize=(7.5, 6.5))
    shuffled = frame.sample(frac=1.0, random_state=0)
    points = axis.scatter(shuffled["sharpe"], shuffled["pm"], c=shuffled["overlap"], s=3, cmap="viridis")
    axis.plot([0, 100], [0, 100], color="black", linewidth=0.8, label="equal percentile")
    indexed = frame.set_index(["focal", "peer"])
    for label, focal, peer, *_ in DISAGREEMENTS:
        if (focal, peer) in indexed.index:
            point = (indexed.loc[(focal, peer), "sharpe"], indexed.loc[(focal, peer), "pm"])
            axis.scatter(*point, s=60, facecolor="none", edgecolor="red")
            axis.annotate(label, point, color="red", fontsize=12, fontweight="bold")
    figure.colorbar(points, ax=axis, label="later holdings overlap (%)")
    axis.set_xlabel("long-only Sharpe peer percentile")
    axis.set_ylabel("PM peer percentile")
    axis.set_title("Peer rank percentiles, held-out sample, 2026 Q1")
    axis.legend(loc="lower right", fontsize=8)
    plots.finish(figure, "exp6_percentiles.png")


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    ranking_results = tables.ranking_table("held_out")
    earlier = tables.earlier_ranking_table()
    frame, _ = percentiles()
    tables.save({
        "exp6_ranking": ranking_results,
        "exp6_tie_robustness": tables.tie_robustness_table("held_out"),
        "exp6_earlier_holdings": earlier,
        "exp6_claims": claims(ranking_results, earlier),
        "exp6_pm_k_sensitivity": tables.pm_k_sensitivity("held_out"),
        "exp6_disagreement_cases": disagreement_table(frame),
        "exp6_paper_k_disagreement_cases": disagreement_table(percentiles(reported.SELECTED_K[PERIOD])[0]),
        "exp6_disagreement_summary": disagreement_summary(frame),
    })
    plots.accuracy_bars(ranking_results, "held_out", "exp6_accuracy.png")
    plot_percentiles(frame)
    index = peers.window_returns(PERIOD, "held_out").index
    for label, focal, peer, *_ in DISAGREEMENTS:
        if label in CASE_FIGURES and {focal, peer} <= set(index):
            plots.case_figure(PERIOD, QUARTER, {f"focal ({focal})": [focal], f"peer ({peer})": [peer]},
                              f"Case {label}: {CASE_FIGURES[label]}", f"exp6_case_{label}.png")


if __name__ == "__main__":
    main()
