"""All market and filing data used by the experiments.

Sources: SEC series/class roster, SEC Form N-PORT quarterly data sets, the
Kenneth R. French SIC-code definitions, Massive reference data (CUSIP and SIC
codes) and the QuantX Dataloader (daily ETF bars). Every download is cached
outside the repository (``config.CACHE_DIR``).
"""

import hashlib
import io
import json
import os
import re
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests
from dotenv import load_dotenv

from src import config

SEC_HEADERS = {"User-Agent": "QCA research quantcode@limex.com"}
ROSTER_URL = (
    "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/"
    "investment_company_series_class_2022.csv"
)
NPORT_URL = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/{quarter}_nport.zip"
SIC49_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Siccodes49.zip"
MASSIVE_ROOT = "https://api.massive.com"
EDGAR_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
EDGAR_REGISTRANTS_URL = "https://www.sec.gov/Archives/edgar/cik-lookup-data.txt"
EDGAR_MAX_CANDIDATES = 4  # registrants tried per issuer name
EDGAR_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
EDGAR_PAUSE_SECONDS = 0.15  # per request in each of two threads, below SEC's 10 requests per second
NAME_SUFFIXES = r"\b(?:INCORPORATED|INC|CORPORATION|CORP|COMPANY|CO|LIMITED|LTD|PLC|LLC|LP|SA|NV|AG|SE|ADR|THE|CLASS [A-C]|DE)\b"
DATALOADER_ROOT = "https://quantx-api.limex.pro/apis/dataloader"
READ_AHEAD = 16 * 1024 * 1024  # bytes fetched per HTTP range request
CHUNK_ROWS = 500_000
RETRY_STATUSES = {429, 500, 502, 503, 504}


class DataError(RuntimeError):
    """A failed request, a missing credential or an unexpected response."""


def _get(url: str, **kwargs) -> requests.Response:
    """GET with bounded retries of transient failures."""
    for attempt in range(5):
        try:
            response = requests.get(url, timeout=600, **kwargs)
        except (requests.ConnectionError, requests.Timeout) as error:
            if attempt == 4:
                raise DataError(f"transient failure: {type(error).__name__} for {url.split('?')[0]}") from error
        else:
            if response.status_code not in RETRY_STATUSES or attempt == 4:
                break
        time.sleep(2**attempt)
    if response.status_code not in (200, 206):
        raise DataError(f"HTTP {response.status_code} for {url.split('?')[0]}")
    return response


def _cache_path(name: str):
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return config.CACHE_DIR / name


def _key(values) -> str:
    return hashlib.sha256(",".join(sorted(values)).encode()).hexdigest()[:12]


# --- SEC roster and French industry definitions ----------------------------------------


def load_roster() -> pd.DataFrame:
    """June 2022 SEC investment company series and class roster."""
    path = _cache_path("roster2022.csv")
    if not path.exists():
        path.write_bytes(_get(ROSTER_URL, headers=SEC_HEADERS).content)
    raw = pd.read_csv(path, dtype=str, encoding="utf-8-sig", encoding_errors="replace")
    columns = {
        "CIK Number": "cik", "Entity Name": "entity_name", "Entity Org Type": "org_type",
        "Series ID": "series_id", "Series Name": "series_name", "Class ID": "class_id",
        "Class Name": "class_name", "Class Ticker": "ticker",
    }
    missing = set(columns) - set(raw.columns)
    if missing:
        raise DataError(f"roster schema changed, missing {sorted(missing)}")
    return raw[list(columns)].rename(columns=columns)


def load_sic49() -> pd.DataFrame:
    """Fama-French 49 industry SIC ranges: columns industry, abbrev, sic_low, sic_high."""
    path = _cache_path("Siccodes49.zip")
    if not path.exists():
        path.write_bytes(_get(SIC49_URL, headers=SEC_HEADERS).content)
    with zipfile.ZipFile(path) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin-1")
    rows, industry, abbrev = [], None, None
    for line in text.splitlines():
        header = re.match(r"^\s*(\d{1,2})\s+([A-Za-z]+)\s", line)
        span = re.match(r"^\s+(\d{4})-(\d{4})", line)
        if span:
            rows.append((industry, abbrev, int(span.group(1)), int(span.group(2))))
        elif header:
            industry, abbrev = int(header.group(1)), header.group(2)
    table = pd.DataFrame(rows, columns=["industry", "abbrev", "sic_low", "sic_high"])
    if table["industry"].nunique() < 48:
        raise DataError("could not parse the 49-industry SIC definitions")
    return table


# --- SEC Form N-PORT data sets -----------------------------------------------------------


