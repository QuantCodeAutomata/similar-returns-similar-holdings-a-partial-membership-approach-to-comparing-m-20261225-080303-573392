"""Sharpe returns-based style analysis and returns-only similarity scores (paper s. 1.3, 3.3, 5)."""

import cvxpy as cp
import numpy as np
import pandas as pd

WEIGHT_FLOOR = 1e-6  # solver noise below this is set to zero so that disjoint styles tie exactly


def style_weights(funds: pd.DataFrame, factors: pd.DataFrame, long_only: bool) -> pd.DataFrame:
    """Least-squares ETF weights summing to one for every fund (paper s. 1.3).

    ``funds`` is funds x months and ``factors`` is ETFs x months, both in raw
    returns; both are centred here, which equals a free-intercept fit.
    """
    if list(funds.columns) != list(factors.columns):
        raise ValueError("fund and benchmark months differ")
    x = factors.sub(factors.mean(axis=1), axis=0).to_numpy().T
    z = funds.sub(funds.mean(axis=1), axis=0)
    weight = cp.Variable(x.shape[1])
    target = cp.Parameter(x.shape[0])
    constraints = [cp.sum(weight) == 1] + ([weight >= 0] if long_only else [])
    problem = cp.Problem(cp.Minimize(cp.sum_squares(target - x @ weight)), constraints)
    rows = []
    for ticker, returns in z.iterrows():
        target.value = returns.to_numpy()
        problem.solve(solver=cp.CLARABEL)
        if problem.status != cp.OPTIMAL:
            raise RuntimeError(f"{ticker}: style regression status {problem.status}")
        solution = weight.value.copy()
        if long_only:
            solution[solution < WEIGHT_FLOOR] = 0.0
            solution /= solution.sum()
        rows.append(solution)
    result = pd.DataFrame(rows, index=funds.index, columns=factors.index)
    assert np.allclose(result.sum(axis=1), 1.0, atol=1e-6)
    return result


def fitted_returns(weights: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Centred fitted returns mu_i = sum_l w_il (f_l - mean f_l): funds x months."""
    centred = factors.sub(factors.mean(axis=1), axis=0)
    return weights[centred.index] @ centred


def overlap_score(weights: np.ndarray) -> np.ndarray:
    """Pairwise sum_l min(w_il, w_i'l)."""
    return np.minimum(weights[:, None, :], weights[None, :, :]).sum(axis=2)


def signed_score(weights: np.ndarray) -> np.ndarray:
    """Pairwise -(1/2) sum_l |w_il - w_i'l| (paper s. 4.1.1)."""
    return -0.5 * np.abs(weights[:, None, :] - weights[None, :, :]).sum(axis=2)


def correlation_score(series: np.ndarray) -> np.ndarray:
    """Pairwise Pearson correlation of the rows."""
    return np.corrcoef(series)


def distance_score(series: np.ndarray) -> np.ndarray:
    """Pairwise -||x_i - x_i'||_2 / sqrt(J) for funds x J rows."""
    squared = ((series[:, None, :] - series[None, :, :]) ** 2).sum(axis=2)
    return -np.sqrt(squared / series.shape[1])


def return_scores(funds: pd.DataFrame, factors: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """All returns-only pair scores on one window, plus the underlying weights.

    Keys: 'sharpe', 'signed_sharpe', 'correlation' (ranking scores, s. 4.1),
    'fitted_distance', 'distance', 'residual_correlation' (forecast inputs,
    s. 5), and the funds x ETF weight tables 'weights', 'signed_weights'.
    """
    long_only = style_weights(funds, factors, long_only=True)
    signed = style_weights(funds, factors, long_only=False)
    centred = funds.sub(funds.mean(axis=1), axis=0).to_numpy()
    fitted = fitted_returns(long_only, factors).to_numpy()
    index = funds.index
    matrices = {
        "sharpe": overlap_score(long_only.to_numpy()),
        "signed_sharpe": signed_score(signed.to_numpy()),
        "correlation": correlation_score(centred),
        "fitted_distance": distance_score(fitted),
        "distance": distance_score(centred),
        "residual_correlation": correlation_score(centred - fitted),
    }
    result = {name: pd.DataFrame(matrix, index=index, columns=index) for name, matrix in matrices.items()}
    result["weights"], result["signed_weights"] = long_only, signed
    return result
