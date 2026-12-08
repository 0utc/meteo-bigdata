# MapReduce aggregations (O3)

Hadoop Streaming (Python): daily, monthly and yearly aggregates per city.

Run: `bash run_mr.sh` (or `bash run_mr.sh month`).
Input: `/meteo/clean/weather`. Output: `/meteo/output/mr/{day,month,year}`.

Output columns (tab-separated, no header, `\N` = missing):
city, period, hours, temp_avg, temp_min, temp_max, hum_avg, hum_min,
hum_max, precip_total, precip_max_hourly

Check against pandas: copy the input and outputs to `/tmp/o3/`, then `python3 verify.py`.
