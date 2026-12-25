"""Holdings snapshots, size-and-industry labels and overlap measures (paper s. 3.5)."""

import re

import numpy as np
import pandas as pd

from src import config

MEASURES = ("group", "stock")  # size-and-industry categories, exact stocks
CUSIP_PATTERN = re.compile(r"^[0-9A-Z*@#]{9}$")


def usable_cusip(cusip: pd.Series) -> pd.Series:
    """CUSIP strings that identify a security; placeholders become NaN."""
    text = cusip.fillna("").str.strip().str.upper()
    valid = text.str.match(CUSIP_PATTERN) & ~text.isin({"000000000", "999999999"})
    return text.where(valid)


def latest_filing(holdings: pd.DataFrame, cutoff: str | None = None) -> pd.DataFrame:
    """Keep, for every (series, holdings date), the last version filed by ``cutoff``."""
    if cutoff is not None:
        holdings = holdings[holdings["filing_date"] <= pd.Timestamp(cutoff)]
    versions = holdings[["series_id", "report_date", "filing_date", "accession"]].drop_duplicates()
    keep = versions.sort_values(["filing_date", "accession"]).drop_duplicates(["series_id", "report_date"], keep="last")
    return holdings[holdings["accession"].isin(keep["accession"])]


def industry_of_sic(sic: str | None, sic49: pd.DataFrame) -> str | None:
    """Fama-French 49 industry of a SIC code; codes outside all ranges are 'Other'."""
    if sic is None or not str(sic).strip():
        return None
    code = int(sic)
    hit = sic49[(sic49["sic_low"] <= code) & (code <= sic49["sic_high"])]
    return hit["abbrev"].iloc[0] if len(hit) else "Other"


def fill_cusips_by_name(positions: pd.DataFrame, reference: pd.DataFrame, issuer_key) -> pd.Series:
    """CUSIPs of ``positions``; missing ones take the latest CUSIP ``reference`` gives the issuer.

    ``issuer_key`` maps an issuer name to its matching key. Companies domiciled
    abroad are often reported without a CUSIP.
    """
    known = pd.DataFrame({
        "key": reference["name"].map(issuer_key),
        "cusip": usable_cusip(reference["cusip"]),
        "date": reference["report_date"],
    }).dropna()
    latest = known[known["key"] != ""].sort_values("date").drop_duplicates("key", keep="last")
    return usable_cusip(positions["cusip"]).fillna(positions["name"].map(issuer_key).map(latest.set_index("key")["cusip"]))


def size_labels(etf_holdings: pd.DataFrame, etf_series: dict[str, str], date: pd.Timestamp) -> pd.Series:
    """CUSIP -> 'Large' | 'Mid' | 'Small' from the index ETFs' reports nearest to ``date``.

    ``etf_series`` maps the roles 'large', 'mid' and 'small' to series ids. The
    large-cap ETF holds the Russell 1000, so its mid-cap members are relabelled.
    """
    labels: dict[str, str] = {}
    for role in ("small", "large", "mid"):
        own = etf_holdings[etf_holdings["series_id"] == etf_series[role]]
        if own.empty:
            raise ValueError(f"no holdings for the {role}-cap ETF")
        dates = pd.Series(own["report_date"].unique())
        nearest = dates.iloc[(dates - date).abs().argmin()]
        members = usable_cusip(own.loc[own["report_date"] == nearest, "cusip"]).dropna()
        labels.update(dict.fromkeys(members, role.capitalize()))
    return pd.Series(labels, dtype=object)


def fund_weights(positions: pd.DataFrame, categories: pd.Series) -> dict:
    """Weights and coverage of one fund's long common-stock positions.

    ``categories`` maps CUSIP to a size-and-industry category; a ``label_cusip``
    column, if present, identifies the company for that measure. Weights are value
    shares among the usable positions of each measure and sum to one; a measure
    is usable if it covers at least ``MIN_COVERAGE`` of long common-stock value.
    """
    positions = positions[positions["value"] > 0]
    total = positions["value"].sum()
    cusip = usable_cusip(positions["cusip"])
    result = {}
    company = positions["label_cusip"] if "label_cusip" in positions else cusip
    for measure, keys in (("group", company.map(categories)), ("stock", cusip)):
        by_key = positions["value"].groupby(keys).sum()  # NaN keys are dropped
        covered = by_key.sum()
        coverage = covered / total if total > 0 else 0.0
        result[measure] = by_key / covered if covered > 0 else by_key
        result[f"{measure}_coverage"] = coverage
        result[f"{measure}_ok"] = bool(coverage >= config.MIN_COVERAGE)
    return result


