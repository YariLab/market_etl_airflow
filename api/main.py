from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text

from src.config import get_db_url

app = FastAPI(title="Market ETL API", version="1.0.0")
engine = create_engine(get_db_url())


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/mart/{symbol}")
def get_mart(symbol: str, limit: int = Query(30, ge=1, le=365)):
    sql = text(
        """
        SELECT symbol, trade_date, close_price, volume,
               return_1d, ma_7, ma_30, volatility_7, loaded_at
        FROM mart_market_daily
        WHERE symbol = :symbol
        ORDER BY trade_date DESC
        LIMIT :limit
        """
    )
    with engine.connect() as conn:
        rows = conn.execute(sql, {"symbol": symbol.upper(), "limit": limit}).mappings().all()
    if not rows:
        raise HTTPException(status_code=404, detail="No data for symbol")
    return {"symbol": symbol.upper(), "count": len(rows), "items": [dict(r) for r in rows]}