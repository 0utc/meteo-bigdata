-- O4: external table and view on the clean weather data.
-- Input : /meteo/clean/weather/*.csv (header line, same column order in all files)
-- Output: meteo.weather_hourly (external), meteo.weather (view)
-- Run   : hive -f 01_create_tables.hql
CREATE DATABASE IF NOT EXISTS meteo;

CREATE EXTERNAL TABLE IF NOT EXISTS meteo.weather_hourly (
  city STRING, obs_time STRING,
  temperature DOUBLE, humidity DOUBLE, surface_pressure DOUBLE,
  wind_speed DOUBLE, precipitation DOUBLE, cloud_cover DOUBLE,
  wind_direction DOUBLE, shortwave_radiation DOUBLE,
  dew_point DOUBLE, wind_gusts DOUBLE
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/meteo/clean/weather'
TBLPROPERTIES ('skip.header.line.count'='1');

CREATE VIEW IF NOT EXISTS meteo.weather AS
SELECT city,
       substr(obs_time, 1, 10) AS dt,
       substr(obs_time, 1, 7)  AS ym,
       substr(obs_time, 1, 4)  AS yr,
       CAST(substr(obs_time, 6, 2) AS INT) AS mon,
       temperature, humidity, precipitation
FROM meteo.weather_hourly;
