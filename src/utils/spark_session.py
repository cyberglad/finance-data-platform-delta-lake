"""Spark session factory — local Docker or Databricks."""
from __future__ import annotations
import os
from pyspark.sql import SparkSession


def get_spark(app_name: str = "FinancePlatform", local_mode: bool = True) -> SparkSession:
    if _is_databricks():
        return SparkSession.getActiveSession()
    builder = (
        SparkSession.builder.appName(app_name)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
    )
    if local_mode:
        builder = (
            builder.master("local[*]")
            .config("spark.hadoop.fs.s3a.endpoint", "http://localhost:9000")
            .config("spark.hadoop.fs.s3a.access.key", "minioadmin")
            .config("spark.hadoop.fs.s3a.secret.key", "minioadmin")
            .config("spark.hadoop.fs.s3a.path.style.access", "true")
            .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        )
    return builder.getOrCreate()


def _is_databricks() -> bool:
    return "DATABRICKS_RUNTIME_VERSION" in os.environ
