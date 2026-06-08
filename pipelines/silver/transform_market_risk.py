"""Silver pipeline: cleanse and enrich market risk."""
import argparse
from src.utils.spark_session import get_spark
from src.transformation.silver_market_risk import run
from src.quality.expectations import check_not_null, check_no_duplicates

BRONZE_PATH = "s3a://bronze/finance"
SILVER_PATH = "s3a://silver/finance"


def main(bronze_path=BRONZE_PATH, silver_path=SILVER_PATH):
    spark = get_spark("SilverMarketRisk")
    run(spark, bronze_path, silver_path)
    # Quality gate
    df = spark.read.format("delta").load(f"{silver_path}/market_risk")
    r1 = check_not_null(df, ["trade_id", "as_of_date", "currency"], "silver.market_risk")
    r2 = check_no_duplicates(df, ["trade_id", "as_of_date"], "silver.market_risk")
    if not (r1.passed and r2.passed):
        raise RuntimeError(f"Quality gate failed: {r1.failures + r2.failures}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--bronze-path", default=BRONZE_PATH)
    p.add_argument("--silver-path", default=SILVER_PATH)
    args = p.parse_args()
    main(args.bronze_path, args.silver_path)
