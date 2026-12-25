"""Experiment 8: OLS forecasts of the amount of later holdings overlap (paper s. 5; Tables 12-17, Figure 5)."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, forecast_data, forecasting, peers, plots, reported, tables

QUARTER, PERIOD = "2026Q1", "eval_2025"  # evaluation shown in the per-pair figure
METHOD = "ols"
# s. 5.3 per-pair comparison: share of pairs whose absolute error falls when PM is added,
# largest reduction and largest increase (percentage points).
PAPER_PAIR_CHANGES = {"share_improved_pct": 61.9, "largest_reduction": 14.2, "largest_increase": 22.9}
EXAMPLE_PAIR = ("SLMCX", "BRWAX")
PAPER_EXAMPLE = {"ols_forecast": 39.34, "earlier_overlap": 61.35, "later_overlap": 54.64}  # worked example, percent


def pm_claims(changes: pd.DataFrame) -> pd.DataFrame:
    """Cells in which adding PM to the conventional scores lowers the error, per measure and metric."""
    rows = []
    for measure, group in changes.groupby("measure", sort=False):
        for metric in ("delta_rmse", "delta_mae"):
            rows.append({
                "measure": measure, "metric": metric, "cells_lowered": int((group[metric] < 0).sum()),
                "cells": len(group),
                "paper_cells_lowered": int((group["paper_delta_rmse"] < 0).sum()) if metric == "delta_rmse" else None,
            })
    return pd.DataFrame(rows)


def held_out_forecasts() -> pd.DataFrame:
    """Held-out size-and-industry pairs of the last quarter with both models' forecasts."""
    fitting = forecast_data.fitting_pairs(PERIOD, "group")
    pairs = forecast_data.evaluation_pairs(PERIOD, QUARTER, "group", fitting)["held_out"].reset_index(drop=True)
    forecasts = forecasting.predict_models(forecasting.fit_models(fitting, METHOD), pairs)
    return pairs.assign(conventional=forecasts["conventional"], conventional_pm=forecasts["conventional_pm"])


def error_change(pairs: pd.DataFrame) -> np.ndarray:
    """Absolute error with PM minus absolute error without it, percentage points."""
    with_pm = np.abs(pairs["conventional_pm"] - pairs["overlap"])
    without = np.abs(pairs["conventional"] - pairs["overlap"])
    return 100.0 * (with_pm - without).to_numpy()


def pair_change_table(pairs: pd.DataFrame) -> pd.DataFrame:
    """Share of pairs improved by PM and the largest changes in each direction."""
    change = error_change(pairs)
    values = {
        "share_improved_pct": 100.0 * float(np.mean(change < 0)),
        "largest_reduction": float(-change.min()),
        "largest_increase": float(change.max()),
    }
    names = lambda i: f"{pairs.at[i, 'ticker_a']}/{pairs.at[i, 'ticker_b']}"
    extremes = {"largest_reduction": names(int(change.argmin())), "largest_increase": names(int(change.argmax()))}
    return pd.DataFrame([
        {"quantity": key, "value": value, "pair": extremes.get(key, ""), "paper": PAPER_PAIR_CHANGES[key],
         "verdict": reported.verdict(value, PAPER_PAIR_CHANGES[key])}
        for key, value in values.items()
    ])


def worked_example(pairs: pd.DataFrame) -> pd.DataFrame:
    """Forecast, carry-forward and realised overlap of the SLMCX / BRWAX pair."""
    keys = forecasting.pair_keys(pairs)
    match = pairs[(keys.get_level_values(0) == min(EXAMPLE_PAIR)) & (keys.get_level_values(1) == max(EXAMPLE_PAIR))]
    values = {"ols_forecast": np.nan, "earlier_overlap": np.nan, "later_overlap": np.nan}
    if len(match) == 1:
        earlier = peers.earlier_overlap(PERIOD, "group", "held_out")
        values = {
            "ols_forecast": 100.0 * float(match["conventional_pm"].iloc[0]),
            "earlier_overlap": 100.0 * float(earlier.loc[EXAMPLE_PAIR]),
            "later_overlap": 100.0 * float(match["overlap"].iloc[0]),
        }
    return pd.DataFrame([
        {"quantity": key, "value": value, "paper": PAPER_EXAMPLE[key],
         "verdict": "not reproduced" if np.isnan(value) else reported.verdict(value, PAPER_EXAMPLE[key])}
        for key, value in values.items()
    ])


