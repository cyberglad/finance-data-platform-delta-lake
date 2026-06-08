# Local Development Setup

## Prerequisites

- Docker + Docker Compose
- Python 3.11+
- Java 11+ (for Spark)

## 1. Start the stack

```bash
make docker-up
```

This starts:
- **Spark Master** — http://localhost:8080
- **2× Spark Workers**
- **MinIO** (ADLS substitute) — http://localhost:9001 (admin/minioadmin)
- **Jupyter** — http://localhost:8888

## 2. Install Python deps

```bash
python -m venv .venv && source .venv/bin/activate
make install
```

## 3. Create MinIO buckets

Open http://localhost:9001, login with minioadmin/minioadmin, create:
- `bronze`
- `silver`
- `gold`
- `landing`

Or via CLI:
```bash
docker exec delta-lake mc alias set local http://localhost:9000 minioadmin minioadmin
docker exec delta-lake mc mb local/bronze local/silver local/gold local/landing
```

## 4. Run a pipeline locally

```bash
# Generate sample data
python scripts/generate_sample_data.py

# Ingest to Bronze
python -m pipelines.bronze.ingest_market_risk --source data/sample/market_risk.csv

# Transform to Silver
python -m pipelines.silver.transform_market_risk

# Aggregate to Gold
python -m pipelines.gold.aggregate_risk
```

## 5. Run tests

```bash
make test
```

## 6. Connect to Databricks (when ready)

```bash
export DATABRICKS_HOST=https://your-workspace.azuredatabricks.net
export DATABRICKS_TOKEN=dapi...
make deploy ENV=dev
```
