"""Download and validate the historical inputs used in the project."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from io import BytesIO, StringIO
from pathlib import Path
import json
import re
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

TICKERS = ("NVDA", "AMD", "AVGO", "INTC", "SPY")
FIRST_PRICE = "2020-12-31"
LAST_PRICE = "2025-12-31"
PRICE_SOURCE = "https://finance.yahoo.com/quote/{ticker}/history/"
RF_SOURCE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html"
RF_DOWNLOAD = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"
SNAPSHOT = Path(__file__).resolve().parent / "data" / "historical_inputs.csv"


def read_url(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=15) as response:
        return response.read()


def download_price(ticker):
    """Use Yahoo's adjusted-close field and dates in New York time."""
    start = int(datetime(2020, 12, 31, tzinfo=timezone.utc).timestamp())
    stop = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp())
    params = urlencode({"period1": start, "period2": stop, "interval": "1d"})
    for host in ("query1.finance.yahoo.com", "query2.finance.yahoo.com"):
        try:
            url = f"https://{host}/v8/finance/chart/{ticker}?{params}"
            chart = json.loads(read_url(url))["chart"]["result"][0]
            break
        except (URLError, TimeoutError, ValueError, KeyError, TypeError, IndexError) as error:
            last_error = error
    else:
        raise RuntimeError(f"Yahoo Finance download failed for {ticker}.") from last_error

    dates = (
        pd.to_datetime(chart["timestamp"], unit="s", utc=True)
        .tz_convert("America/New_York").tz_localize(None).normalize()
    )
    values = chart["indicators"]["adjclose"][0]["adjclose"]
    result = pd.Series(values, index=dates, name=ticker, dtype=float).sort_index()
    return result.loc[FIRST_PRICE:LAST_PRICE]


def download_risk_free():
    """Convert the daily RF column from percentage points to decimals."""
    with ZipFile(BytesIO(read_url(RF_DOWNLOAD))) as archive:
        with archive.open(archive.namelist()[0]) as source:
            records = [
                line.strip() for line in source.read().decode("utf-8-sig").splitlines()
                if re.match(r"^\s*\d{8}\s*,", line)
            ]
    table = pd.read_csv(StringIO("\n".join(records)), header=None,
                        names=["date", "market_excess", "SMB", "HML", "RF"])
    table.index = pd.to_datetime(table["date"], format="%Y%m%d")
    return table["RF"].div(100).loc[FIRST_PRICE:LAST_PRICE]


def validate_inputs(data):
    if list(data.columns) != [*TICKERS, "RF"]:
        raise ValueError("Expected five ticker columns and RF.")
    if data.index.has_duplicates or not data.index.is_monotonic_increasing:
        raise ValueError("Input dates must be unique and sorted.")
    if data.shape[0] != 1256 or data.index[0] != pd.Timestamp(FIRST_PRICE) or data.index[-1] != pd.Timestamp(LAST_PRICE):
        raise ValueError("Expected 1,255 trading sessions plus the baseline close.")
    if not np.isfinite(data.to_numpy()).all() or (data[list(TICKERS)] <= 0).any().any():
        raise ValueError("Missing, nonfinite, or nonpositive adjusted price.")
    if (data["RF"].abs() >= 0.01).any():
        raise ValueError("Unexpected scale for the daily risk-free return.")
    return data.rename_axis("Date")


def download_inputs():
    """Join sources by session and detect gaps rather than filling prices."""
    with ThreadPoolExecutor(max_workers=6) as pool:
        rf = pool.submit(download_risk_free)
        price_series = list(pool.map(download_price, TICKERS))
        inputs = pd.concat([*price_series, rf.result()], axis=1)
    return validate_inputs(inputs.sort_index())


def load_inputs():
    if SNAPSHOT.exists():
        historical = pd.read_csv(SNAPSHOT, index_col="Date", parse_dates=["Date"])
        return validate_inputs(historical)
    return download_inputs()


if __name__ == "__main__":
    historical = download_inputs()
    SNAPSHOT.parent.mkdir(exist_ok=True)
    historical.to_csv(SNAPSHOT, float_format="%.12g")
    print(f"Saved {len(historical):,} rows to {SNAPSHOT}")