class _RangeFile(io.RawIOBase):
    """Seekable read-only view of a remote file, fetched with HTTP range requests."""

    def __init__(self, url: str) -> None:
        self.url, self.pos, self.start, self.buffer = url, 0, 0, b""
        head = requests.head(url, headers=SEC_HEADERS, timeout=120)
        head.raise_for_status()
        self.size = int(head.headers["content-length"])

    def seekable(self) -> bool:
        return True

    def readable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def read(self, n: int = -1) -> bytes:
        if n < 0:
            n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if not (self.start <= self.pos and self.pos + n <= self.start + len(self.buffer)):
            # Small reads are directory lookups; large sequential reads get read-ahead.
            ahead = READ_AHEAD if self.start + len(self.buffer) == self.pos else 1 << 16
            end = min(self.size, self.pos + max(n, ahead))
            response = _get(self.url, headers={**SEC_HEADERS, "Range": f"bytes={self.pos}-{end - 1}"})
            self.buffer, self.start = response.content, self.pos
        data = self.buffer[self.pos - self.start : self.pos - self.start + n]
        self.pos += len(data)
        return data


def _read_member(archive: zipfile.ZipFile, name: str, usecols: list[str], keep=None) -> pd.DataFrame:
    """Read a tab-separated member in chunks, applying ``keep(chunk)`` to each."""
    pieces = []
    with archive.open(name) as handle:
        reader = pd.read_csv(
            handle, sep="\t", usecols=usecols, dtype=str, chunksize=CHUNK_ROWS,
            quoting=3, encoding="utf-8", encoding_errors="replace", on_bad_lines="error",
        )
        for chunk in reader:
            pieces.append(chunk if keep is None else keep(chunk))
    return pd.concat(pieces, ignore_index=True)


def _filings(archive: zipfile.ZipFile) -> pd.DataFrame:
    """One row per N-PORT filing: accession, series_id, dates and net assets."""
    submission = _read_member(
        archive, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "SUB_TYPE", "REPORT_DATE"]
    )
    info = _read_member(
        archive, "FUND_REPORTED_INFO.tsv", ["ACCESSION_NUMBER", "SERIES_ID", "SERIES_NAME", "NET_ASSETS"]
    )
    table = submission.merge(info, on="ACCESSION_NUMBER", how="inner", validate="one_to_one")
    table.columns = [column.lower() for column in table.columns]
    table = table.rename(columns={"accession_number": "accession"})
    for column in ("filing_date", "report_date"):
        table[column] = pd.to_datetime(table[column], format="%d-%b-%Y")
    table["net_assets"] = pd.to_numeric(table["net_assets"])
    return table


def _quarter_returns(quarter: str) -> pd.DataFrame:
    """Monthly class total returns (percent) of every filing in one data-set quarter."""
    path = _cache_path(f"returns_{quarter}.pkl")
    if path.exists():
        return pd.read_pickle(path)
    with zipfile.ZipFile(_RangeFile(NPORT_URL.format(quarter=quarter))) as archive:
        filings = _filings(archive)
        returns = _read_member(
            archive, "MONTHLY_TOTAL_RETURN.tsv",
            ["ACCESSION_NUMBER", "CLASS_ID", "MONTHLY_TOTAL_RETURN1",
             "MONTHLY_TOTAL_RETURN2", "MONTHLY_TOTAL_RETURN3"],
        )
    returns = returns.rename(columns={"ACCESSION_NUMBER": "accession", "CLASS_ID": "class_id"})
    merged = returns.merge(filings[["accession", "series_id", "filing_date", "report_date"]], on="accession")
    frames = []
    # Item B.5 of Form N-PORT: month 3 is the month of the report date.
    for number, lag in ((1, 2), (2, 1), (3, 0)):
        frame = merged[["accession", "series_id", "class_id", "filing_date", "report_date"]].copy()
        frame["month"] = frame["report_date"].dt.to_period("M") - lag
        frame["ret"] = pd.to_numeric(merged[f"MONTHLY_TOTAL_RETURN{number}"], errors="coerce")
        frames.append(frame.dropna(subset=["ret"]))
    table = pd.concat(frames, ignore_index=True)
    if table.empty:
        raise DataError(f"{quarter}: no monthly returns")
    table.to_pickle(path)
    return table


def load_nport_returns(quarters: tuple[str, ...], class_ids: set[str] | None = None) -> pd.DataFrame:
    """Long table (class_id, series_id, filing_date, report_date, month, ret in percent)."""
    with ThreadPoolExecutor(4) as pool:
        frames = list(pool.map(_quarter_returns, quarters))
    if class_ids is not None:
        frames = [frame[frame["class_id"].isin(class_ids)] for frame in frames]
    return pd.concat(frames, ignore_index=True)


