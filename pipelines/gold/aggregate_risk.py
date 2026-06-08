"""Gold pipeline: risk aggregates for reporting."""
import argparse
from src.utils.spark_session import get_spark
from src.transformation.gold_risk_aggregates import run

SILVER_PATH = "s3a://silver/finance"
GOLD_PATH   = "s3a://gold/finance"


def main(silver_path=SILVER_PATH, gold_path=GOLD_PATH):
    spark = get_spark("GoldRiskAggregates")
    rows = run(spark, silver_path, gold_path)
    print(f"Gold aggregates: {rows} rows written")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--silver-path", default=SILVER_PATH)
    p.add_argument("--gold-path",   default=GOLD_PATH)
    args = p.parse_args()
    main(args.silver_path, args.gold_path)
