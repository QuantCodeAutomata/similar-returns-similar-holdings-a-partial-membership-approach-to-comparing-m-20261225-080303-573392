"""Historical fitting pairs and evaluation groups of the overlap forecasts (paper s. 5, Table 12)."""

import numpy as np
import pandas as pd

from src import config, fits, forecasting, membership, peers, reported, study

# decision-date PM window -> (historical fitting window, holdings date of the regression outcome)
FIT_OF = {"eval_2024": ("fit_2024", "2022-03-31"), "eval_2025": ("fit_2025", "2023-03-31")}
GROUPS = ("same_pairs", "other_funds", "held_out")


def patterns_of(window: str, paper_k: bool) -> int:
    """The paper's K of a window if ``paper_k``, otherwise the K selected by WAIC_m."""
    return reported.SELECTED_K[window] if paper_k else fits.selected_k(window)


def score_matrices(period: str, sample: str, paper_k: bool = False) -> dict[str, pd.DataFrame]:
    """The five conventional scores and the PM score of one window."""
    styles = peers.style_scores(period, sample)
    scores = {name: styles[name] for name in forecasting.CONVENTIONAL}
    scores["pm"] = peers.pm_scores(period, sample, patterns_of(period, paper_k))
    return scores


def fitting_pairs(period: str, measure: str, chain: int | None = None, paper_k: bool = False) -> pd.DataFrame:
    """Regression pairs for decision window ``period``; ``chain`` restricts the PM score to one MCMC chain."""
    fit_window, date = FIT_OF[period]
    scores = score_matrices(fit_window, "development", paper_k)
    tickers = peers.window_returns(fit_window, "development").index
    if chain is not None:
        k_num = patterns_of(fit_window, paper_k)
        tau = peers.development_tau(fit_window, k_num)[:, fits.load_fit(fit_window, k_num)["chain"] == chain]
        scores["pm"] = pd.DataFrame(membership.membership_overlap(tau), index=tickers, columns=tickers)
    return forecasting.pair_table(scores, study.fitting_overlap(date, measure, tickers))


def evaluation_pairs(
    period: str, quarter: str, measure: str, fitting: pd.DataFrame, paper_k: bool = False,
) -> dict[str, pd.DataFrame]:
    """The three evaluation groups of one quarter (paper s. 5.1-5.3)."""
    development = forecasting.pair_table(
        score_matrices(period, "development", paper_k), peers.later_overlap(period, quarter, measure, "development")
    )
    held_out = forecasting.pair_table(
        score_matrices(period, "held_out", paper_k), peers.later_overlap(period, quarter, measure, "held_out")
    )
    return {**forecasting.development_groups(development, fitting), "held_out": held_out}


def fitting_summary() -> pd.DataFrame:
    """Funds and pairs behind each historical regression."""
    rows = []
    for period, (fit_window, date) in FIT_OF.items():
        for measure in peers.MEASURES:
            fitting = fitting_pairs(period, measure)
            funds = len(set(fitting["ticker_a"]) | set(fitting["ticker_b"]))
            returns = peers.window_returns(fit_window, "development")
            complete_funds, paper_funds, paper_pairs = reported.FITTING[fit_window]
            rows.append({
                "fit_window": fit_window, "holdings_date": date, "measure": measure,
                "complete_funds": len(returns), "paper_complete_funds": complete_funds,
                "funds": funds, "paper_funds": paper_funds, "pairs": len(fitting), "paper_pairs": paper_pairs,
                "months": returns.shape[1], "K": fits.selected_k(fit_window),
                "mean_overlap": float(fitting["overlap"].mean()),
            })
    return pd.DataFrame(rows)


def coefficient_table() -> pd.DataFrame:
    """OLS coefficients of the conventional regressions with and without the PM score (s. 5);
    ``period`` names the forecast window, ``K`` the number of profiles behind the PM score."""
    rows = []
    for period, measure in ((p, m) for p in FIT_OF for m in peers.MEASURES):
        for paper_k in (False, True):
            fitting = fitting_pairs(period, measure, paper_k=paper_k)
            for model in ("conventional", "conventional_pm"):
                columns = list(forecasting.MODELS[model])
                design = np.column_stack([np.ones(len(fitting)), fitting[columns].to_numpy()])
                beta = np.linalg.lstsq(design, fitting["overlap"].to_numpy(), rcond=None)[0]
                rows += [
                    {"period": period, "measure": measure, "K": "paper" if paper_k else "selected",
                     "model": model, "term": term, "coefficient": value}
                    for term, value in zip(["intercept", *columns], beta)
                ]
    return pd.DataFrame(rows)


