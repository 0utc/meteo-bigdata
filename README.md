# MeteoBigData (Project 8)

Analysis and next-hour temperature forecasting on historical weather data of Moroccan cities with HDFS, MapReduce, Hive and Spark MLlib.

Master SID, Université Abdelmalek Essaâdi. Authors: Oussama Aissati, Bilal Afallah.

## Data

NASA POWER hourly data, 2001-2025, 37 cities, 8,108,328 rows (about 574 MB), timestamps in Local Solar Time. It is a gridded product, not station data. Azrou/Ifrane and Berrechid/Casablanca/Mohammedia have identical values, so there are 34 distinct series. Data files are not stored in Git.

## Environment

Tested on one Ubuntu 24.04 aarch64 server (2 OCPU, 12 GB RAM) with Java 8, Hadoop 3.3.6 (pseudo-distributed, replication 1), Hive 3.1.3, Spark 3.5.10 and Python 3.12.3. Hadoop is in `/opt/hadoop`.

Python packages: `requests`, `pandas`, `numpy`, `matplotlib`; dashboard only: `streamlit`, `plotly` (see `dashboard/requirements.txt`).

## Layout

| Folder | Content |
|---|---|
| `ingestion/` | NASA POWER download and cleaning |
| `mapreduce/` | Hadoop Streaming aggregations |
| `hive/` | Tables, queries, exported results |
| `spark_ml/` | Feature engineering and models |
| `benchmarks/` | Timing scripts, results, figures |
| `article/` | IEEE article (LaTeX) |
| `docs/` | Project notes, tasks, progress log |

## Run

Run the steps in order, starting from the repository root. Steps 3 to 6 load all cores: use `tmux` and make sure nobody else needs the server.

### 0. Start Hadoop
```bash
start-dfs.sh && start-yarn.sh
jps
```
Never reformat the NameNode on an existing installation.

### 1. Download and clean
```bash
python3 ingestion/collect_nasa_hourly.py   # resumes where it stopped
python3 ingestion/clean_nasa.py            # writes data/clean/<city>.csv
```

### 2. Load into HDFS
```bash
hdfs dfs -mkdir -p /meteo/clean/weather /meteo/output /meteo/models
hdfs dfs -put data/clean/*.csv /meteo/clean/weather/
hdfs fsck /meteo/clean/weather
```

### 3. MapReduce: daily, monthly, yearly
```bash
cd mapreduce && bash run_mr.sh && cd ..
```
Output: `/meteo/output/mr/{day,month,year}`. To check against pandas:
```bash
mkdir -p /tmp/o3
hdfs dfs -cat '/meteo/clean/weather/*.csv' > /tmp/o3/input.csv
for p in day month year; do hdfs dfs -cat "/meteo/output/mr/$p/part-*" > /tmp/o3/$p.tsv; done
python3 mapreduce/verify.py
```

### 4. Hive analysis
```bash
cd hive && bash run_hive.sh && cd ..
```
Results are written to `hive/results/*.tsv`. The metastore is embedded Derby: one Hive session at a time.

### 5. Features and models
```bash
spark-submit --master "local[2]" --driver-memory 3g spark_ml/b2_features.py
spark-submit --master "local[2]" --driver-memory 3g spark_ml/b3_models.py
spark-submit --master "local[2]" --driver-memory 3g spark_ml/b3b_full.py
spark-submit --master "local[2]" --driver-memory 3g spark_ml/b3c_predictions.py   # predictions of all 5 models
```
Train: 2001-2020. Test: 2021-2025 (chronological, not shuffled). Models are saved in `/meteo/models`, metrics in `/meteo/output/ml`. These scripts overwrite previous outputs.

### 6. Benchmarks

**Real data** (3 runs per engine, needs steps 2 and 4):
```bash
cd benchmarks
bash run_real.sh
bash run_combine.sh       # MapReduce with small files combined
spark-submit --master "local[2]" --driver-memory 3g mllib_timing.py
```

**Scaling on replicated data.** These runs use copies of an earlier single-city dataset (Al Hoceima, Open-Meteo, 2015-2025, 96,432 rows, `city` as first column), which is not produced by the steps above. Replicated data is for scalability tests only and is not real additional data.
```bash
cd benchmarks
for s in 100 500 1024; do
  hdfs dfs -mkdir -p /meteo/bench/replicated_${s}mb
  python3 generate_replicated.py /srv/meteo-data/clean/alhoceima.csv $s \
    | hdfs dfs -put - /meteo/bench/replicated_${s}mb/data.csv
done
bash run_bench.sh "100 500 1024" 3
python3 summarize.py
```

## Web interfaces

Only SSH is open on the server. From your PC:
```bash
ssh -L 9870:localhost:9870 -L 8088:localhost:8088 -L 8501:localhost:8501 <user>@<server>
```
NameNode: http://localhost:9870, YARN: http://localhost:8088.

## Dashboard

The app reads small files from `~/dashboard_data/`. Export them from HDFS, then start it:
```bash
mkdir -p ~/dashboard_data
for n in metrics metrics_full predictions_all by_city_all importances; do
  hdfs dfs -getmerge /meteo/output/ml/$n ~/dashboard_data/$n.csv
done
hdfs dfs -getmerge /meteo/output/mr/year ~/dashboard_data/year.tsv
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py --server.port 8501
```
Open http://localhost:8501 through the SSH tunnel above. Files are reloaded when they change.
