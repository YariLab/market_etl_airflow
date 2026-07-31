# Market ETL + Airflow

Demo data pipeline for learning and portfolio:

**Extract → Transform → Load → Quality checks → API → Dashboard**

Public market OHLCV data is pulled from Yahoo Finance, cleaned with Python/Pandas/NumPy, loaded into PostgreSQL (`raw` + `mart` tables) with idempotent UPSERT, orchestrated by Apache Airflow, served via FastAPI, and visualized in Power BI.

> Architecture note: transforms currently run in Python (ETL). Table design follows a raw/mart layering style often used in ELT.

## Architecture

```text
Yahoo Finance API / CSV fallback
    → extract.py
    → transform.py (Pandas / NumPy)
    → load.py (PostgreSQL UPSERT)
    → quality.py
    → FastAPI (/mart/{symbol})
    → Power BI dashboard
```

Orchestration: Apache Airflow DAG `market_etl_daily`
(`extract >> transform >> load >> quality_check`)

## Stack

- Python, Pandas, NumPy
- PostgreSQL
- Apache Airflow
- FastAPI
- Docker Compose
- Power BI (dashboard export)

## Project structure

```text
api/                 FastAPI app
dags/                Airflow DAG
src/                 extract / transform / load / quality
sql/                 table DDL
scripts/             local pipeline runner
docs/                screenshots and dashboard PDF
docker-compose.yaml  Postgres + Airflow
```

## Quick start (Windows)

### 1. Clone and setup

```powershell
cd market_etl_airflow
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Start PostgreSQL

```powershell
docker compose up -d postgres
```

### 3. Run pipeline locally (without Airflow)

```powershell
$env:PYTHONPATH="."
python scripts\run_pipeline_local.py
```

### 4. Start API

```powershell
$env:PYTHONPATH="."
uvicorn api.main:app --reload --port 8000
```

- Health: http://127.0.0.1:8000/health
- Data: http://127.0.0.1:8000/mart/AAPL?limit=10

### 5. Start Airflow (optional)

```powershell
docker compose up -d
```

- UI: http://localhost:8080
- Default local demo login: `admin` / `admin`
- Trigger DAG: `market_etl_daily`

> Demo credentials are for local use only. Change them before any shared/production setup.

## Power BI

Dashboard export:

- [`docs/market_mart_dashboard.pdf`](docs/market_mart_dashboard.pdf)

The report was built from `mart_market_daily` (`trade_date` × `close_price`).

## What this demonstrates

- ETL/ELT pipeline design (`raw` + `mart`)
- Idempotent loads (`ON CONFLICT DO UPDATE`)
- Data quality checks after load
- Airflow orchestration (schedule, retries, task dependencies)
- REST access layer with FastAPI
- Analytics visualization with Power BI

## Notes

- Generated CSV files under `data/raw` and `data/processed` are ignored by Git
- `.env` is ignored; use `.env.example` as a template
- Yahoo Finance is used as a public market data source for demo purposes (CSV fallback supported)
