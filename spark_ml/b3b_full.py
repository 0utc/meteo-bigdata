import time
from pyspark.sql import SparkSession
from pyspark.ml.regression import RandomForestRegressor, GBTRegressor
from pyspark.ml.evaluation import RegressionEvaluator

spark = SparkSession.builder.appName("B3b_full").config("spark.sql.shuffle.partitions", "36").getOrCreate()
train = spark.read.parquet("/meteo/clean/features/train").cache()
test = spark.read.parquet("/meteo/clean/features/test")

models = {"RF_full": RandomForestRegressor(numTrees=20, maxDepth=8, seed=42),
          "GBT_full": GBTRegressor(maxIter=20, maxDepth=5, seed=42)}
rows = []
for name, est in models.items():
    t0 = time.time()
    m = est.fit(train)
    secs = time.time() - t0
    pred = m.transform(test)
    r = [float(RegressionEvaluator(labelCol="label", metricName=k).evaluate(pred)) for k in ["r2", "mae", "rmse"]]
    rows.append((name, 1.0, secs, *r))
    print("RESULT", rows[-1], flush=True)
    m.write().overwrite().save(f"/meteo/models/{name}")

spark.createDataFrame(rows, ["model", "train_fraction", "train_seconds", "r2", "mae", "rmse"]) \
     .coalesce(1).write.mode("overwrite").csv("/meteo/output/ml/metrics_full", header=True)
spark.stop()