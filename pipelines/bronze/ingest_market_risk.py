"""Bronze pipeline: Market Risk ingestion."""
import argparse, os
from src.utils.spark_session import get_spark
from src.ingestion.market_risk_ingestor import MarketRiskIngestor

BRONZE_PATH = os.path.abspath("data/lake/bronze")

def main(source_path: str, bronze_path: str = BRONZE_PATH):
    spark = get_spark("BronzeMarketRisk")
    ingestor = MarketRiskIngestor(spark, bronze_path, source_path)
    result = ingestor.run()
    print(f"Ingested {result.rows_written} rows from {result.source}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True)
    p.add_argument("--bronze-path", default=BRONZE_PATH)
    args = p.parse_args()
    main(args.source, args.bronze_path)
