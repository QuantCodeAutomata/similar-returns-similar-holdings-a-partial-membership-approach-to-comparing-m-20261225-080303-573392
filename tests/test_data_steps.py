"""Cohort construction, return panels and holdings overlap (paper s. 3.1 and s. 3.5)."""

import numpy as np
import pandas as pd
import pytest

from src import cohort, config, holdings


def _returns(rows: list[tuple]) -> pd.DataFrame:
    table = pd.DataFrame(rows, columns=["class_id", "report_date", "filing_date", "month", "ret", "accession"])
    table["report_date"] = pd.to_datetime(table["report_date"])
    table["filing_date"] = pd.to_datetime(table["filing_date"])
    table["month"] = pd.PeriodIndex(table["month"], freq="M")
    return table


def test_public_returns_applies_filing_cutoff_and_sixty_day_lag():
    table = _returns([
        ("C1", "2024-08-31", "2024-10-25", "2024-08", 1.0, "a"),
        ("C1", "2024-08-31", "2025-02-01", "2024-08", 9.0, "b"),  # amendment filed after the decision date
        ("C1", "2024-11-30", "2024-12-20", "2024-11", 2.0, "c"),  # filed in time, period end < 60 days old
    ])
    visible = cohort.public_returns(table, "2024-12-31")
    assert visible["ret"].tolist() == [1.0]


def test_return_panel_drops_incomplete_funds():
    rows = [("C1", "2024-02-29", "2024-04-01", month, value, "a") for month, value in (("2024-01", 1.0), ("2024-02", 3.0))]
    rows.append(("C2", "2024-02-29", "2024-04-01", "2024-02", 5.0, "b"))
    panel = cohort.return_panel(_returns(rows), pd.Series({"A": "C1", "B": "C2"}), ("2024-01", "2024-02"), "2024-12-31")
    assert panel.index.tolist() == ["A"]
    centred = cohort.centre(panel)
    assert np.allclose(centred.to_numpy(), [[-1.0, 1.0]])


def test_study_roster_tables_match_paper_counts():
    for roster, funds, families in ((config.DEVELOPMENT_ROSTER, 148, 16), (config.HELD_OUT_ROSTER, 178, 18)):
        tickers = [t for _, joined in roster for t in joined.split(",")]
        assert len(tickers) == len(set(tickers)) == funds
        assert len(roster) == families
        assert max(len(joined.split(",")) for _, joined in roster) <= config.MAX_PORTFOLIOS_PER_FAMILY


def test_screen_funds_applies_size_share_and_name_rules():
    filings = pd.DataFrame({
        "series_id": ["S1", "S2", "S3", "S4"], "report_date": pd.to_datetime(["2022-03-31"] * 4),
        "filing_date": pd.to_datetime(["2022-05-20"] * 4), "accession": list("abcd"),
        "net_assets": [2e8, 5e7, 2e8, 2e8], "us_common_value": [1.8e8, 4.5e7, 1.0e8, 1.9e8],
    })
    roster = pd.DataFrame({
        "series_id": ["S1", "S2", "S3", "S4"], "ticker": ["AAAAX", "BBBBX", "CCCCX", "DDDDX"],
        "series_name": ["Growth Fund", "Value Fund", "Core Fund", "500 Index Fund"],
    })
    assert cohort.screen_funds(filings, roster)["series_id"].tolist() == ["S1"]


def test_fund_weights_coverage_rule_and_normalisation():
    positions = pd.DataFrame({"cusip": ["037833100", "594918104", None, "000000000"], "value": [60.0, 30.0, 10.0, -5.0]})
    categories = pd.Series({"037833100": "Large | Hardw"})
    result = holdings.fund_weights(positions, categories)
    assert result["stock_coverage"] == pytest.approx(0.9) and result["stock_ok"]
    assert result["stock"].sum() == pytest.approx(1.0)
    assert result["group_coverage"] == pytest.approx(0.6) and not result["group_ok"]


def test_overlap_of_weights_is_sum_of_minima():
    weights = np.array([[0.6, 0.4, 0.0], [0.5, 0.0, 0.5], [0.0, 0.0, 1.0]])
    overlap = holdings.overlap_of_weights(weights)
    assert overlap[0, 1] == pytest.approx(0.5)
    assert overlap[0, 2] == 0.0
    assert np.allclose(np.diag(overlap), 1.0) and np.allclose(overlap, overlap.T)


def test_overlap_matrix_requires_other_family_and_same_date():
    weight = pd.Series({"X": 1.0})
    snapshot = pd.DataFrame({
        "report_date": pd.to_datetime(["2025-03-31", "2025-03-31", "2025-02-28"]),
        "stock": [weight, weight, weight], "stock_ok": [True, True, True],
    }, index=["A", "B", "C"])
    families = pd.Series({"A": "f1", "B": "f2", "C": "f3"})
    matrix = holdings.overlap_matrix(snapshot, families, "stock")
    assert matrix.loc["A", "B"] == 1.0 and np.isnan(matrix.loc["A", "C"]) and np.isnan(matrix.loc["A", "A"])
    assert holdings.overlap_matrix(snapshot, families, "stock", same_date=False).loc["A", "C"] == 1.0


def test_latest_filing_and_public_snapshot_do_not_look_ahead():
    raw = pd.DataFrame({
        "series_id": ["S"] * 2, "report_date": pd.to_datetime(["2024-09-30"] * 2),
        "filing_date": pd.to_datetime(["2024-11-25", "2025-02-10"]), "accession": ["a", "b"],
    })
    assert holdings.latest_filing(raw, "2024-12-31")["accession"].tolist() == ["a"]
    assert holdings.latest_filing(raw)["accession"].tolist() == ["b"]
    snapshots = pd.DataFrame({
        "ticker": ["A", "A"], "report_date": pd.to_datetime(["2024-09-30", "2024-12-31"]),
        "filing_date": pd.to_datetime(["2024-11-25", "2025-02-25"]),
    })
    latest = holdings.latest_public_snapshots(snapshots, "2024-12-31")
    assert latest.loc["A", "report_date"] == pd.Timestamp("2024-09-30")


def test_industry_of_sic():
    sic49 = pd.DataFrame({"abbrev": ["Chips"], "sic_low": [3670], "sic_high": [3679]})
    assert holdings.industry_of_sic("3674", sic49) == "Chips"
    assert holdings.industry_of_sic("9999", sic49) == "Other"
    assert holdings.industry_of_sic(None, sic49) is None
