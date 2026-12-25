"""Experiment 10: concentration of two-fund portfolios with the least-similar peer (Appendix D; Tables 20-22)."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, plots, reported, tables

RETURN_METHODS = ("pm", "sharpe", "signed_sharpe", "correlation", "random")
# Held-out 2025 Q1 size-and-industry values printed in Appendix D.2: (method, metric, value).
TEXT_VALUES = (
    ("pm", "selected_peer_alone", 0.1972),
    ("signed_sharpe", "selected_peer_alone", 0.0793),
    ("pm", "focal_share_0.50", 0.0817),
    ("signed_sharpe", "focal_share_0.50", 0.0505),
)


def leaders(table: pd.DataFrame) -> pd.DataFrame:
    """Least concentrated return method of every sample, measure, quarter and allocation."""
    allocations = table[table["metric"].str.startswith("focal_share") & table["method"].isin(RETURN_METHODS)]
    keys = ["sample", "measure", "quarter", "metric"]
    return allocations.loc[allocations.groupby(keys, sort=False)["value"].idxmin(), [*keys, "method", "value"]]


def claims(table: pd.DataFrame, earlier: pd.DataFrame) -> pd.DataFrame:
    """The qualitative results of Appendix D.2 as counts of cells."""
    first = leaders(table)
    development = first[(first["sample"] == "development") & first["quarter"].str.startswith("2025")]
    held_out = first[first["sample"] == "held_out"]
    index = ["measure", "quarter", "metric"]
    shares = earlier[earlier["metric"].str.startswith("focal_share")]
    wide = shares.pivot_table(index=index, columns="method", values="value")
    best_return = wide[list(RETURN_METHODS)].min(axis=1)
    all_shares = table[table["metric"].str.startswith("focal_share")]
    both = all_shares.pivot_table(index=["sample", *index], columns="method", values="value")
    rows = [
        ("development 2025: return correlation least concentrated", int((development["method"] == "correlation").sum()),
         len(development), 12),
        ("held-out: return correlation least concentrated", int((held_out["method"] == "correlation").sum()),
         len(held_out), 10),
        ("held-out: signed Sharpe least concentrated", int((held_out["method"] == "signed_sharpe").sum()),
         len(held_out), 8),
        ("PM portfolios more concentrated than return-correlation portfolios",
         int((both["pm"] > both["correlation"]).sum()), len(both), np.nan),
        ("earlier-holdings selection more concentrated than the best return method",
         int((wide["earlier_holdings"] > best_return).sum()), len(wide), len(wide)),
    ]
    return pd.DataFrame(rows, columns=["claim", "cells_holding", "cells", "paper_cells"])


def text_values(table: pd.DataFrame) -> pd.DataFrame:
    """The held-out 2025 Q1 concentrations quoted in Appendix D.2."""
    cell = table[(table["sample"] == "held_out") & (table["measure"] == "group") & (table["quarter"] == "2025Q1")]
    cell = cell.set_index(["method", "metric"])["value"]
    return pd.DataFrame([
        {"method": method, "metric": metric, "value": float(cell[(method, metric)]), "paper": paper,
         "verdict": reported.verdict(float(cell[(method, metric)]), paper)}
        for method, metric, paper in TEXT_VALUES
    ])


def plot_concentration(table: pd.DataFrame) -> None:
    """Replicated (bars) and printed (markers) concentration of the 50/50 portfolios."""
    figure, axes = plt.subplots(2, 2, figsize=(12, 7), sharex=True)
    position = np.arange(len(config.EVAL_QUARTERS))
    for row_axes, sample in zip(axes, ("development", "held_out")):
        for axis, measure, title in zip(row_axes, ("group", "stock"), ("size and industry", "exact stocks")):
            for offset, method in enumerate(RETURN_METHODS):
                cell = table[(table["sample"] == sample) & (table["measure"] == measure)
                             & (table["method"] == method) & (table["metric"] == "focal_share_0.50")]
                cell = cell.set_index("quarter").loc[list(config.EVAL_QUARTERS)]
                x = position + 0.16 * (offset - 2)
                axis.bar(x, cell["value"], width=0.16, label=plots.LABELS[method])
                axis.plot(x, cell["paper"].astype(float), "k_", markersize=9, label="paper" if offset == 0 else None)
            axis.set_xticks(position, config.EVAL_QUARTERS)
            axis.set_title(f"{sample.replace('_', '-')} sample, {title}")
            axis.set_ylabel("Herfindahl index, 50/50")
    axes[0, 0].legend(fontsize=7, ncol=2)
    plots.finish(figure, "exp10_concentration.png")


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    table = pd.concat(
        [tables.concentration_table(sample) for sample in ("development", "held_out")], ignore_index=True
    )
    earlier = tables.earlier_concentration_table()
    tables.save({
        "exp10_concentration": table,
        "exp10_earlier_holdings": earlier,
        "exp10_claims": claims(table, earlier),
        "exp10_text_values": text_values(table),
        "exp10_leaders": leaders(table),
    })
    plot_concentration(table)


if __name__ == "__main__":
    main()
