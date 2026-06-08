"""
Bronze pipeline entry point: Market Risk ingestion.
Run on Databricks: dbx run bronze_market_risk
Run locally:       python -m pipelines.bronze.ingest_market_risk
"""
import argparse
from src.utils.spark_session import get_spark
from src.ingestion.market_risk_ingestor import MarketRiskIngestor

BRONZE_PATH = "s3a://bronze/finance"    # local MinIO
# BRONZE_PATH = "abfss://bronze@<account>.dfs.core.windows.net/finance"  # Azure

def main(source_path: str, bronze_path: str = BRONZE_PATH):
    spark = get_spark("BronzeMarketRisk")
    ingestor = MarketRiskIngestor(spark, bronze_path, source_path)
    result = ingestor.run()
    print(f"Ingested {result.rows_written} rows from {result.source}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True, help="Path to source CSV/Parquet")
    p.add_argument("--bronze-path", default=BRONZE_PATH)
    args = p.parse_args()
    main(args.source, args.bronze_path)
