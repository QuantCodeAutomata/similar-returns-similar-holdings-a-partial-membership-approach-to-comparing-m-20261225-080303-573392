"""Fund cohort, screening, share-class choice and monthly return panels (paper s. 3.1)."""

import re

import pandas as pd

from src import config


def study_roster(roster: pd.DataFrame) -> pd.DataFrame:
    """The paper's portfolios (Table 19) with their SEC series and class identifiers.

    Returns a frame indexed by ticker with columns family, sample
    ('development' or 'held_out'), series_id, class_id and series_name.
    """
    rows = [
        (ticker, family, sample)
        for sample, families in (("development", config.DEVELOPMENT_ROSTER), ("held_out", config.HELD_OUT_ROSTER))
        for family, tickers in families
        for ticker in tickers.split(",")
    ]
    table = pd.DataFrame(rows, columns=["ticker", "family", "sample"])
    merged = table.merge(roster[["ticker", "series_id", "class_id", "series_name"]], on="ticker", how="left")
    if len(merged) != len(table) or merged["series_id"].isna().any():
        raise ValueError("every Table 19 ticker must match exactly one share class in the SEC roster")
    assert merged["series_id"].is_unique, "one share class per portfolio"
    return merged.set_index("ticker")


def screen_funds(filings: pd.DataFrame, roster: pd.DataFrame) -> pd.DataFrame:
    """Portfolios passing the first-quarter 2022 screen of paper s. 3.1.

    ``filings`` has one row per N-PORT filing (series_id, report_date,
    filing_date, net_assets, us_common_value). Returns one row per passing series.
    """
    start, end = pd.Timestamp(config.SCREEN_REPORT_START), pd.Timestamp(config.SCREEN_REPORT_END)
    quarter = filings[filings["report_date"].between(start, end)]
    latest = quarter.sort_values(["report_date", "filing_date", "accession"]).groupby("series_id").tail(1)
    large = latest["net_assets"] >= config.MIN_NET_ASSETS_USD
    us_share = latest["us_common_value"] / latest["net_assets"]
    passed = latest[large & (us_share >= config.MIN_US_COMMON_SHARE)]

    classes = roster[roster["ticker"].fillna("").str.match(config.MUTUAL_FUND_TICKER_REGEX)]
    names = classes.groupby("series_id")["series_name"].first()
    excluded = names.str.contains(config.EXCLUDE_NAME_REGEX, flags=re.IGNORECASE, regex=True, na=False)
    eligible = set(names[~excluded].index)
    return passed[passed["series_id"].isin(eligible)].reset_index(drop=True)


def public_returns(returns: pd.DataFrame, decision_date: str) -> pd.DataFrame:
    """Latest public value of each (class_id, month) at ``decision_date``.

    A filing counts if it was filed by the decision date and at least
    ``PUBLIC_LAG_DAYS`` calendar days passed since its period end (footnote 4).
    """
    cutoff = pd.Timestamp(decision_date)
    visible = returns[
        (returns["filing_date"] <= cutoff)
        & (returns["report_date"] <= cutoff - pd.Timedelta(days=config.PUBLIC_LAG_DAYS))
    ]
    ordered = visible.sort_values(["filing_date", "report_date", "accession"])
    return ordered.drop_duplicates(["class_id", "month"], keep="last")


def month_range(window: tuple[str, str]) -> pd.PeriodIndex:
    """Monthly periods from the first to the last month of ``window``, inclusive."""
    return pd.period_range(window[0], window[1], freq="M")


def return_panel(
    returns: pd.DataFrame, class_ids: pd.Series, window: tuple[str, str], decision_date: str,
    complete_only: bool = True,
) -> pd.DataFrame:
    """Portfolios x months panel of monthly total returns in percentage points.

    ``class_ids`` maps the panel's row labels to SEC class identifiers. With
    ``complete_only`` a portfolio missing any month of the window is dropped.
    """
    months = month_range(window)
    visible = public_returns(returns, decision_date)
    visible = visible[visible["month"].isin(months) & visible["class_id"].isin(class_ids)]
    wide = visible.pivot(index="class_id", columns="month", values="ret")
    panel = wide.reindex(index=class_ids.to_numpy(), columns=months)
    panel.index = class_ids.index
    return panel.dropna() if complete_only else panel


def select_share_classes(screened: pd.DataFrame, roster: pd.DataFrame, returns: pd.DataFrame) -> pd.DataFrame:
    """One share class per screened portfolio (paper s. 3.1).

    Among classes with the complete ``SCREEN_WINDOW`` history, take the longest
    available history and break ties by SEC class identifier. Returns columns
    series_id, class_id, ticker, history_months.
    """
    classes = roster[
        roster["series_id"].isin(screened["series_id"])
        & roster["ticker"].fillna("").str.match(config.MUTUAL_FUND_TICKER_REGEX)
    ]
    visible = public_returns(returns[returns["class_id"].isin(classes["class_id"])], config.SCREEN_DECISION_DATE)
    visible = visible[visible["month"] <= pd.Period(config.SCREEN_WINDOW[1], freq="M")]
    required = month_range(config.SCREEN_WINDOW)
    in_window = visible[visible["month"] >= required[0]].groupby("class_id")["month"].nunique()
    history = visible.groupby("class_id")["month"].nunique()
    candidates = classes[classes["class_id"].isin(in_window[in_window == len(required)].index)]
    candidates = candidates.assign(history_months=candidates["class_id"].map(history))
    ordered = candidates.sort_values(["series_id", "history_months", "class_id"], ascending=[True, False, True])
    return ordered.groupby("series_id").head(1)[["series_id", "class_id", "ticker", "history_months"]]


def centre(panel: pd.DataFrame) -> pd.DataFrame:
    """Subtract each row's mean over the window: z_ij = r_ij - mean_j r_ij."""
    return panel.sub(panel.mean(axis=1), axis=0)
