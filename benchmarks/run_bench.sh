#!/usr/bin/env bash
# O5: time the same daily aggregation on REPLICATED data, 2 reducers/partitions.
# Engines: mr, hive (both on YARN), spark_yarn (2 executors x 1 core),
#          spark_local1, spark_local2
# Time = wall clock of the whole command, including startup.
# Output: results_<date>.csv in this folder; job logs in logs/
# Usage : bash run_bench.sh "100 500 1024" 3
#         ENGINES=hive bash run_bench.sh "100 500 1024" 3   (subset of engines)
set -uo pipefail
cd "$(dirname "$0")"
SIZES=${1:-"100 500 1024"}
RUNS=${2:-3}
CSV=results_$(date +%Y%m%d_%H%M).csv
OUT=/meteo/output/bench
JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar)
mkdir -p logs
hdfs dfs -cat /meteo/bench/replicated_${SIZES%% *}mb/* | sed -n 1p > header.csv

# external tables (not timed)
for s in $SIZES; do
  hive -e "CREATE EXTERNAL TABLE IF NOT EXISTS meteo.bench_${s}mb
           (city STRING, obs_time STRING, temperature DOUBLE, humidity DOUBLE, surface_pressure DOUBLE, wind_speed DOUBLE, precipitation DOUBLE, cloud_cover DOUBLE, wind_direction DOUBLE, shortwave_radiation DOUBLE, dew_point DOUBLE, wind_gusts DOUBLE) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' LOCATION '/meteo/bench/replicated_${s}mb';
           ALTER TABLE meteo.bench_${s}mb SET TBLPROPERTIES ('skip.header.line.count'='1');" \
    > logs/create_${s}.log 2>&1 || { echo "table creation failed"; exit 1; }
done

job() {  # $1 = engine, $2 = size
  local in=/meteo/bench/replicated_${2}mb
  case $1 in
    mr) hadoop jar "$JAR" -D mapreduce.job.name=O5_mr_$2 -D mapreduce.job.reduces=2 \
          -files ../mapreduce/mapper.py,../mapreduce/reducer.py,header.csv \
          -cmdenv PERIOD=day -mapper "python3 mapper.py" \
          -combiner "python3 reducer.py combine" -reducer "python3 reducer.py final" \
          -input $in -output $OUT ;;
    hive) hive --hiveconf mapreduce.job.reduces=2 -e "
          INSERT OVERWRITE DIRECTORY '$OUT'
          ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
          SELECT city, substr(obs_time,1,10), COUNT(temperature), AVG(temperature),
                 MIN(temperature), MAX(temperature), AVG(humidity), MIN(humidity),
                 MAX(humidity), SUM(precipitation), MAX(precipitation)
          FROM meteo.bench_${2}mb GROUP BY city, substr(obs_time,1,10);" ;;
    spark_yarn) spark-submit --master yarn --driver-memory 2g --num-executors 2 \
          --executor-cores 1 --executor-memory 1g spark_agg.py $in $OUT ;;
    spark_local1) spark-submit --master "local[1]" --driver-memory 3g spark_agg.py $in $OUT ;;
    spark_local2) spark-submit --master "local[2]" --driver-memory 3g spark_agg.py $in $OUT ;;
  esac
}

echo "size_mb,engine,run,seconds,output_rows,status,data" > "$CSV"
for r in $(seq 1 "$RUNS"); do
  for s in $SIZES; do
    for e in ${ENGINES:-mr hive spark_yarn spark_local1 spark_local2}; do
      hdfs dfs -rm -r -f -skipTrash $OUT > /dev/null
      start=$(date +%s.%N)
      if job $e $s > logs/${e}_${s}_run${r}.log 2>&1; then st=ok; else st=FAIL; fi
      end=$(date +%s.%N)
      sec=$(awk -v a="$start" -v b="$end" 'BEGIN{printf "%.1f", b-a}')
      rows=$(hdfs dfs -cat "$OUT/*" 2>/dev/null | wc -l)
      echo "$s,$e,$r,$sec,$rows,$st,replicated" | tee -a "$CSV"
    done
  done
done
hdfs dfs -rm -r -f -skipTrash $OUT > /dev/null
echo "Saved $CSV"
