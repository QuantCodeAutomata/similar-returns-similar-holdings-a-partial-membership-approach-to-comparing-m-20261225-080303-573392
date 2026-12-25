"""Experiment 9: spline-ridge forecasts of later holdings overlap (Appendix E; Tables 23-28)."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, fits, forecast_data, forecasting, plots, reported, study, tables

METHOD = "spline_ridge"
# Appendix E.2, held-out size-and-industry and exact-stock values of 2026 Q1: (measure, model, metric, value).
TEXT_VALUES = (
    ("group", "conventional", "rmse", 22.64),
    ("group", "conventional_pm", "rmse", 23.30),
    ("stock", "conventional", "rmse", 11.53),
    ("stock", "conventional_pm", "rmse", 11.38),
    ("stock", "conventional", "mae", 8.21),
    ("stock", "conventional_pm", "mae", 8.30),
)


def pm_delta(models: dict, pairs: pd.DataFrame) -> tuple[float, float]:
    """Change in (RMSE, MAE) from adding PM to the conventional scores, percentage points."""
    results = forecasting.evaluate(models, pairs)
    before, after = results["conventional"], results["conventional_pm"]
    return after["rmse"] - before["rmse"], after["mae"] - before["mae"]


def chain_sensitivity(method: str) -> pd.DataFrame:
    """Refit with the historical PM scores of one MCMC chain at a time (Appendix E.2)."""
    rows = []
    for measure, quarter in reported.COLUMNS:
        period = dict(config.EVALUATIONS)[quarter]
        fit_window = forecast_data.FIT_OF[period][0]
        chains = np.unique(fits.load_fit(fit_window, fits.selected_k(fit_window))["chain"])
        pooled = forecast_data.fitting_pairs(period, measure)
        groups = forecast_data.evaluation_pairs(period, quarter, measure, pooled)
        for chain in chains:
            models = forecasting.fit_models(forecast_data.fitting_pairs(period, measure, chain=int(chain)), method)
            for group, pairs in groups.items():
                delta_rmse, delta_mae = pm_delta(models, pairs)
                rows.append({
                    "method": method, "chain": int(chain), "group": group, "measure": measure,
                    "quarter": quarter, "delta_rmse": delta_rmse, "delta_mae": delta_mae,
                })
    return pd.DataFrame(rows)


def family_sensitivity(method: str) -> pd.DataFrame:
    """Leave one development family out of the fitting pairs; held-out forecasts (Appendix E.2)."""
    families = study.families("development")
    rows = []
    for measure, quarter in reported.COLUMNS:
        period = dict(config.EVALUATIONS)[quarter]
        fitting = forecast_data.fitting_pairs(period, measure)
        held_out = forecast_data.evaluation_pairs(period, quarter, measure, fitting)["held_out"]
        first, second = fitting["ticker_a"].map(families), fitting["ticker_b"].map(families)
        for family in sorted(set(first) | set(second)):
            kept = fitting[(first != family) & (second != family)]
            delta_rmse, delta_mae = pm_delta(forecasting.fit_models(kept, method), held_out)
            rows.append({
                "method": method, "left_out": family, "fitting_pairs": len(kept), "measure": measure,
                "quarter": quarter, "delta_rmse": delta_rmse, "delta_mae": delta_mae,
            })
    return pd.DataFrame(rows)


def summarise(sensitivity: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Range of the PM error change across refits and the number of refits that lower it."""
    grouped = sensitivity.groupby(by, sort=False)
    return grouped.agg(
        refits=("delta_rmse", "size"), min_delta_rmse=("delta_rmse", "min"), max_delta_rmse=("delta_rmse", "max"),
        refits_lowering_rmse=("delta_rmse", lambda s: int((s < 0).sum())),
        refits_lowering_mae=("delta_mae", lambda s: int((s < 0).sum())),
    ).reset_index()


def text_values(table: pd.DataFrame) -> pd.DataFrame:
    """Held-out 2026 Q1 spline-ridge values quoted in Appendix E.2."""
    cell = table[(table["group"] == "held_out") & (table["quarter"] == "2026Q1")].set_index(["measure", "model"])
    rows = []
    for measure, model, metric, paper in TEXT_VALUES:
        value = float(cell.at[(measure, model), metric])
        # The forecast table's RMSE verdict also requires PM to move the error as in the paper.
        verdict = cell.at[(measure, model), "verdict"] if metric == "rmse" else reported.verdict(value, paper)
        rows.append({"measure": measure, "model": model, "metric": metric,
                     "value": value, "paper": paper, "verdict": verdict})
    return pd.DataFrame(rows)


def plot_specifications(changes: pd.DataFrame) -> None:
    """RMSE change from adding PM under OLS and spline ridge, against the printed values (Table 26)."""
    groups = list(forecast_data.GROUPS)
    figure, axes = plt.subplots(2, 3, figsize=(13, 7), sharex=True, sharey=True)
    position = np.arange(len(config.EVAL_QUARTERS))
    for row_axes, measure, title in zip(axes, ("group", "stock"), ("size and industry", "exact stocks")):
        for axis, group in zip(row_axes, groups):
            for offset, method in enumerate(forecasting.METHODS):
                cell = changes[(changes["method"] == method) & (changes["measure"] == measure)
                               & (changes["group"] == group)].set_index("quarter").loc[list(config.EVAL_QUARTERS)]
                x = position + 0.35 * (offset - 0.5)
                axis.bar(x, cell["delta_rmse"], width=0.35, label=method)
                axis.plot(x, cell["paper_delta_rmse"], "k_", markersize=14, label="paper" if offset == 0 else None)
            axis.axhline(0.0, color="black", linewidth=0.6)
            axis.set_xticks(position, config.EVAL_QUARTERS)
            axis.set_title(f"{group.replace('_', ' ')}, {title}", fontsize=10)
        row_axes[0].set_ylabel("RMSE change from adding PM (points)")
    axes[0, 0].legend(fontsize=8)
    plots.finish(figure, "exp9_specification.png")


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    table = forecast_data.forecast_table(METHOD)
    changes = forecast_data.pm_changes(table)
    both = pd.concat([forecast_data.pm_changes(forecast_data.forecast_table("ols")), changes], ignore_index=True)
    chains = pd.concat([chain_sensitivity(m) for m in forecasting.METHODS], ignore_index=True)
    family_runs = pd.concat([family_sensitivity(m) for m in forecasting.METHODS], ignore_index=True)
    tables.save({
        "exp9_forecasts": table,
        "exp9_paper_k_forecasts": forecast_data.forecast_table(METHOD, paper_k=True),
        "exp9_pm_changes": both,
        "exp9_carry_forward": forecast_data.carry_forward_table(method=METHOD),
        "exp9_text_values": text_values(table),
        "exp9_chain_sensitivity": summarise(chains, ["method", "group", "measure", "quarter"]),
        "exp9_family_sensitivity": summarise(family_runs, ["method", "measure", "quarter"]),
    })
    plot_specifications(both)


if __name__ == "__main__":
    main()
