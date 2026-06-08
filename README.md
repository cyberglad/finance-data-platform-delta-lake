# Finance Data Platform — Swiss Re Style

Production-grade finance data platform on **Azure Databricks / Spark**, following Medallion Architecture (Bronze → Silver → Gold).

## Architecture

```
External Sources ──► Bronze (raw) ──► Silver (cleansed) ──► Gold (business)
     ADLS Gen2            Delta Lake          Delta Lake          Delta Lake
```

## Stack

| Layer | Technology |
|-------|-----------|
| Compute | Azure Databricks (Spark 3.5) |
| Storage | Azure Data Lake Storage Gen2 |
| Orchestration | Databricks Workflows / GitLab CI |
| IaC | Terraform |
| Format | Delta Lake |
| Quality | Great Expectations |
| Secrets | Azure Key Vault |
| Monitoring | Azure Monitor + Databricks Lakehouse Monitoring |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp config/dev.yaml.example config/dev.yaml
# Edit with your Azure credentials

# 3. Run locally with Docker (no Databricks needed)
docker-compose up

# 4. Deploy to Databricks
make deploy ENV=dev
```

## Project Structure

```
├── infra/             # Terraform IaC
├── pipelines/         # Bronze / Silver / Gold ETL
├── src/               # Shared library code
├── jobs/              # Databricks job definitions
├── tests/             # Unit + integration tests
├── monitoring/        # Alerting & dashboards
└── docs/              # Architecture & runbooks
```

## Finance Domains

- **Market Risk** — VaR, PnL, positions
- **Credit Risk** — exposure, ratings, limits
- **Actuarial** — loss reserves, pricing data
- **Regulatory** — Solvency II, SST reporting feeds

## Development

```bash
make test           # Run all tests
make lint           # Ruff + mypy
make format         # Black + isort
make deploy ENV=dev # Deploy jobs to Databricks dev workspace
```
