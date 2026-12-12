#!/usr/bin/env bash
# O5: daily aggregation on the REAL 37-city dataset (not replicated).
# Input : /meteo/clean/weather, Hive table meteo.weather_hourly
# Output: benchmarks/real_<date>.csv ; job logs in logs/
# Usage : bash run_real.sh     (3 runs per engine, server must be idle)
set -uo pipefail
cd "$(dirname "$0")"
IN=/meteo/clean/weather
OUT=/meteo/output/bench
JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar)
CSV=real_$(date +%Y%m%d_%H%M).csv
mkdir -p logs
FIRST=$(hdfs dfs -ls -C $IN | sed -n 1p)
hdfs dfs -cat "$FIRST" | sed -n 1p > header.csv

job() {
  case $1 in
    mr) hadoop jar "$JAR" -D mapreduce.job.name=O5_mr_real -D mapreduce.job.reduces=2 \
          -files ../mapreduce/mapper.py,../mapreduce/reducer.py,header.csv \
          -cmdenv PERIOD=day -mapper "python3 mapper.py" \
          -combiner "python3 reducer.py combine" -reducer "python3 reducer.py final" \
          -input $IN -output $OUT ;;
    hive) hive --hiveconf mapreduce.job.reduces=2 -e "
          INSERT OVERWRITE DIRECTORY '$OUT'
          ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
          SELECT city, substr(obs_time,1,10), COUNT(temperature), AVG(temperature),
                 MIN(temperature), MAX(temperature), AVG(humidity), MIN(humidity),
                 MAX(humidity), SUM(precipitation), MAX(precipitation)
          FROM meteo.weather_hourly GROUP BY city, substr(obs_time,1,10);" ;;
    spark_yarn) spark-submit --master yarn --driver-memory 2g --num-executors 2 \
          --executor-cores 1 --executor-memory 1g spark_agg.py $IN $OUT ;;
    spark_local1) spark-submit --master "local[1]" --driver-memory 3g spark_agg.py $IN $OUT ;;
    spark_local2) spark-submit --master "local[2]" --driver-memory 3g spark_agg.py $IN $OUT ;;
  esac
}

echo "size_mb,engine,run,seconds,output_rows,status,data" > "$CSV"
for r in 1 2 3; do
  for e in mr hive spark_yarn spark_local1 spark_local2; do
    hdfs dfs -rm -r -f -skipTrash $OUT > /dev/null
    start=$(date +%s.%N)
    if job $e > logs/real_${e}_run${r}.log 2>&1; then st=ok; else st=FAIL; fi
    end=$(date +%s.%N)
    sec=$(awk -v a="$start" -v b="$end" 'BEGIN{printf "%.1f", b-a}')
    rows=$(hdfs dfs -cat "$OUT/*" 2>/dev/null | wc -l)
    echo "574,$e,$r,$sec,$rows,$st,real" | tee -a "$CSV"
  done
done
hdfs dfs -rm -r -f -skipTrash $OUT > /dev/null
echo "Saved $CSV"
