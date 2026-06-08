"""Delta Lake helpers: upsert, optimize, vacuum."""
from __future__ import annotations
from pyspark.sql import SparkSession, DataFrame


def upsert_delta(spark, source_df: DataFrame, target_path: str,
                 merge_keys: list, partition_cols: list | None = None) -> None:
    """MERGE source into Delta target. Creates table if missing."""
    from delta.tables import DeltaTable
    if DeltaTable.isDeltaTable(spark, target_path):
        dt = DeltaTable.forPath(spark, target_path)
        cond = " AND ".join(f"t.{k} = s.{k}" for k in merge_keys)
        (dt.alias("t").merge(source_df.alias("s"), cond)
           .whenMatchedUpdateAll().whenNotMatchedInsertAll().execute())
    else:
        w = source_df.write.format("delta").mode("overwrite")
        if partition_cols:
            w = w.partitionBy(*partition_cols)
        w.save(target_path)


def optimize_table(spark, path: str, zorder_cols: list | None = None) -> None:
    zorder = f" ZORDER BY ({', '.join(zorder_cols)})" if zorder_cols else ""
    spark.sql(f"OPTIMIZE delta.`{path}`{zorder}")


def vacuum_table(spark, path: str, retention_hours: int = 168) -> None:
    spark.sql(f"VACUUM delta.`{path}` RETAIN {retention_hours} HOURS")
