"""Base class for all Bronze ingestion jobs."""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pyspark.sql import SparkSession, DataFrame
import pyspark.sql.functions as F
from src.utils.logger import get_logger


@dataclass
class IngestionResult:
    source: str
    rows_read: int
    rows_written: int
    errors: list[str] = field(default_factory=list)
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    finished_at: datetime | None = None


class BaseIngestor(ABC):
    def __init__(self, spark: SparkSession, source_name: str):
        self.spark = spark
        self.source_name = source_name
        self.log = get_logger(f"ingestor.{source_name}")

    def run(self, **kwargs) -> IngestionResult:
        self.log.info("Starting ingestion", source=self.source_name)
        result = IngestionResult(source=self.source_name, rows_read=0, rows_written=0)
        try:
            df = self.extract(**kwargs)
            result.rows_read = df.count()
            df = self._add_metadata(df)
            self.load(df, **kwargs)
            result.rows_written = result.rows_read
        except Exception as e:
            result.errors.append(str(e))
            self.log.error("Ingestion failed", error=str(e))
            raise
        finally:
            result.finished_at = datetime.now(timezone.utc)
        self.log.info("Ingestion complete", rows=result.rows_written)
        return result

    @abstractmethod
    def extract(self, **kwargs) -> DataFrame:
        ...

    @abstractmethod
    def load(self, df: DataFrame, **kwargs) -> None:
        ...

    def _add_metadata(self, df: DataFrame) -> DataFrame:
        return df.withColumn("_ingested_at", F.current_timestamp()) \
                 .withColumn("_source", F.lit(self.source_name))
