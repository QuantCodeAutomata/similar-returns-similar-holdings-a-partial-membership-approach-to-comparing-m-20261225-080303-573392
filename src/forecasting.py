"""Regressions that forecast the amount of later holdings overlap (paper s. 5 and Appendix E).

A pair table has one row per unordered fund pair with columns ticker_a,
ticker_b, the score columns in ``SCORES`` and the outcome ``overlap``.
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import SplineTransformer

from src import config

CONVENTIONAL = ("sharpe", "fitted_distance", "correlation", "distance", "residual_correlation")
SCORES = (*CONVENTIONAL, "pm")
MODELS = {
    "mean": (),
    "sharpe_only": ("sharpe",),
    "correlation_only": ("correlation",),
    "pm_only": ("pm",),
    "conventional": CONVENTIONAL,
    "conventional_pm": SCORES,
}
METHODS = ("ols", "spline_ridge")


def pair_table(scores: dict[str, pd.DataFrame], overlap: pd.DataFrame) -> pd.DataFrame:
    """One row per eligible unordered pair (non-NaN overlap) with all score columns."""
    tickers = overlap.index
    upper = np.triu(~np.isnan(overlap.to_numpy()), 1)
    rows, columns = np.nonzero(upper)
    table = pd.DataFrame({"ticker_a": tickers[rows], "ticker_b": tickers[columns]})
    for name in SCORES:
        matrix = scores[name].loc[tickers, tickers].to_numpy()
        table[name] = matrix[rows, columns]
    table["overlap"] = overlap.to_numpy()[rows, columns]
    if table[list(SCORES)].isna().any().any():
        raise ValueError("an eligible pair lacks a score")
    return table


def fit_ols(x: np.ndarray, y: np.ndarray):
    """Least squares with intercept; returns a predictor clipped to [0, 1]."""
    design = np.column_stack([np.ones(len(y)), x])
    coefficients = np.linalg.lstsq(design, y, rcond=None)[0]

    def predict(new: np.ndarray) -> np.ndarray:
        return np.clip(np.column_stack([np.ones(len(new)), new]) @ coefficients, 0.0, 1.0)

    return predict


def fit_spline_ridge(x: np.ndarray, y: np.ndarray):
    """Additive quadratic splines fitted by ridge (Appendix E.1); predictor clipped to [0, 1].

    Minimises mean squared error plus RIDGE_PENALTY * ||gamma||^2 with a free
    intercept. Spline columns are standardised with fitting-set moments, and
    beyond the fitting range each score stays at the nearest endpoint.
    """
    if x.shape[1] == 0:
        return fit_ols(x, y)
    # sklearn SplineTransformer: knots equally spaced from the minimum to the maximum of each score.
    basis = SplineTransformer(
        n_knots=config.SPLINE_KNOTS, degree=config.SPLINE_DEGREE, knots="uniform", extrapolation="constant"
    ).fit(x)
    columns = basis.transform(x)
    mean, scale = columns.mean(axis=0), columns.std(axis=0)
    scale[scale < 1e-12] = 1.0
    standard = (columns - mean) / scale
    # Columns have mean zero, so the unpenalised intercept is the mean outcome.
    intercept = y.mean()
    n_fit, width = standard.shape
    gram = standard.T @ standard / n_fit + config.RIDGE_PENALTY * np.eye(width)
    gamma = np.linalg.solve(gram, standard.T @ (y - intercept) / n_fit)

    def predict(new: np.ndarray) -> np.ndarray:
        values = (basis.transform(new) - mean) / scale
        return np.clip(intercept + values @ gamma, 0.0, 1.0)

    return predict


def fit_models(fitting: pd.DataFrame, method: str) -> dict:
    """Fit every model of ``MODELS`` on the historical pairs with 'ols' or 'spline_ridge'."""
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}")
    fit = fit_ols if method == "ols" else fit_spline_ridge
    y = fitting["overlap"].to_numpy()
    return {name: fit(fitting[list(columns)].to_numpy(), y) for name, columns in MODELS.items()}


def predict_models(models: dict, pairs: pd.DataFrame) -> pd.DataFrame:
    """Forecasts of every model for the evaluation pairs (one column per model)."""
    return pd.DataFrame(
        {name: predict(pairs[list(MODELS[name])].to_numpy()) for name, predict in models.items()},
        index=pairs.index,
    )


def errors(forecast: np.ndarray, outcome: np.ndarray) -> dict:
    """RMSE and MAE in percentage points, each pair weighted equally."""
    difference = 100.0 * (np.asarray(forecast) - np.asarray(outcome))
    if difference.size == 0:
        raise ValueError("no evaluation pairs")
    return {"rmse": float(np.sqrt(np.mean(difference**2))), "mae": float(np.mean(np.abs(difference)))}


def pair_keys(pairs: pd.DataFrame) -> pd.MultiIndex:
    """Order-independent (first, second) ticker keys of a pair table."""
    ordered = np.sort(pairs[["ticker_a", "ticker_b"]].to_numpy().astype(str), axis=1)
    return pd.MultiIndex.from_arrays([ordered[:, 0], ordered[:, 1]])


def development_groups(evaluation: pd.DataFrame, fitting: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split development evaluation pairs into the paper's two development groups (s. 5).

    'same_pairs': the two funds formed a fitting pair; 'other_funds': neither
    fund appeared in any fitting pair.
    """
    keys = pair_keys(evaluation)
    used = pd.Index(fitting["ticker_a"]).union(pd.Index(fitting["ticker_b"]))
    fresh = ~evaluation["ticker_a"].isin(used) & ~evaluation["ticker_b"].isin(used)
    return {"same_pairs": evaluation[keys.isin(pair_keys(fitting))], "other_funds": evaluation[fresh]}


def evaluate(models: dict, pairs: pd.DataFrame) -> dict[str, dict]:
    """RMSE / MAE of every model on one set of evaluation pairs."""
    forecasts = predict_models(models, pairs)
    return {name: errors(forecasts[name], pairs["overlap"]) for name in forecasts}
