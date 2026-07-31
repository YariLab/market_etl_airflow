"""Extract: public daily OHLCV from Yahoo Finance with local CSV fallback."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from src.config import DATA_RAW, SYMBOL


YAHOO_CHART_URL = (
    "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    "?interval=1d&range=5y"
)
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


def extract_from_api(symbol: str = SYMBOL) -> pd.DataFrame:
    url = YAHOO_CHART_URL.format(symbol=symbol.upper())
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    payload = resp.json()
    result = (payload.get("chart") or {}).get("result") or []
    if not result:
        error = (payload.get("chart") or {}).get("error")
        raise ValueError(f"Empty Yahoo response: {error}")

    chart = result[0]
    timestamps = chart.get("timestamp") or []
    quote = (chart.get("indicators") or {}).get("quote") or [{}]
    q = quote[0]

    df = pd.DataFrame(
        {
            "Date": [datetime.fromtimestamp(ts, timezone.utc).date() for ts in timestamps],
            "Open": q.get("open"),
            "High": q.get("high"),
            "Low": q.get("low"),
            "Close": q.get("close"),
            "Volume": q.get("volume"),
        }
    )
    df = df.dropna(subset=["Close"])
    if df.empty:
        raise ValueError("Empty dataset from Yahoo Finance")

    df["symbol"] = symbol.upper()
    df["source"] = "yahoo"
    df["extracted_at"] = datetime.now(timezone.utc)
    return df


def extract_from_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "symbol" not in df.columns:
        df["symbol"] = SYMBOL.upper()
    df["source"] = "csv"
    df["extracted_at"] = datetime.now(timezone.utc)
    return df


def save_raw(df: pd.DataFrame, symbol: str = SYMBOL) -> Path:
    out = DATA_RAW / f"{symbol.upper()}_raw.csv"
    df.to_csv(out, index=False)
    return out


def run_extract(symbol: str = SYMBOL, csv_fallback: Path | None = None) -> str:
    try:
        df = extract_from_api(symbol)
    except Exception as exc:
        if csv_fallback and csv_fallback.exists():
            print(f"API failed ({exc}). Using CSV fallback.")
            df = extract_from_csv(csv_fallback)
        else:
            raise
    path = save_raw(df, symbol)
    print(f"Extracted {len(df)} rows -> {path}")
    return str(path)


if __name__ == "__main__":
    run_extract()