def plot_pairs(pairs: pd.DataFrame) -> None:
    """Forecast against reported overlap and the per-pair absolute errors of both models (Figure 5)."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(12, 5))
    hexes = left.hexbin(100 * pairs["conventional_pm"], 100 * pairs["overlap"], gridsize=35, mincnt=1,
                        extent=(0, 100, 0, 100), cmap="Blues")
    figure.colorbar(hexes, ax=left, label="pairs")
    left.plot([0, 100], [0, 100], color="black", linestyle="--", linewidth=0.8, label="forecast = reported")
    left.set_xlabel("forecast overlap, conventional + PM (%)")
    left.set_ylabel(f"reported overlap, {QUARTER} (%)")
    left.legend()
    without = 100 * np.abs(pairs["conventional"] - pairs["overlap"])
    with_pm = 100 * np.abs(pairs["conventional_pm"] - pairs["overlap"])
    right.scatter(without, with_pm, s=5, alpha=0.3, label="held-out pair")
    limit = float(max(without.max(), with_pm.max()))
    right.plot([0, limit], [0, limit], color="black", linestyle="--", linewidth=0.8, label="equal error")
    right.set_xlabel("absolute error, conventional (points)")
    right.set_ylabel("absolute error, conventional + PM (points)")
    right.legend()
    plots.finish(figure, "exp8_pair_errors.png")


def plot_rmse(table: pd.DataFrame) -> None:
    """Replicated and printed held-out RMSE of every model."""
    figure, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    models = list(forecasting.MODELS)
    position = np.arange(len(config.EVAL_QUARTERS))
    for axis, measure, title in zip(axes, ("group", "stock"), ("size and industry", "exact stocks")):
        for offset, model in enumerate(models):
            cell = table[(table["group"] == "held_out") & (table["measure"] == measure) & (table["model"] == model)]
            cell = cell.set_index("quarter").loc[list(config.EVAL_QUARTERS)]
            x = position + 0.14 * (offset - 2.5)
            axis.bar(x, cell["rmse"], width=0.14, label=model)
            axis.plot(x, cell["paper_rmse"], "k_", markersize=8, label="paper" if offset == 0 else None)
        axis.set_xticks(position, config.EVAL_QUARTERS)
        axis.set_title(f"held-out pairs, {title}")
        axis.set_ylabel("RMSE (percentage points)")
    axes[0].legend(fontsize=7, ncol=2)
    plots.finish(figure, "exp8_rmse.png")


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    table = forecast_data.forecast_table(METHOD)
    changes = forecast_data.pm_changes(table)
    pairs = held_out_forecasts()
    tables.save({
        "exp8_fitting": forecast_data.fitting_summary(),
        "exp8_coefficients": forecast_data.coefficient_table(),
        "exp8_fitting_set_sensitivity": forecast_data.fitting_set_sensitivity(METHOD),
        "exp8_forecasts": table,
        "exp8_paper_k_forecasts": forecast_data.forecast_table(METHOD, paper_k=True),
        "exp8_pm_changes": changes,
        "exp8_pm_claims": pm_claims(changes),
        "exp8_carry_forward": forecast_data.carry_forward_table(method=METHOD),
        "exp8_pair_changes": pair_change_table(pairs),
        "exp8_example": worked_example(pairs),
    })
    assert set(peers.MEASURES) == set(table["measure"])
    plot_pairs(pairs)
    plot_rmse(table)


if __name__ == "__main__":
    main()