HOLDING_COLUMNS = {
    "ACCESSION_NUMBER": "accession", "ISSUER_NAME": "name", "ISSUER_CUSIP": "cusip",
    "CURRENCY_VALUE": "value", "PAYOFF_PROFILE": "payoff", "ASSET_CAT": "asset_cat",
    "INVESTMENT_COUNTRY": "country",
}


def _quarter_holdings(quarter: str, series_ids: set[str]) -> pd.DataFrame:
    """Long common-stock positions of the given series in one data-set quarter."""
    path = _cache_path(f"holdings_{quarter}_{_key(series_ids)}.pkl")
    if path.exists():
        return pd.read_pickle(path)
    with zipfile.ZipFile(_RangeFile(NPORT_URL.format(quarter=quarter))) as archive:
        filings = _filings(archive)
        filings = filings[filings["series_id"].isin(series_ids)]
        wanted = set(filings["accession"])

        def keep(chunk: pd.DataFrame) -> pd.DataFrame:
            mask = (
                chunk["ACCESSION_NUMBER"].isin(wanted)
                & (chunk["ASSET_CAT"] == "EC")
                & (chunk["PAYOFF_PROFILE"] == "Long")
            )
            return chunk[mask]

        holdings = _read_member(archive, "FUND_REPORTED_HOLDING.tsv", list(HOLDING_COLUMNS), keep)
    holdings = holdings.rename(columns=HOLDING_COLUMNS)
    holdings["value"] = pd.to_numeric(holdings["value"], errors="coerce")
    table = holdings.merge(filings[["accession", "series_id", "filing_date", "report_date"]], on="accession")
    if table.empty:
        raise DataError(f"{quarter}: no holdings for the requested series")
    table.to_pickle(path)
    return table


def load_nport_holdings(quarters: tuple[str, ...], series_ids: set[str]) -> pd.DataFrame:
    """Long common-stock positions (EC, long) of ``series_ids`` filed in ``quarters``."""
    with ThreadPoolExecutor(3) as pool:
        frames = list(pool.map(lambda quarter: _quarter_holdings(quarter, series_ids), quarters))
    return pd.concat(frames, ignore_index=True)


def _quarter_screen(quarter: str) -> pd.DataFrame:
    """Every filing of one quarter with its long U.S. common-stock value."""
    path = _cache_path(f"screen_{quarter}.pkl")
    if path.exists():
        return pd.read_pickle(path)
    with zipfile.ZipFile(_RangeFile(NPORT_URL.format(quarter=quarter))) as archive:
        filings = _filings(archive)

        def keep(chunk: pd.DataFrame) -> pd.DataFrame:
            mask = (
                (chunk["ASSET_CAT"] == "EC")
                & (chunk["PAYOFF_PROFILE"] == "Long")
                & (chunk["INVESTMENT_COUNTRY"] == "US")
            )
            values = pd.to_numeric(chunk.loc[mask, "CURRENCY_VALUE"], errors="coerce")
            return values.groupby(chunk.loc[mask, "ACCESSION_NUMBER"]).sum().reset_index()

        values = _read_member(
            archive, "FUND_REPORTED_HOLDING.tsv",
            ["ACCESSION_NUMBER", "CURRENCY_VALUE", "PAYOFF_PROFILE", "ASSET_CAT", "INVESTMENT_COUNTRY"], keep,
        )
    values = values.groupby("ACCESSION_NUMBER")["CURRENCY_VALUE"].sum()
    filings["us_common_value"] = filings["accession"].map(values).fillna(0.0)
    filings.to_pickle(path)
    return filings


def load_screen_filings(quarters: tuple[str, ...]) -> pd.DataFrame:
    """Filings with net assets and long U.S. common-stock value, for the fund screen."""
    with ThreadPoolExecutor(2) as pool:
        return pd.concat(list(pool.map(_quarter_screen, quarters)), ignore_index=True)


# --- Massive reference data: CUSIP -> ticker -> SIC code ---------------------------------


def _massive(path: str, **params) -> dict:
    load_dotenv()
    key = os.environ.get("MASSIVE_API_KEY")
    if not key:
        raise DataError("MASSIVE_API_KEY must be set")
    try:
        response = _get(MASSIVE_ROOT + path, params=params, headers={"Authorization": f"Bearer {key}"})
    except DataError as error:
        if "HTTP 404" in str(error):
            return {}
        raise
    return response.json()


