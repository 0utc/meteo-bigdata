import math
from pyspark.sql import SparkSession, Window, functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType
from pyspark.ml.feature import VectorAssembler

spark = (SparkSession.builder.appName("B2_features")
         .config("spark.sql.shuffle.partitions", "36")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())


WEATHER = ["temperature_2m", "relative_humidity_2m", "surface_pressure", "wind_speed_10m",
           "precipitation", "cloud_cover", "wind_direction_10m", "shortwave_radiation"]
schema = StructType([StructField("time", StringType())]
                    + [StructField(c, DoubleType()) for c in WEATHER + ["dew_point_2m"]]
                    + [StructField("city", StringType())])
df = spark.read.csv("/meteo/clean/weather", header=True, schema=schema)
df = df.drop("dew_point_2m").withColumn("time", F.to_timestamp("time", "yyyy-MM-dd'T'HH:mm"))


w = Window.partitionBy("city").orderBy("time")
for c in WEATHER:
    df = df.withColumn(c, F.last(c, ignorenulls=True).over(w.rowsBetween(Window.unboundedPreceding, 0)))


LAGS = [1, 2, 3, 6, 12, 24, 48, 168]
for k in LAGS:
    df = df.withColumn(f"temp_lag_{k}", F.lag("temperature_2m", k).over(w))
df = (df.withColumn("temp_mean_24h", F.avg("temperature_2m").over(w.rowsBetween(-23, 0)))
        .withColumn("temp_mean_168h", F.avg("temperature_2m").over(w.rowsBetween(-167, 0)))
        .withColumn("temp_std_24h", F.stddev("temperature_2m").over(w.rowsBetween(-23, 0)))
        .withColumn("pressure_change_3h", F.col("surface_pressure") - F.lag("surface_pressure", 3).over(w))
        .withColumn("humidity_change_3h", F.col("relative_humidity_2m") - F.lag("relative_humidity_2m", 3).over(w)))


rad = lambda col, period: 2 * math.pi * col / period
df = (df.withColumn("hour_sin", F.sin(rad(F.hour("time"), 24)))
        .withColumn("hour_cos", F.cos(rad(F.hour("time"), 24)))
        .withColumn("doy_sin", F.sin(rad(F.dayofyear("time"), 366)))
        .withColumn("doy_cos", F.cos(rad(F.dayofyear("time"), 366)))
        .withColumn("wind_dir_sin", F.sin(F.radians("wind_direction_10m")))
        .withColumn("wind_dir_cos", F.cos(F.radians("wind_direction_10m"))))


df = df.withColumn("label", F.lead("temperature_2m", 1).over(w))

FEATURES = (["temperature_2m", "relative_humidity_2m", "surface_pressure", "wind_speed_10m",
             "precipitation", "cloud_cover", "shortwave_radiation", "wind_dir_sin", "wind_dir_cos"]
            + [f"temp_lag_{k}" for k in LAGS]
            + ["temp_mean_24h", "temp_mean_168h", "temp_std_24h", "pressure_change_3h",
               "humidity_change_3h", "hour_sin", "hour_cos", "doy_sin", "doy_cos"])
df = df.dropna(subset=FEATURES + ["label"])
df = VectorAssembler(inputCols=FEATURES, outputCol="features").transform(df)
df = df.select("city", "time", "temperature_2m", "label", "features")


cut = F.to_timestamp(F.lit("2021-01-01"))
df.filter(F.col("time") < cut).write.mode("overwrite").parquet("/meteo/clean/features/train")
df.filter(F.col("time") >= cut).write.mode("overwrite").parquet("/meteo/clean/features/test")


spark.createDataFrame(list(enumerate(FEATURES)), ["idx", "name"]) \
     .coalesce(1).write.mode("overwrite").csv("/meteo/clean/features/names", header=True)

print("NUMBER OF FEATURES:", len(FEATURES))
for n in ["train", "test"]:
    print(n, "rows:", spark.read.parquet(f"/meteo/clean/features/{n}").count())
spark.stop()