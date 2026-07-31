"""Simple data quality checks after load."""
from __future__ import annotations

from sqlalchemy import create_engine, text

from src.config import SYMBOL, get_db_url


def run_quality_checks(symbol: str = SYMBOL, host: str | None = None) -> dict:
    engine = create_engine(get_db_url(host))
    with engine.connect() as conn:
        raw_cnt = conn.execute(
            text("SELECT COUNT(*) FROM raw_market_daily WHERE symbol = :s"),
            {"s": symbol.upper()},
        ).scalar_one()
        mart_cnt = conn.execute(
            text("SELECT COUNT(*) FROM mart_market_daily WHERE symbol = :s"),
            {"s": symbol.upper()},
        ).scalar_one()
        null_close = conn.execute(
            text(
                """
                SELECT COUNT(*) FROM mart_market_daily
                WHERE symbol = :s AND close_price IS NULL
                """
            ),
            {"s": symbol.upper()},
        ).scalar_one()
        dupes = conn.execute(
            text(
                """
                SELECT COUNT(*) FROM (
                    SELECT symbol, trade_date, COUNT(*) c
                    FROM mart_market_daily
                    WHERE symbol = :s
                    GROUP BY 1, 2
                    HAVING COUNT(*) > 1
                ) t
                """
            ),
            {"s": symbol.upper()},
        ).scalar_one()

    result = {
        "symbol": symbol.upper(),
        "raw_count": int(raw_cnt),
        "mart_count": int(mart_cnt),
        "null_close": int(null_close),
        "duplicates": int(dupes),
    }
    if result["mart_count"] == 0:
        raise ValueError("Quality failed: mart is empty")
    if result["null_close"] > 0:
        raise ValueError("Quality failed: null close_price in mart")
    if result["duplicates"] > 0:
        raise ValueError("Quality failed: duplicates in mart")
    print("Quality OK:", result)
    return result


if __name__ == "__main__":
    run_quality_checks()