CREATE TABLE IF NOT EXISTS raw_market_daily (
    id              BIGSERIAL PRIMARY KEY,
    symbol          TEXT NOT NULL,
    trade_date      DATE NOT NULL,
    open_price      NUMERIC(18, 6),
    high_price      NUMERIC(18, 6),
    low_price       NUMERIC(18, 6),
    close_price     NUMERIC(18, 6),
    volume          BIGINT,
    source          TEXT NOT NULL DEFAULT 'yahoo',
    extracted_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (symbol, trade_date)
);

CREATE TABLE IF NOT EXISTS mart_market_daily (
    id              BIGSERIAL PRIMARY KEY,
    symbol          TEXT NOT NULL,
    trade_date      DATE NOT NULL,
    close_price     NUMERIC(18, 6) NOT NULL,
    volume          BIGINT,
    return_1d       NUMERIC(18, 8),
    ma_7            NUMERIC(18, 6),
    ma_30           NUMERIC(18, 6),
    volatility_7    NUMERIC(18, 8),
    loaded_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (symbol, trade_date)
);

CREATE INDEX IF NOT EXISTS idx_raw_symbol_date
    ON raw_market_daily (symbol, trade_date);

CREATE INDEX IF NOT EXISTS idx_mart_symbol_date
    ON mart_market_daily (symbol, trade_date);