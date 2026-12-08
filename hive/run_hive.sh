#!/usr/bin/env bash
# O4: create tables, run the analysis, export results to hive/results/*.tsv
# Usage: bash run_hive.sh   (close any other Hive session first: embedded Derby)
set -euo pipefail
cd "$(dirname "$0")"

hdfs dfs -mkdir -p /meteo/output/hive
hive -f 01_create_tables.hql
hive -f 02_analysis.hql

mkdir -p results
export_result() {  # $1 = name, $2 = comma-separated header
  { echo "$2" | tr ',' '\t'; hdfs dfs -cat "/meteo/output/hive/$1/*"; } > "results/$1.tsv"
}
export_result temp_yearly     city,year,hours,temp_avg,temp_min,temp_max
export_result temp_monthly    city,month,temp_avg,temp_min,temp_max
export_result humidity_yearly city,year,hum_avg,hum_min,hum_max
export_result rain_yearly     city,year,precip_total,rainy_days,max_daily,max_hourly
export_result seasonal        city,season,temp_avg,hum_avg,precip_per_year
export_result extremes        city,kind,rank,date,value
export_result city_comparison city,temp_avg,hum_avg,precip_per_year
wc -l results/*.tsv
