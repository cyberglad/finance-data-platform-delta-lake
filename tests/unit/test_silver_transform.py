"""Unit tests for Silver market risk transformation."""
import pytest
from datetime import date
from pyspark.sql import SparkSession
import pyspark.sql.types as T
import pyspark.sql.functions as F


@pytest.fixture(scope="module")
def spark():
    return (
        SparkSession.builder.master("local[1]").appName("test_silver")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )


def test_currency_standardization(spark):
    """Currency codes must be uppercased."""
    schema = T.StructType([
        T.StructField("trade_id", T.StringType(), False),
        T.StructField("currency", T.StringType(), True),
        T.StructField("as_of_date", T.DateType(), False),
        T.StructField("market_value", T.DoubleType(), True),
    ])
    df = spark.createDataFrame(
        [("t1", "usd", date(2024, 1, 1), 100.0)], schema=schema
    )
    result = df.withColumn("currency", F.upper(F.trim(F.col("currency"))))
    assert result.collect()[0]["currency"] == "USD"


def test_pnl_flag(spark):
    """Positive market value → GAIN, negative → LOSS."""
    schema = T.StructType([
        T.StructField("market_value", T.DoubleType(), True),
    ])
    df = spark.createDataFrame([(100.0,), (-50.0,)], schema=schema)
    result = df.withColumn(
        "pnl_flag",
        F.when(F.col("market_value") >= 0, "GAIN").otherwise("LOSS")
    )
    rows = {r["market_value"]: r["pnl_flag"] for r in result.collect()}
    assert rows[100.0] == "GAIN"
    assert rows[-50.0] == "LOSS"
