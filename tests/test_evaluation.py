"""Ranking, selection, concentration and forecasting measures (paper s. 4, s. 5, Appendices D-E)."""

import numpy as np
import pandas as pd
import pytest

from src import forecasting, ranking

NAN = np.nan


def _toy():
    """Three peers of fund 0 with overlaps 0.9, 0.5, 0.1."""
    overlap = np.full((4, 4), NAN)
    overlap[0, 1:] = [0.9, 0.5, 0.1]
    scores = np.zeros((4, 4))
    scores[0, 1:] = [3.0, 2.0, 1.0]
    return scores, overlap


def test_accuracy_spearman_and_top_x_for_perfect_reversed_and_tied_rankings():
    scores, overlap = _toy()
    assert ranking.pairwise_accuracy(scores, overlap) == 100.0
    assert ranking.pairwise_accuracy(-scores, overlap) == 0.0
    assert ranking.pairwise_accuracy(0 * scores, overlap) == 50.0
    assert ranking.spearman(scores, overlap) == pytest.approx(1.0)
    assert ranking.spearman(0 * scores, overlap) == 0.0
    assert ranking.top_x_overlap(scores, overlap, 1) == pytest.approx(90.0)
    assert ranking.top_x_overlap(0 * scores, overlap, 1) == pytest.approx(50.0)


def test_top_x_averages_over_shortlists_tied_at_the_cut():
    scores, overlap = _toy()
    scores[0, 1:] = [2.0, 1.0, 1.0]
    assert ranking.top_x_overlap(scores, overlap, 2) == pytest.approx(100 * (0.9 + 0.3) / 2)


def test_tie_robustness_drops_comparisons():
    scores, overlap = _toy()
    other = scores.copy()
    other[0, 1:] = [1.0, 1.0, 0.0]
    mistake = scores.copy()
    mistake[0, 1:] = [2.0, 3.0, 1.0]
    assert ranking.pairwise_accuracy(mistake, overlap) == pytest.approx(200 / 3)
    assert ranking.pairwise_accuracy(mistake, overlap, (other,)) == 100.0


def test_least_similar_averages_tied_minimum():
    scores, overlap = _toy()
    scores[0, 1:] = [5.0, 1.0, 1.0]
    selection = ranking.least_similar(scores, overlap)
    assert selection[0].tolist() == [2, 3]
    assert ranking.selected_means(selection, overlap)[0] == pytest.approx(0.3)


def test_concentration_matches_the_paper_example():
    focal = np.r_[np.full(10, 0.1), 0.0]
    peer = np.r_[np.zeros(10), 1.0]
    value = ranking.concentration(np.vstack([focal, peer]), 0.5)
    assert value[0, 1] == pytest.approx(0.275)
    assert (focal**2).sum() == pytest.approx(0.10)
    with pytest.raises(ValueError):
        ranking.concentration(np.vstack([focal, peer]), 1.5)


def test_percentile_of_ranks():
    scores, overlap = _toy()
    percentiles = ranking.percentile_of_ranks(scores, overlap)
    assert np.allclose(percentiles[0, 1:], [100 * 2.5 / 3, 50.0, 100 * 0.5 / 3])


def _pairs(n: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    table = pd.DataFrame({name: rng.uniform(0, 1, n) for name in forecasting.SCORES})
    table["overlap"] = np.clip(0.1 + 0.5 * table["pm"] + 0.2 * table["sharpe"], 0, 1)
    table["ticker_a"] = [f"A{i}" for i in range(n)]
    table["ticker_b"] = [f"B{i}" for i in range(n)]
    return table


def test_ols_and_spline_ridge_recover_a_linear_signal():
    fitting, evaluation = _pairs(400, 0), _pairs(200, 1)
    ols = forecasting.evaluate(forecasting.fit_models(fitting, "ols"), evaluation)
    spline = forecasting.evaluate(forecasting.fit_models(fitting, "spline_ridge"), evaluation)
    assert ols["conventional_pm"]["rmse"] < 1e-8 < ols["conventional"]["rmse"]
    assert spline["conventional_pm"]["rmse"] < spline["pm_only"]["rmse"] < spline["mean"]["rmse"]
    assert ols["mean"]["rmse"] == pytest.approx(spline["mean"]["rmse"])


def test_forecasts_are_clipped_and_spline_is_constant_beyond_range():
    x = np.linspace(0, 1, 50)[:, None]
    for fit in (forecasting.fit_ols, forecasting.fit_spline_ridge):
        predict = fit(x, 2 * x[:, 0] - 0.5)
        values = predict(np.array([[-5.0], [0.5], [5.0]]))
        assert values.min() >= 0.0 and values.max() <= 1.0
    predict = forecasting.fit_spline_ridge(x, 0.5 * x[:, 0])
    assert predict(np.array([[1.0]]))[0] == pytest.approx(predict(np.array([[9.0]]))[0])


def test_errors_are_in_percentage_points():
    result = forecasting.errors(np.array([0.5, 0.2]), np.array([0.4, 0.5]))
    assert result["rmse"] == pytest.approx(np.sqrt((100 + 900) / 2))
    assert result["mae"] == pytest.approx(20.0)
    with pytest.raises(ValueError):
        forecasting.errors(np.array([]), np.array([]))


def test_development_groups_split_same_pairs_and_other_funds():
    fitting = pd.DataFrame({"ticker_a": ["A"], "ticker_b": ["B"]})
    evaluation = pd.DataFrame({"ticker_a": ["B", "A", "C"], "ticker_b": ["A", "C", "D"]})
    groups = forecasting.development_groups(evaluation, fitting)
    assert groups["same_pairs"].index.tolist() == [0]
    assert groups["other_funds"].index.tolist() == [2]