def build_snapshots(
    holdings: pd.DataFrame, series_of: pd.Series, etf_holdings: pd.DataFrame,
    etf_series: dict[str, str], industry: pd.Series,
) -> pd.DataFrame:
    """One row per (ticker, holdings date) with weight vectors and coverage flags.

    ``series_of`` maps ticker to series id; ``industry`` maps CUSIP to a
    Fama-French industry. ``holdings`` must hold one filing version per date.
    """
    ticker_of = {series: ticker for ticker, series in series_of.items()}
    cache: dict[pd.Timestamp, pd.Series] = {}
    rows = []
    for (series_id, date), positions in holdings.groupby(["series_id", "report_date"]):
        if series_id not in ticker_of:
            continue
        quarter_end = date + pd.offsets.QuarterEnd(0)
        if quarter_end not in cache:
            size = size_labels(etf_holdings, etf_series, date)
            both = size.index.intersection(industry.dropna().index)
            cache[quarter_end] = size[both] + " | " + industry[both]
        rows.append(
            {
                "ticker": ticker_of[series_id], "report_date": date,
                "filing_date": positions["filing_date"].max(), **fund_weights(positions, cache[quarter_end]),
            }
        )
    return pd.DataFrame(rows)


def snapshots_for_quarter(snapshots: pd.DataFrame, quarter: str) -> pd.DataFrame:
    """Each fund's last holdings date inside calendar quarter ``quarter``, indexed by ticker."""
    inside = snapshots[snapshots["report_date"].dt.to_period("Q") == pd.Period(quarter, freq="Q")]
    return inside.sort_values("report_date").drop_duplicates("ticker", keep="last").set_index("ticker")


def snapshots_at_date(snapshots: pd.DataFrame, date: str) -> pd.DataFrame:
    """Snapshots with holdings date exactly ``date``, indexed by ticker."""
    return snapshots[snapshots["report_date"] == pd.Timestamp(date)].set_index("ticker")


def latest_public_snapshots(snapshots: pd.DataFrame, decision_date: str) -> pd.DataFrame:
    """Each fund's most recent holdings date public by ``decision_date`` (paper s. 3.1.1)."""
    public = snapshots[snapshots["filing_date"] <= pd.Timestamp(decision_date)]
    return public.sort_values("report_date").drop_duplicates("ticker", keep="last").set_index("ticker")


def weight_matrix(snapshot: pd.DataFrame, tickers: pd.Index, measure: str) -> np.ndarray:
    """Funds x keys weight matrix (zero rows for funds without a usable snapshot)."""
    usable = [t for t in tickers if t in snapshot.index and snapshot.at[t, f"{measure}_ok"]]
    if not usable:
        return np.zeros((len(tickers), 1))
    wide = pd.concat({t: snapshot.at[t, measure] for t in usable}, axis=1).fillna(0.0)
    return wide.reindex(columns=tickers).fillna(0.0).to_numpy().T


def overlap_of_weights(weights: np.ndarray) -> np.ndarray:
    """H[i, j] = sum_g min(w_ig, w_jg) for a funds x keys matrix of nonnegative weights."""
    n = len(weights)
    overlap = np.zeros((n, n))
    for i in range(n):
        own = weights[i] > 0
        overlap[i] = np.minimum(weights[:, own], weights[i, own]).sum(axis=1)
    return overlap


def overlap_matrix(
    snapshot: pd.DataFrame, families: pd.Series, measure: str, same_date: bool = True,
) -> pd.DataFrame:
    """Overlap of every eligible cross-family pair; NaN for ineligible pairs.

    A pair is eligible if both funds have a usable snapshot for ``measure``,
    belong to different families and, with ``same_date``, report the same
    holdings date. ``families`` (ticker -> family) defines the rows and columns.
    """
    tickers = families.index
    usable = np.array([t in snapshot.index and bool(snapshot.at[t, f"{measure}_ok"]) for t in tickers])
    eligible = np.outer(usable, usable)
    family = families.to_numpy()
    eligible &= family[:, None] != family[None, :]
    if same_date:
        dates = snapshot["report_date"].reindex(tickers).to_numpy()
        eligible &= dates[:, None] == dates[None, :]
    overlap = overlap_of_weights(weight_matrix(snapshot, tickers, measure))
    return pd.DataFrame(np.where(eligible, np.clip(overlap, 0.0, 1.0), np.nan), index=tickers, columns=tickers)
