"""Bronze ingestion: Market Risk positions from CSV/API."""
from __future__ import annotations
from pyspark.sql import DataFrame
import pyspark.sql.functions as F
import pyspark.sql.types as T
from src.ingestion.base_ingestor import BaseIngestor
from src.utils.delta_utils import upsert_delta


SCHEMA = T.StructType([
    T.StructField("trade_id",       T.StringType(),     False),
    T.StructField("desk",           T.StringType(),     True),
    T.StructField("instrument",     T.StringType(),     True),
    T.StructField("currency",       T.StringType(),     True),
    T.StructField("notional",       T.DoubleType(),     True),
    T.StructField("market_value",   T.DoubleType(),     True),
    T.StructField("delta",          T.DoubleType(),     True),
    T.StructField("gamma",          T.DoubleType(),     True),
    T.StructField("vega",           T.DoubleType(),     True),
    T.StructField("as_of_date",     T.DateType(),       False),
])


class MarketRiskIngestor(BaseIngestor):
    def __init__(self, spark, bronze_path: str, source_path: str):
        super().__init__(spark, "market_risk")
        self.bronze_path = bronze_path
        self.source_path = source_path

    def extract(self, **kwargs) -> DataFrame:
        return (
            self.spark.read
            .option("header", "true")
            .option("inferSchema", "false")
            .schema(SCHEMA)
            .csv(self.source_path)
        )

    def load(self, df: DataFrame, **kwargs) -> None:
        upsert_delta(
            self.spark, df,
            target_path=f"{self.bronze_path}/market_risk",
            merge_keys=["trade_id", "as_of_date"],
            partition_cols=["as_of_date"],
        )
