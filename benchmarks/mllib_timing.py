#!/usr/bin/env python3
"""O5: MLlib training time per model, 3 runs each (same settings as B3).
Input : /meteo/clean/features/train (Parquet)
Output: mllib_times.csv (local). No model is saved.
Data is cached before timing, so only fit() is measured.
Usage : spark-submit --master local[2] --driver-memory 3g mllib_timing.py
"""
import time
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StandardScaler
from pyspark.ml.regression import LinearRegression, RandomForestRegressor, GBTRegressor

spark = (SparkSession.builder.appName("O5_mllib_timing")
         .config("spark.sql.shuffle.partitions", "36").getOrCreate())
train = spark.read.parquet("/meteo/clean/features/train")
small = train.sample(False, 0.1, seed=42)
scaler = StandardScaler(inputCol="features", outputCol="scaled", withMean=True, withStd=True)
# name, estimator, data, train fraction
models = [
    ("LinearRegression", Pipeline(stages=[scaler, LinearRegression(featuresCol="scaled")]), train, 1.0),
    ("RandomForest", RandomForestRegressor(numTrees=30, maxDepth=8, seed=42), small, 0.1),
    ("GBT", GBTRegressor(maxIter=30, maxDepth=5, seed=42), small, 0.1),
    ("RF_full", RandomForestRegressor(numTrees=20, maxDepth=8, seed=42), train, 1.0),
    ("GBT_full", GBTRegressor(maxIter=20, maxDepth=5, seed=42), train, 1.0),
]
with open("mllib_times.csv", "w") as out:
    out.write("model,train_fraction,run,seconds,rows\n")
    for run in (1, 2, 3):
        for name, est, data, frac in models:
            data.cache()
            rows = data.count()
            t0 = time.time()
            est.fit(data)
            line = f"{name},{frac},{run},{time.time() - t0:.1f},{rows}"
            out.write(line + "\n")
            out.flush()
            print("RESULT", line, flush=True)
            data.unpersist(blocking=True)
spark.stop()
