"""Silver transformation: cleanse + enrich market risk data."""
from __future__ import annotations
from pyspark.sql import SparkSession, DataFrame
import pyspark.sql.functions as F
from src.utils.delta_utils import upsert_delta
from src.utils.logger import get_logger

log = get_logger("transform.silver_market_risk")


def run(spark: SparkSession, bronze_path: str, silver_path: str) -> int:
    """Read Bronze, apply business rules, write Silver. Returns rows written."""
    log.info("Silver transform start", source="market_risk")

    df = spark.read.format("delta").load(f"{bronze_path}/market_risk")

    df = (
        df
        # Drop rows missing critical keys
        .filter(F.col("trade_id").isNotNull() & F.col("as_of_date").isNotNull())
        # Standardise currency codes
        .withColumn("currency", F.upper(F.trim(F.col("currency"))))
        # Derive PnL sign flag
        .withColumn("pnl_flag", F.when(F.col("market_value") >= 0, "GAIN").otherwise("LOSS"))
        # Add silver metadata
        .withColumn("_silver_at", F.current_timestamp())
        .withColumn("_layer", F.lit("silver"))
    )

    upsert_delta(
        spark, df,
        target_path=f"{silver_path}/market_risk",
        merge_keys=["trade_id", "as_of_date"],
        partition_cols=["as_of_date"],
    )

    count = df.count()
    log.info("Silver transform done", rows=count)
    return count
