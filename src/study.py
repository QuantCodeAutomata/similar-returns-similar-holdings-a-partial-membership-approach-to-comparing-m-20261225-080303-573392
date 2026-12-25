"""Shared inputs of all experiments: cohort, return panels, benchmarks and holdings."""

from functools import lru_cache

import pandas as pd

from data import data_loader
from src import cohort, config, holdings


@lru_cache(maxsize=1)
def universe() -> pd.DataFrame:
    """The paper's 326 portfolios (index ticker) with family, sample and SEC identifiers."""
    return cohort.study_roster(data_loader.load_roster())


@lru_cache(maxsize=1)
def monthly_returns() -> pd.DataFrame:
    """N-PORT monthly total returns of the study funds and the benchmark share classes."""
    roster = data_loader.load_roster()
    extra = [*config.ETF_TICKERS, *config.QQQ_PROXY_TICKERS]
    classes = set(universe()["class_id"]) | set(roster.loc[roster["ticker"].isin(extra), "class_id"])
    return data_loader.load_nport_returns(config.RETURN_DATA_QUARTERS, classes)


def fund_panel(window: tuple[str, str], decision_date: str, sample: str) -> pd.DataFrame:
    """Funds x months total returns (percent) of the funds in ``sample`` with a complete window."""
    funds = universe()
    funds = funds[funds["sample"] == sample]
    return cohort.return_panel(monthly_returns(), funds["class_id"], window, decision_date)


def _nport_panel(tickers: list[str], window: tuple[str, str], decision_date: str) -> pd.DataFrame:
    roster = data_loader.load_roster()
    classes = roster[roster["ticker"].isin(tickers)].set_index("ticker")["class_id"]
    missing = set(tickers) - set(classes.index)
    if missing:
        raise data_loader.DataError(f"benchmarks missing from the SEC roster: {sorted(missing)}")
    return cohort.return_panel(monthly_returns(), classes.loc[tickers], window, decision_date, complete_only=False)


def _nasdaq100_returns(window: tuple[str, str], decision_date: str) -> pd.Series:
    """QQQ does not file N-PORT: the first configured tracker with the full window stands in."""
    proxies = _nport_panel(list(config.QQQ_PROXY_TICKERS), window, decision_date)
    complete = proxies.dropna()
    if complete.empty:
        raise data_loader.DataError(f"no Nasdaq-100 tracker covers {window}")
    return complete.iloc[0]


def _adjusted_price_returns(tickers: list[str], window: tuple[str, str]) -> pd.DataFrame:
    closes, _ = data_loader.load_adjusted_closes(tuple(tickers), config.ETF_PRICE_START, config.ETF_PRICE_END)
    month_end = closes.groupby(closes.index.to_period("M")).last()
    returns = 100.0 * month_end.pct_change(fill_method=None)
    return returns.reindex(cohort.month_range(window)).T.loc[tickers]


def etf_returns(window: tuple[str, str], decision_date: str, source: str = config.ETF_RETURN_SOURCE) -> pd.DataFrame:
    """ETFs x months total returns (percent) of the 20 benchmarks (paper Table 1)."""
    tickers = list(config.ETF_TICKERS)
    if source == "nport":
        filers = [t for t in tickers if t != "QQQ"]
        panel = _nport_panel(filers, window, decision_date)
        panel.loc["QQQ"] = _nasdaq100_returns(window, decision_date)
    elif source == "dataloader":
        panel = _adjusted_price_returns(tickers, window)
        if tuple(window) in config.SOXX_NPORT_WINDOWS:
            panel.loc["SOXX"] = _nport_panel(["SOXX"], window, decision_date).loc["SOXX"]
    else:
        raise ValueError(f"unknown ETF return source {source!r}")
    panel = panel.loc[tickers]
    gaps = panel.index[panel.isna().any(axis=1)].tolist()
    if gaps:
        raise data_loader.DataError(f"benchmarks with missing months in {window}: {gaps}")
    return panel


def _size_etf_series() -> dict[str, str]:
    roster = data_loader.load_roster()
    series = roster.drop_duplicates("ticker").set_index("ticker")["series_id"]
    return {
        "large": series[config.SIZE_ETF_LARGE],
        "mid": series[config.SIZE_ETF_MID],
        "small": series[config.SIZE_ETF_SMALL],
    }


@lru_cache(maxsize=1)
def snapshots() -> pd.DataFrame:
    """Holdings snapshots of every study fund (all filing versions resolved to the last one)."""
    funds = universe()
    etf_series = _size_etf_series()
    raw = data_loader.load_nport_holdings(
        config.HOLDINGS_DATA_QUARTERS, set(funds["series_id"]) | set(etf_series.values())
    )
    raw = holdings.latest_filing(raw)
    own = raw[raw["series_id"].isin(funds["series_id"])]
    etf = raw[raw["series_id"].isin(etf_series.values())]
    etf = etf.assign(cusip=holdings.fill_cusips_by_name(etf, etf, data_loader.normalize_issuer))
    own = own.assign(label_cusip=holdings.fill_cusips_by_name(own, etf, data_loader.normalize_issuer))
    named = own.assign(cusip=holdings.usable_cusip(own["cusip"]).fillna(own["label_cusip"])).dropna(subset=["cusip"])
    issuer_names = named.drop_duplicates("cusip").set_index("cusip")["name"].to_dict()
    sic49 = data_loader.load_sic49()
    codes = data_loader.load_cusip_sic(set(issuer_names), issuer_names)
    industry = pd.Series({c: holdings.industry_of_sic(s, sic49) for c, s in codes.items()}, dtype=object)
    return holdings.build_snapshots(own, funds["series_id"], etf, etf_series, industry.dropna())


def families(sample: str) -> pd.Series:
    """Ticker -> family for one sample, in roster order."""
    funds = universe()
    return funds.loc[funds["sample"] == sample, "family"]


def later_overlap(quarter: str, measure: str, sample: str, tickers: pd.Index) -> pd.DataFrame:
    """Cross-family overlap matrix of ``tickers`` for the holdings of ``quarter`` (NaN = ineligible)."""
    return holdings.overlap_matrix(
        holdings.snapshots_for_quarter(snapshots(), quarter), families(sample).loc[tickers], measure
    )


def earlier_overlap(decision_date: str, measure: str, sample: str, tickers: pd.Index) -> pd.DataFrame:
    """Overlap in the latest reports public at ``decision_date`` (paper s. 3.1.1)."""
    latest = holdings.latest_public_snapshots(snapshots(), decision_date)
    return holdings.overlap_matrix(latest, families(sample).loc[tickers], measure, same_date=False)


def fitting_overlap(date: str, measure: str, tickers: pd.Index) -> pd.DataFrame:
    """Development-pair overlap on the regression outcome date ``date`` (paper s. 5).

    Only reports filed inside the paper's filing window for that date enter.
    """
    first, last = config.FIT_FILING_WINDOWS[date]
    reports = holdings.snapshots_at_date(snapshots(), date)
    reports = reports[reports["filing_date"].between(pd.Timestamp(first), pd.Timestamp(last))]
    return holdings.overlap_matrix(reports, families("development").loc[tickers], measure)