def _sic_of_cusip(cusip: str) -> tuple[str, str | None]:
    """SIC code of the stock identified by ``cusip``; None when Massive has none."""
    for active in ("true", "false"):
        matches = _massive(
            "/v3/reference/tickers", cusip=cusip, market="stocks", active=active, limit=10
        ).get("results") or []
        if matches:
            break
    for match in matches:
        details = _massive(f"/v3/reference/tickers/{match['ticker']}").get("results") or {}
        if not details.get("sic_code") and match.get("delisted_utc"):
            date = (pd.Timestamp(match["delisted_utc"]) - pd.Timedelta(days=5)).strftime("%Y-%m-%d")
            details = _massive(f"/v3/reference/tickers/{match['ticker']}", date=date).get("results") or {}
        if details.get("sic_code"):
            return cusip, str(details["sic_code"])
    return cusip, None


def normalize_issuer(name: str) -> str:
    """Issuer name without punctuation and legal-form suffixes, for name matching."""
    text = re.sub(r"/[A-Z]{2,3}/?", " ", str(name).upper())
    text = re.sub(r"[^A-Z0-9 ]", " ", text.replace("&", " AND "))
    return " ".join(re.sub(NAME_SUFFIXES, " ", text).split())


def _cached_lookup(filename: str, keys: set[str], lookup, threads: int) -> dict[str, str | None]:
    """``lookup(key)`` for every key, cached in a JSON file and saved every 200 keys."""
    path = _cache_path(filename)
    known: dict[str, str | None] = json.loads(path.read_text()) if path.exists() else {}
    missing = sorted(keys - set(known))
    for start in range(0, len(missing), 200):
        with ThreadPoolExecutor(threads) as pool:
            batch = missing[start : start + 200]
            known.update(zip(batch, pool.map(lookup, batch)))
        path.write_text(json.dumps(known))
    return {key: known[key] for key in keys}


def _massive_cik(cusip: str) -> str | None:
    for active in ("true", "false"):
        matches = _massive(
            "/v3/reference/tickers", cusip=cusip, market="stocks", active=active, limit=10
        ).get("results") or []
        for match in matches:
            if match.get("cik"):
                return str(int(match["cik"]))
    return None


def _edgar_sic(cik: str) -> str | None:
    time.sleep(EDGAR_PAUSE_SECONDS)
    try:
        response = _get(EDGAR_SUBMISSIONS_URL.format(cik=int(cik)), headers=SEC_HEADERS)
    except DataError as error:
        if "HTTP 404" in str(error):
            return None
        raise
    return str(response.json().get("sic") or "") or None


def _edgar_names() -> dict[str, str]:
    """Normalised registrant name -> CIK of SEC filers with listed securities."""
    path = _cache_path("company_tickers.json")
    if not path.exists():
        path.write_bytes(_get(EDGAR_TICKERS_URL, headers=SEC_HEADERS).content)
    names: dict[str, str] = {}
    for entry in json.loads(path.read_text()).values():
        names.setdefault(normalize_issuer(entry["title"]), str(entry["cik_str"]))
    return names


def _edgar_registrants(wanted: set[str]) -> dict[str, list[str]]:
    """CIKs of all EDGAR registrants whose normalised name is in ``wanted``, newest first."""
    path = _cache_path("cik_lookup.txt")
    if not path.exists():
        path.write_bytes(_get(EDGAR_REGISTRANTS_URL, headers=SEC_HEADERS).content)
    found: dict[str, list[str]] = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        name, _, cik = line.rstrip(":").rpartition(":")
        key = normalize_issuer(name)
        if key in wanted and cik.isdigit():
            found.setdefault(key, []).append(str(int(cik)))
    return {key: sorted(set(ciks), key=int, reverse=True) for key, ciks in found.items()}


def load_cusip_sic(cusips: set[str], issuer_names: dict[str, str]) -> dict[str, str | None]:
    """SIC codes keyed by CUSIP: Massive ticker details, then SEC EDGAR.

    Where Massive has no SIC code, the company's EDGAR registrant record is used,
    identified by the CIK Massive gives for the CUSIP, else by the issuer name.
    """
    codes = _cached_lookup("cusip_sic.json", cusips, lambda c: _sic_of_cusip(c)[1], 16)
    gaps = {cusip for cusip, code in codes.items() if code is None}
    ciks = _cached_lookup("cusip_cik.json", gaps, _massive_cik, 16)
    names = _edgar_names()
    ciks = {c: cik or names.get(normalize_issuer(issuer_names.get(c, ""))) for c, cik in ciks.items()}
    by_cik = _cached_lookup("cik_sic.json", {cik for cik in ciks.values() if cik}, _edgar_sic, 2)
    codes.update({cusip: by_cik[cik] for cusip, cik in ciks.items() if cik})

    # Issuers still without a code: every EDGAR registrant of the same name.
    keys = {c: normalize_issuer(issuer_names.get(c, "")) for c, code in codes.items() if code is None}
    registrants = _edgar_registrants({key for key in keys.values() if key})
    candidates = {key: found[:EDGAR_MAX_CANDIDATES] for key, found in registrants.items()}
    by_cik = _cached_lookup("cik_sic.json", {cik for found in candidates.values() for cik in found}, _edgar_sic, 2)
    for cusip, key in keys.items():
        codes[cusip] = next((by_cik[cik] for cik in candidates.get(key, []) if by_cik[cik]), None)
    return codes


