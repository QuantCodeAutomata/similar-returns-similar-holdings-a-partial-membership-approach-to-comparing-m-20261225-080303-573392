"""Shared fixtures; market-data tests run on a small cached slice of SEC filings."""

import os

import numpy as np
import pandas as pd
import pytest
from dotenv import load_dotenv

from data import data_loader
from src import cohort, config

SLICE_TICKERS = ("DODGX", "CAAPX", "BPTRX", "PRBLX", "VDIGX", "FSELX", "IWF", "IWD", "VNQ", "XLK")
SLICE_WINDOW = ("2023-01", "2023-12")
SLICE_DECISION_DATE = "2024-06-30"
SLICE_QUARTERS = ("2023q1", "2023q2", "2023q3", "2023q4", "2024q1", "2024q2")


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "market_data: needs SEC and market data (skipped without API keys)")


@pytest.fixture(scope="session")
def return_slice(request: pytest.FixtureRequest) -> pd.DataFrame:
    """N-PORT monthly total returns (percent) of a few study funds and ETFs, 12 months."""
    load_dotenv()
    if not os.environ.get("DATALOADER_API_KEY"):
        pytest.skip("DATALOADER_API_KEY is not set")
    path = request.config.cache.mkdir("qca_slice") / "returns.pkl"
    if path.exists():
        return pd.read_pickle(path)
    roster = data_loader.load_roster()
    classes = roster[roster["ticker"].isin(SLICE_TICKERS)].set_index("ticker")["class_id"]
    returns = data_loader.load_nport_returns(SLICE_QUARTERS, set(classes))
    panel = cohort.return_panel(returns, classes.loc[list(SLICE_TICKERS)], SLICE_WINDOW, SLICE_DECISION_DATE)
    panel.to_pickle(path)
    return panel


def simulate_returns(n_funds: int, n_patterns: int, n_months: int, noise: float, seed: int = 0):
    """Centred returns generated from the partial membership model with known parameters."""
    rng = np.random.default_rng(seed)
    profiles = rng.normal(0.0, 4.0, size=(n_patterns, n_months))
    profiles -= profiles.mean(axis=1, keepdims=True)
    membership = rng.dirichlet(np.full(n_patterns, 0.5), size=n_funds)
    returns = membership @ profiles + rng.normal(0.0, noise, size=(n_funds, n_months))
    returns -= returns.mean(axis=1, keepdims=True)
    return returns, profiles, membership


@pytest.fixture(scope="session")
def synthetic_pm():
    """(centred returns, true profiles, true memberships): 40 funds, 3 patterns, 24 months."""
    assert config.SEED > 0
    return simulate_returns(40, 3, 24, 0.5)
