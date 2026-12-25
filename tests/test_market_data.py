"""Checks on a reduced slice of real filings (paper s. 1.3 and s. 3.1)."""

import numpy as np
import pytest

from conftest import SLICE_WINDOW
from src import cohort, sharpe

pytestmark = pytest.mark.market_data

FUNDS = ["DODGX", "CAAPX", "BPTRX", "PRBLX", "VDIGX", "FSELX"]
FACTORS = ["IWF", "IWD", "VNQ", "XLK"]


def test_return_slice_has_complete_months_in_percent(return_slice):
    assert list(return_slice.columns) == list(cohort.month_range(SLICE_WINDOW))
    assert set(return_slice.index) >= set(FACTORS) and len(return_slice.index.intersection(FUNDS)) >= 4
    assert 1.0 < return_slice.to_numpy().std() < 15.0


def test_style_fit_on_real_returns(return_slice):
    funds = return_slice.loc[return_slice.index.intersection(FUNDS)]
    weights = sharpe.style_weights(funds, return_slice.loc[FACTORS], long_only=True)
    assert np.allclose(weights.sum(axis=1), 1.0) and (weights.to_numpy() >= 0).all()
    if "FSELX" in weights.index:  # semiconductor fund: technology and growth dominate
        assert weights.loc["FSELX", ["XLK", "IWF"]].sum() > 0.6
