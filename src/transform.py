"""Transform: clean OHLCV + feature engineering with Pandas/NumPy."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import DATA_PROCESSED, DATA_RAW, SYMBOL


RAW_COLUMNS = {
    "Date": "trade_date",
    "Open": "open_price",
    "High": "high_price",
    "Low": "low_price",
    "Close": "close_price",
    "Volume": "volume",
}


def transform_raw(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.rename(columns=RAW_COLUMNS).copy()

    required = ["trade_date", "open_price", "high_price", "low_price", "close_price", "volume", "symbol"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["trade_date"] = pd.to_datetime(df["trade_date"], errors="coerce").dt.date
    for col in ["open_price", "high_price", "low_price", "close_price", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["trade_date", "close_price"])
    df = df.drop_duplicates(subset=["symbol", "trade_date"], keep="last")
    df = df.sort_values(["symbol", "trade_date"]).reset_index(drop=True)

    # raw layer
    raw_df = df[
        ["symbol", "trade_date", "open_price", "high_price", "low_price", "close_price", "volume", "source", "extracted_at"]
    ].copy()

    # mart / ELT-style features (computed in Python here for learning)
    mart = df[["symbol", "trade_date", "close_price", "volume"]].copy()
    close = mart["close_price"].astype(float).to_numpy()
    mart["return_1d"] = pd.Series(close).pct_change()
    mart["ma_7"] = pd.Series(close).rolling(7).mean()
    mart["ma_30"] = pd.Series(close).rolling(30).mean()
    mart["volatility_7"] = pd.Series(close).pct_change().rolling(7).std()
    # NumPy example: clip extreme returns for demo quality
    mart["return_1d"] = np.clip(mart["return_1d"].to_numpy(), -0.5, 0.5)

    mart = mart.dropna(subset=["ma_30"]).reset_index(drop=True)
    return raw_df, mart


def run_transform(symbol: str = SYMBOL) -> tuple[str, str]:
    raw_path = DATA_RAW / f"{symbol.upper()}_raw.csv"
    df = pd.read_csv(raw_path)
    raw_df, mart_df = transform_raw(df)

    raw_out = DATA_PROCESSED / f"{symbol.upper()}_raw_clean.csv"
    mart_out = DATA_PROCESSED / f"{symbol.upper()}_mart.csv"
    raw_df.to_csv(raw_out, index=False)
    mart_df.to_csv(mart_out, index=False)
    print(f"Transform OK: raw={len(raw_df)}, mart={len(mart_df)}")
    return str(raw_out), str(mart_out)


if __name__ == "__main__":
    run_transform()