def fitting_set_sensitivity(method: str) -> pd.DataFrame:
    """Dec. 2025 forecasts fitted with all March 2023 reports and without the funds in the config."""
    period, quarter = "eval_2025", "2026Q1"
    family = study.families("development")
    dropped = set(family.index[family == config.FIT_SENSITIVITY_FAMILY]) | {config.FIT_SENSITIVITY_TICKER}
    rows = []
    for measure in peers.MEASURES:
        everything = fitting_pairs(period, measure)
        reduced = everything[~everything["ticker_a"].isin(dropped) & ~everything["ticker_b"].isin(dropped)]
        position = reported.column(measure, quarter)
        for fit_set, fitting in (("all reports", everything), ("reduced", reduced)):
            models = forecasting.fit_models(fitting, method)
            for group, pairs in evaluation_pairs(period, quarter, measure, fitting).items():
                for model, result in forecasting.evaluate(models, pairs).items():
                    if model not in ("mean", "conventional", "conventional_pm"):
                        continue
                    paper = reported.FORECAST_RMSE[method][group][model][position]
                    rows.append({
                        "fit_set": fit_set, "measure": measure, "quarter": quarter,
                        "fit_pairs": len(fitting), "paper_fit_pairs": reported.FITTING["fit_2025"][2],
                        "group": group, "model": model, "pairs": len(pairs),
                        "paper_pairs": reported.FORECAST_PAIRS[group][position],
                        "rmse": result["rmse"], "paper_rmse": paper,
                        "verdict": reported.verdict(result["rmse"], paper),
                    })
    return pd.DataFrame(rows)


def forecast_table(method: str, paper_k: bool = False) -> pd.DataFrame:
    """RMSE and MAE of every model, group, measure and quarter for 'ols' or 'spline_ridge'."""
    rows = []
    for measure, quarter in reported.COLUMNS:
        period = dict(config.EVALUATIONS)[quarter]
        fitting = fitting_pairs(period, measure, paper_k=paper_k)
        models = forecasting.fit_models(fitting, method)
        position = reported.column(measure, quarter)
        for group, pairs in evaluation_pairs(period, quarter, measure, fitting, paper_k).items():
            for model, result in forecasting.evaluate(models, pairs).items():
                paper = reported.FORECAST_RMSE[method][group][model][position]
                rows.append({
                    "method": method, "group": group, "measure": measure, "quarter": quarter, "model": model,
                    "pairs": len(pairs), "paper_pairs": reported.FORECAST_PAIRS[group][position],
                    "rmse": result["rmse"], "paper_rmse": paper, "mae": result["mae"],
                    "verdict": reported.verdict(result["rmse"], paper),
                })
    return apply_pm_direction(pd.DataFrame(rows))


def pm_changes(table: pd.DataFrame) -> pd.DataFrame:
    """Error change from adding PM to the five conventional scores (percentage points)."""
    keys = ["method", "group", "measure", "quarter"]
    wide = table.set_index([*keys, "model"])[["rmse", "mae", "paper_rmse"]]
    difference = wide.xs("conventional_pm", level="model") - wide.xs("conventional", level="model")
    changes = difference.rename(
        columns={"rmse": "delta_rmse", "mae": "delta_mae", "paper_rmse": "paper_delta_rmse"}
    ).reset_index()
    changes["verdict"] = [
        reported.verdict(ours, paper) for ours, paper in zip(changes["delta_rmse"], changes["paper_delta_rmse"].round(2))
    ]
    return changes


def apply_pm_direction(table: pd.DataFrame) -> pd.DataFrame:
    """Mark a conventional-plus-PM row as not reproduced when PM moves the RMSE against the paper's direction."""
    table = table.copy()
    keys = ["method", "group", "measure", "quarter"]
    changes = pm_changes(table)
    against = changes[changes["delta_rmse"] * changes["paper_delta_rmse"].round(2) < 0]
    failed = table.set_index(keys).index.isin(against.set_index(keys).index) & (table["model"] == "conventional_pm")
    table.loc[failed, "verdict"] = "not reproduced"
    return table


def carry_forward_table(forecasts: pd.DataFrame | None = None, method: str = "ols") -> pd.DataFrame:
    """Previously reported overlap as the forecast, against every return model on the same held-out pairs."""
    rows = []
    for measure, quarter in reported.COLUMNS:
        period = dict(config.EVALUATIONS)[quarter]
        later = peers.later_overlap(period, quarter, measure, "held_out")
        earlier = peers.earlier_overlap(period, measure, "held_out")
        both = later.where(earlier.notna())
        pairs = forecasting.pair_table(score_matrices(period, "held_out"), both)
        tickers = later.index
        previous = earlier.to_numpy()[tickers.get_indexer(pairs["ticker_a"]), tickers.get_indexer(pairs["ticker_b"])]
        position = reported.column(measure, quarter)
        carry = forecasting.errors(previous, pairs["overlap"])
        models = forecasting.fit_models(fitting_pairs(period, measure), method)
        results = forecasting.evaluate(models, pairs)
        best = min(results, key=lambda name: results[name]["rmse"])
        assert not np.isnan(previous).any()
        rows.append({
            "method": method, "measure": measure, "quarter": quarter, "pairs": len(pairs),
            "carry_forward_rmse": carry["rmse"], "paper_carry_forward_rmse": reported.CARRY_FORWARD_RMSE[position],
            "carry_forward_mae": carry["mae"], "best_return_model": best,
            "best_return_rmse": results[best]["rmse"], "best_return_mae": results[best]["mae"],
            "verdict": reported.verdict(carry["rmse"], reported.CARRY_FORWARD_RMSE[position]),
        })
    return pd.DataFrame(rows)
