"""Data quality checks using Great Expectations (lightweight wrapper)."""
from __future__ import annotations
from dataclasses import dataclass
from pyspark.sql import DataFrame
import pyspark.sql.functions as F
from src.utils.logger import get_logger

log = get_logger("quality")


@dataclass
class QualityResult:
    table: str
    passed: bool
    failures: list[str]
    row_count: int


def check_not_null(df: DataFrame, columns: list[str], table: str) -> QualityResult:
    failures = []
    for col in columns:
        null_count = df.filter(F.col(col).isNull()).count()
        if null_count > 0:
            failures.append(f"{col}: {null_count} nulls found")
    result = QualityResult(table=table, passed=len(failures) == 0, failures=failures, row_count=df.count())
    if failures:
        log.warning("Quality check FAILED", table=table, failures=failures)
    else:
        log.info("Quality check passed", table=table, rows=result.row_count)
    return result


def check_no_duplicates(df: DataFrame, key_cols: list[str], table: str) -> QualityResult:
    total = df.count()
    distinct = df.dropDuplicates(key_cols).count()
    dups = total - distinct
    failures = [f"Duplicate keys: {dups} rows"] if dups > 0 else []
    return QualityResult(table=table, passed=dups == 0, failures=failures, row_count=total)


def check_value_range(df: DataFrame, col: str, min_val: float, max_val: float, table: str) -> QualityResult:
    out = df.filter((F.col(col) < min_val) | (F.col(col) > max_val)).count()
    failures = [f"{col}: {out} values outside [{min_val}, {max_val}]"] if out > 0 else []
    return QualityResult(table=table, passed=out == 0, failures=failures, row_count=df.count())