# --- QuantX Dataloader: daily ETF bars ----------------------------------------------------


def _dataloader(method: str, route: str, body: dict | None = None) -> dict:
    load_dotenv()
    dataloader_key = os.environ.get("DATALOADER_API_KEY")
    massive_key = os.environ.get("MASSIVE_API_KEY")
    if not dataloader_key or not massive_key:
        raise DataError("DATALOADER_API_KEY and MASSIVE_API_KEY must be set")
    headers = {"Authorization": f"Bearer {dataloader_key}"}
    if route == "/fetch-ohlcvs":
        headers["X-Massive-Api-Key"] = massive_key
    for attempt in range(3):
        # Market data: QuantX Dataloader — https://quantx.limex.pro/
        #
        # Price history in this project is loaded through the QuantX Dataloader, a
        # research-ready market-data service available through a REST API and as an
        # MCP server for AI agents. It is built on market data from Massive
        # (https://massive.com/) and prepares every stock history for backtesting:
        #   - prices adjusted for dividends, ready for total-return research;
        #   - one continuous history when a company changes its ticker;
        #   - clean separation when a ticker has belonged to different companies;
        #   - careful corporate-action handling and fine-grained data polishing.
        #
        # Get your DATALOADER_API_KEY at https://quantx.limex.pro/ and your
        # MASSIVE_API_KEY at https://massive.com/.
        response = requests.request(method, DATALOADER_ROOT + route, json=body, headers=headers, timeout=900)
        if response.status_code not in RETRY_STATUSES or attempt == 2:
            break
        time.sleep(float(response.headers.get("Retry-After") or 5 * 2**attempt))
    if response.status_code != 200:
        raise DataError(f"Dataloader {route}: HTTP {response.status_code} {response.text[:300]}")
    return response.json()


def load_adjusted_closes(tickers: tuple[str, ...], start: str, end: str) -> tuple[pd.DataFrame, list[dict]]:
    """Dividend-adjusted daily closes (date x ticker) and the ``ticker_details`` entries."""
    bars_path = _cache_path(f"closes_{_key([*tickers, start, end])}.pkl")
    if bars_path.exists():
        return pd.read_pickle(bars_path)
    request = {
        "tickers": list(tickers), "timeframe": "1d", "start_date": start, "end_date": end,
        "source": "massive", "adjust_dividends": True, "identity_date": end,
    }
    result = _dataloader("POST", "/fetch-ohlcvs", request)["result"]
    details = result.get("ticker_details") or []
    failed = [d["ticker"] for d in details if d.get("error")]
    if failed:
        raise DataError(f"Dataloader could not load {failed}")
    if result.get("data_stored"):
        export = _dataloader("POST", "/save-dataframe", {
            "result_id": result["result_id"], "ticker": "etfs", "dataset_name": "ohlcv",
            "timeframe": "1d", "start_date": start, "end_date": end,
            "file_format": "csv", "data_kind": "ohlcv",
        })
        link = _dataloader("GET", f"/artifacts/{export['result']['artifact_id']}/download")
        wide = pd.read_csv(io.BytesIO(_get(link["result"]["url"]).content))
    else:
        wide = pd.DataFrame(result["ohlcv_df"]["rows"])
    closes = {}
    for detail in details:
        ticker, alias = detail["ticker"], detail.get("alias") or ""
        name = next((n for n in (f"{ticker}_close", f"{alias}_close", "close") if n in wide.columns), None)
        if name is None:
            raise DataError(f"{ticker}: no close column in the Dataloader answer")
        closes[ticker] = wide[name].to_numpy()
    stamps = pd.to_datetime(wide["timestamp"], utc=True).dt.tz_convert("America/New_York")
    table = pd.DataFrame(closes, index=stamps.dt.normalize().dt.tz_localize(None)).sort_index()
    pd.to_pickle((table, details), bars_path)
    return table, details
