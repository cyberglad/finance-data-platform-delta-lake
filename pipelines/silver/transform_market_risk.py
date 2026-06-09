"""Silver pipeline: cleanse and enrich market risk."""
import os
from src.utils.spark_session import get_spark
from src.transformation.silver_market_risk import run
from src.quality.expectations import check_not_null, check_no_duplicates

BRONZE_PATH = os.path.abspath("data/lake/bronze")
SILVER_PATH = os.path.abspath("data/lake/silver")

def main(bronze_path=BRONZE_PATH, silver_path=SILVER_PATH):
    spark = get_spark("SilverMarketRisk")
    run(spark, bronze_path, silver_path)
    df = spark.read.format("delta").load(f"{silver_path}/market_risk")
    r1 = check_not_null(df, ["trade_id", "as_of_date", "currency"], "silver.market_risk")
    r2 = check_no_duplicates(df, ["trade_id", "as_of_date"], "silver.market_risk")
    if not (r1.passed and r2.passed):
        raise RuntimeError(f"Quality gate failed: {r1.failures + r2.failures}")
    print("Silver quality gate passed.")

if __name__ == "__main__":
    main()
