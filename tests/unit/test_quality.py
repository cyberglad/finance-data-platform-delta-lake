"""Unit tests for quality checks."""
import pytest
from unittest.mock import MagicMock, patch
from pyspark.sql import SparkSession
import pyspark.sql.types as T
from src.quality.expectations import check_not_null, check_no_duplicates


@pytest.fixture(scope="module")
def spark():
    return (
        SparkSession.builder
        .master("local[1]")
        .appName("test")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )


def test_check_not_null_pass(spark):
    df = spark.createDataFrame([("t1", "2024-01-01"), ("t2", "2024-01-01")],
                                ["trade_id", "as_of_date"])
    result = check_not_null(df, ["trade_id", "as_of_date"], "test_table")
    assert result.passed


def test_check_not_null_fail(spark):
    df = spark.createDataFrame([(None, "2024-01-01"), ("t2", "2024-01-01")],
                                ["trade_id", "as_of_date"])
    result = check_not_null(df, ["trade_id"], "test_table")
    assert not result.passed
    assert "trade_id" in result.failures[0]


def test_check_no_duplicates_pass(spark):
    df = spark.createDataFrame([("t1", "2024-01-01"), ("t2", "2024-01-01")],
                                ["trade_id", "as_of_date"])
    result = check_no_duplicates(df, ["trade_id", "as_of_date"], "test")
    assert result.passed


def test_check_no_duplicates_fail(spark):
    df = spark.createDataFrame([("t1", "2024-01-01"), ("t1", "2024-01-01")],
                                ["trade_id", "as_of_date"])
    result = check_no_duplicates(df, ["trade_id", "as_of_date"], "test")
    assert not result.passed
