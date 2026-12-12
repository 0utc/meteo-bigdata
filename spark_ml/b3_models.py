import time
from pyspark.sql import SparkSession, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StandardScaler
from pyspark.ml.regression import LinearRegression, RandomForestRegressor, GBTRegressor
from pyspark.ml.evaluation import RegressionEvaluator

SAMPLE = 0.1
spark = (SparkSession.builder.appName("B3_models")
         .config("spark.sql.shuffle.partitions", "36")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())

train = spark.read.parquet("/meteo/clean/features/train")
test = spark.read.parquet("/meteo/clean/features/test").cache()
small = train.sample(False, SAMPLE, seed=42).cache()
names = [r["name"] for r in spark.read.csv("/meteo/clean/features/names", header=True)
         .orderBy(F.col("idx").cast("int")).collect()]


scaler = StandardScaler(inputCol="features", outputCol="scaled", withMean=True, withStd=True)
models = {
    "LinearRegression": (Pipeline(stages=[scaler, LinearRegression(featuresCol="scaled")]), train, 1.0),
    "RandomForest": (RandomForestRegressor(numTrees=30, maxDepth=8, seed=42), small, SAMPLE),
    "GBT": (GBTRegressor(maxIter=30, maxDepth=5, seed=42), small, SAMPLE),
}

def score(pred):
    return [float(RegressionEvaluator(labelCol="label", metricName=m).evaluate(pred))
            for m in ["r2", "mae", "rmse"]]


rows = [("Persistence", 0.0, 0.0, *score(test.withColumn("prediction", F.col("temperature_2m"))))]
fitted = {}
for name, (est, data, frac) in models.items():
    t0 = time.time()
    fitted[name] = est.fit(data)
    secs = time.time() - t0
    rows.append((name, frac, secs, *score(fitted[name].transform(test))))
    print(rows[-1])
    fitted[name].write().overwrite().save(f"/meteo/models/{name}")

spark.createDataFrame(rows, ["model", "train_fraction", "train_seconds", "r2", "mae", "rmse"]) \
     .coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/metrics", header=True)


recent = test.filter(F.col("time") >= F.to_timestamp(F.lit("2025-12-18")))
out = recent.select("city", "time", F.col("label").alias("actual"),
                    F.col("temperature_2m").alias("Persistence"))
for name, m in fitted.items():
    out = out.join(m.transform(recent).select("city", "time", F.col("prediction").alias(name)),
                   ["city", "time"])
out.coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/predictions", header=True)


best = min((r for r in rows if r[0] in fitted), key=lambda r: r[5])[0]
err = F.col("label") - F.col("prediction")
fitted[best].transform(test).groupBy("city").agg(
    F.sqrt(F.avg(err * err)).alias("rmse"), F.avg(F.abs(err)).alias("mae")
).coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/by_city", header=True)


imp = [(n, f, float(v)) for n in ["RandomForest", "GBT"]
       for f, v in zip(names, fitted[n].featureImportances.toArray())]
spark.createDataFrame(imp, ["model", "feature", "importance"]) \
     .coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/importances", header=True)

print("BEST MODEL:", best)
spark.stop()