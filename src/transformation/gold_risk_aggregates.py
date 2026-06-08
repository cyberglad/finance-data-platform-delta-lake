"""Gold aggregation: VaR and Greeks summary per desk/date."""
from __future__ import annotations
from pyspark.sql import SparkSession
import pyspark.sql.functions as F
from src.utils.delta_utils import upsert_delta
from src.utils.logger import get_logger

log = get_logger("transform.gold_risk")


def run(spark: SparkSession, silver_path: str, gold_path: str) -> int:
    df = spark.read.format("delta").load(f"{silver_path}/market_risk")

    # Desk-level daily aggregates (used by risk dashboard + Solvency II feed)
    gold = (
        df.groupBy("desk", "currency", "as_of_date")
        .agg(
            F.count("trade_id").alias("trade_count"),
            F.sum("notional").alias("total_notional"),
            F.sum("market_value").alias("total_market_value"),
            F.sum("delta").alias("total_delta"),
            F.sum("gamma").alias("total_gamma"),
            F.sum("vega").alias("total_vega"),
            F.sum(F.when(F.col("pnl_flag") == "GAIN", F.col("market_value")).otherwise(0)).alias("gross_gain"),
            F.sum(F.when(F.col("pnl_flag") == "LOSS", F.col("market_value")).otherwise(0)).alias("gross_loss"),
        )
        .withColumn("net_pnl", F.col("gross_gain") + F.col("gross_loss"))
        .withColumn("_gold_at", F.current_timestamp())
    )

    upsert_delta(
        spark, gold,
        target_path=f"{gold_path}/risk_aggregates",
        merge_keys=["desk", "currency", "as_of_date"],
        partition_cols=["as_of_date"],
    )
    count = gold.count()
    log.info("Gold aggregates done", rows=count)
    return count
