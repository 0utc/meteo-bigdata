#!/usr/bin/env bash
# O5: MapReduce daily aggregation on REAL data with small files combined (3 runs).
# Input : /meteo/clean/weather    Output: benchmarks/combine_<date>.csv
# Usage : bash run_combine.sh     (server must be idle)
set -uo pipefail
cd "$(dirname "$0")"
OUT=/meteo/output/bench
JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar)
CSV=combine_$(date +%Y%m%d_%H%M).csv
mkdir -p logs
echo "size_mb,engine,run,seconds,output_rows,status,data" > "$CSV"
for r in 1 2 3; do
  hdfs dfs -rm -r -f -skipTrash $OUT > /dev/null
  start=$(date +%s.%N)
  if hadoop jar "$JAR" -D mapreduce.job.name=O5_mr_combine -D mapreduce.job.reduces=2 \
       -D mapreduce.input.fileinputformat.split.maxsize=134217728 \
       -D stream.map.input.ignoreKey=true \
       -files ../mapreduce/mapper.py,../mapreduce/reducer.py,header.csv \
       -cmdenv PERIOD=day -mapper "python3 mapper.py" \
       -combiner "python3 reducer.py combine" -reducer "python3 reducer.py final" \
       -inputformat org.apache.hadoop.mapred.lib.CombineTextInputFormat \
       -input /meteo/clean/weather -output $OUT > logs/combine_run${r}.log 2>&1
  then st=ok; else st=FAIL; fi
  end=$(date +%s.%N)
  sec=$(awk -v a="$start" -v b="$end" 'BEGIN{printf "%.1f", b-a}')
  rows=$(hdfs dfs -cat "$OUT/*" 2>/dev/null | wc -l)
  echo "574,mr_combine,$r,$sec,$rows,$st,real" | tee -a "$CSV"
  grep -m1 "number of splits" logs/combine_run${r}.log
done
hdfs dfs -rm -r -f -skipTrash $OUT > /dev/null
