"""Gold pipeline: risk aggregates."""
import os
from src.utils.spark_session import get_spark
from src.transformation.gold_risk_aggregates import run

SILVER_PATH = os.path.abspath("data/lake/silver")
GOLD_PATH   = os.path.abspath("data/lake/gold")

def main(silver_path=SILVER_PATH, gold_path=GOLD_PATH):
    spark = get_spark("GoldRiskAggregates")
    rows = run(spark, silver_path, gold_path)
    print(f"Gold aggregates: {rows} rows written")

if __name__ == "__main__":
    main()
