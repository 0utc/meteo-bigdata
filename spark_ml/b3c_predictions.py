"""B3c: predictions of all saved models, for the dashboard.
Input : /meteo/clean/features/test (Parquet), models in /meteo/models/
Output: /meteo/output/ml/predictions_all (last 14 days of the test set, from 2025-12-18)
        /meteo/output/ml/by_city_all (RMSE and MAE per city, per model, with persistence)
Usage : spark-submit --master "local[2]" --driver-memory 3g spark_ml/b3c_predictions.py
"""
from pyspark.sql import SparkSession, functions as F
from pyspark.ml import PipelineModel
from pyspark.ml.regression import RandomForestRegressionModel, GBTRegressionModel

spark = SparkSession.builder.appName("B3c").config("spark.sql.shuffle.partitions", "36").getOrCreate()
test = spark.read.parquet("/meteo/clean/features/test")
recent = test.filter(F.col("time") >= F.to_timestamp(F.lit("2025-12-18")))

KIND = {"LinearRegression": PipelineModel, "RandomForest": RandomForestRegressionModel,
        "GBT": GBTRegressionModel, "RF_full": RandomForestRegressionModel, "GBT_full": GBTRegressionModel}
models = {n: k.load(f"/meteo/models/{n}") for n, k in KIND.items()}


out = recent.select("city", "time", F.col("label").alias("actual"), F.col("temperature_2m").alias("Persistence"))
for n, m in models.items():
    out = out.join(m.transform(recent).select("city", "time", F.col(
        "prediction").alias(n)), ["city", "time"])
out.coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/predictions_all", header=True)


res = None
for n in ["Persistence"] + list(models):
    p = test.withColumn("prediction", F.col("temperature_2m")) if n == "Persistence" else models[n].transform(test)
    e = F.col("label") - F.col("prediction")
    r = p.groupBy("city").agg(F.sqrt(F.avg(e * e)).alias("rmse"), F.avg(F.abs(e)).alias("mae")) \
         .withColumn("model", F.lit(n))
    res = r if res is None else res.union(r)
res.coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/by_city_all", header=True)
spark.stop()