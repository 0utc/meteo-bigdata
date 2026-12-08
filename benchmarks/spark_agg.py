#!/usr/bin/env python3
"""O5: daily aggregation per city with the PySpark DataFrame API.
Input : CSV with header (HDFS path)      Output: tab-separated files (HDFS path)
Usage : spark-submit [--master ...] spark_agg.py INPUT OUTPUT
"""
import sys
from pyspark.sql import SparkSession, functions as F

spark = (SparkSession.builder.appName("O5_spark_daily")
         .config("spark.sql.shuffle.partitions", "2").getOrCreate())
df = spark.read.csv(sys.argv[1], header=True)
t = F.col("temperature_2m").cast("double")
h = F.col("relative_humidity_2m").cast("double")
p = F.col("precipitation").cast("double")
(df.groupBy("city", F.substring("time", 1, 10).alias("day"))
   .agg(F.count(t), F.avg(t), F.min(t), F.max(t),
        F.avg(h), F.min(h), F.max(h), F.sum(p), F.max(p))
   .write.mode("overwrite").csv(sys.argv[2], sep="\t"))
spark.stop()
