#!/usr/bin/env bash
# O3: daily, monthly and yearly aggregation with Hadoop Streaming.
# Input : /meteo/clean/weather (all files must share the same column order)
# Output: /meteo/output/mr/{day,month,year}   (overwritten on each run)
# Usage : bash run_mr.sh            (all three)   |   bash run_mr.sh month
set -euo pipefail
cd "$(dirname "$0")"

INPUT=/meteo/clean/weather
OUTPUT=/meteo/output/mr
JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar)

FIRST=$(hdfs dfs -ls -C "$INPUT" | sed -n 1p)
# sed reads the whole stream, so no broken pipe under pipefail
hdfs dfs -cat "$FIRST" | sed -n 1p > header.csv

PERIODS=("$@")
[ ${#PERIODS[@]} -eq 0 ] && PERIODS=(day month year)

for P in "${PERIODS[@]}"; do
  hdfs dfs -rm -r -f "$OUTPUT/$P"
  hadoop jar "$JAR" \
    -D mapreduce.job.name="O3_meteo_$P" \
    -D mapreduce.job.reduces=1 \
    -files mapper.py,reducer.py,header.csv \
    -cmdenv PERIOD="$P" \
    -mapper "python3 mapper.py" \
    -combiner "python3 reducer.py combine" \
    -reducer "python3 reducer.py final" \
    -input "$INPUT" \
    -output "$OUTPUT/$P"
done
