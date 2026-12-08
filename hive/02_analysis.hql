-- O4: climate analysis queries.
-- Input : meteo.weather (view)
-- Output: tab-separated results in /meteo/output/hive/<name> (overwritten)
-- Rainy day = daily precipitation total >= 1 mm.
-- Seasons = DJF, MAM, JJA, SON (December counted in its calendar year).

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/temp_yearly'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, yr, COUNT(*), ROUND(AVG(temperature),4), MIN(temperature), MAX(temperature)
FROM meteo.weather GROUP BY city, yr ORDER BY city, yr;

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/temp_monthly'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, ym, ROUND(AVG(temperature),4), MIN(temperature), MAX(temperature)
FROM meteo.weather GROUP BY city, ym ORDER BY city, ym;

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/humidity_yearly'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, yr, ROUND(AVG(humidity),4), MIN(humidity), MAX(humidity)
FROM meteo.weather GROUP BY city, yr ORDER BY city, yr;

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/rain_yearly'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, yr, ROUND(SUM(day_rain),1),
       SUM(CASE WHEN ROUND(day_rain,1) >= 1.0 THEN 1 ELSE 0 END),
       ROUND(MAX(day_rain),1), MAX(max_hour)
FROM (SELECT city, yr, dt, SUM(precipitation) AS day_rain,
             MAX(precipitation) AS max_hour
      FROM meteo.weather GROUP BY city, yr, dt) d
GROUP BY city, yr ORDER BY city, yr;

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/seasonal'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, season, ROUND(AVG(temperature),4), ROUND(AVG(humidity),4),
       ROUND(SUM(precipitation) / COUNT(DISTINCT yr), 1)
FROM (SELECT city, yr, temperature, humidity, precipitation,
             CASE WHEN mon IN (12,1,2) THEN 'DJF'
                  WHEN mon IN (3,4,5)  THEN 'MAM'
                  WHEN mon IN (6,7,8)  THEN 'JJA'
                  ELSE 'SON' END AS season
      FROM meteo.weather) s
GROUP BY city, season ORDER BY city, season;

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/extremes'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, kind, rk, dt, val
FROM (
  SELECT city, kind, dt, val,
         ROW_NUMBER() OVER (PARTITION BY city, kind ORDER BY val DESC, dt) AS rk
  FROM (
    SELECT city, 'hottest_day_tmax' AS kind, dt, MAX(temperature) AS val
    FROM meteo.weather GROUP BY city, dt
    UNION ALL
    SELECT city, 'wettest_day_mm' AS kind, dt, ROUND(SUM(precipitation),1) AS val
    FROM meteo.weather GROUP BY city, dt
  ) u
) r
WHERE rk <= 10 ORDER BY city, kind, rk;

INSERT OVERWRITE DIRECTORY '/meteo/output/hive/city_comparison'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT city, ROUND(AVG(temperature),4), ROUND(AVG(humidity),4),
       ROUND(SUM(precipitation) / COUNT(DISTINCT yr), 1)
FROM meteo.weather GROUP BY city ORDER BY city;
