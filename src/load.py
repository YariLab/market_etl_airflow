"""Load: idempotent UPSERT into PostgreSQL (ETL load + ELT mart)."""
from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text

from src.config import DATA_PROCESSED, SYMBOL, get_db_url


def get_engine(host: str | None = None):
    return create_engine(get_db_url(host))


def upsert_raw(df: pd.DataFrame, engine) -> int:
    sql = text(
        """
        INSERT INTO raw_market_daily (
            symbol, trade_date, open_price, high_price, low_price,
            close_price, volume, source, extracted_at
        ) VALUES (
            :symbol, :trade_date, :open_price, :high_price, :low_price,
            :close_price, :volume, :source, :extracted_at
        )
        ON CONFLICT (symbol, trade_date) DO UPDATE SET
            open_price = EXCLUDED.open_price,
            high_price = EXCLUDED.high_price,
            low_price = EXCLUDED.low_price,
            close_price = EXCLUDED.close_price,
            volume = EXCLUDED.volume,
            source = EXCLUDED.source,
            extracted_at = EXCLUDED.extracted_at
        """
    )
    records = df.to_dict(orient="records")
    with engine.begin() as conn:
        conn.execute(sql, records)
    return len(records)


def upsert_mart(df: pd.DataFrame, engine) -> int:
    sql = text(
        """
        INSERT INTO mart_market_daily (
            symbol, trade_date, close_price, volume,
            return_1d, ma_7, ma_30, volatility_7
        ) VALUES (
            :symbol, :trade_date, :close_price, :volume,
            :return_1d, :ma_7, :ma_30, :volatility_7
        )
        ON CONFLICT (symbol, trade_date) DO UPDATE SET
            close_price = EXCLUDED.close_price,
            volume = EXCLUDED.volume,
            return_1d = EXCLUDED.return_1d,
            ma_7 = EXCLUDED.ma_7,
            ma_30 = EXCLUDED.ma_30,
            volatility_7 = EXCLUDED.volatility_7,
            loaded_at = NOW()
        """
    )
    records = df.to_dict(orient="records")
    with engine.begin() as conn:
        conn.execute(sql, records)
    return len(records)


def run_load(symbol: str = SYMBOL, host: str | None = None) -> dict:
    engine = get_engine(host)
    raw_df = pd.read_csv(DATA_PROCESSED / f"{symbol.upper()}_raw_clean.csv")
    mart_df = pd.read_csv(DATA_PROCESSED / f"{symbol.upper()}_mart.csv")

    # normalize date columns for DB
    raw_df["trade_date"] = pd.to_datetime(raw_df["trade_date"]).dt.date
    mart_df["trade_date"] = pd.to_datetime(mart_df["trade_date"]).dt.date
    if "extracted_at" in raw_df.columns:
        raw_df["extracted_at"] = pd.to_datetime(raw_df["extracted_at"], utc=True)

    n_raw = upsert_raw(raw_df, engine)
    n_mart = upsert_mart(mart_df, engine)
    result = {"raw_upserted": n_raw, "mart_upserted": n_mart}
    print(result)
    return result


if __name__ == "__main__":
    run_load()