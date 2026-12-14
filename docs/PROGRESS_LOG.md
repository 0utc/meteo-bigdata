# PROGRESS_LOG.md: Shared project memory

> **Purpose:** this file is the single memory of the project. Anyone (Oussama, Bilal, or any Claude chat) who reads it must know exactly what has been done, what was found, and what state the server is in.
> **Rule:** if it is not written here, it did not happen. Do not assume anything about the server that this file does not state.

## How to use

1. **Before working:** `git pull`, then read "Current state snapshot" and the last entries.
2. **After each work session:** update the snapshot if something changed and **append** a new entry at the bottom of "Log" (never rewrite old entries).
3. **Push right after editing** this file to avoid merge conflicts: `git add docs/PROGRESS_LOG.md && git commit -m "log: <short note>" && git push`.
4. If you worked with a Claude chat, ask it: *"Write my PROGRESS_LOG entry for this session"* and paste the result here.

### Entry template (copy it)

```
### YYYY-MM-DD | <Oussama or Bilal> | <task IDs, e.g. O1, B2>
**Done:**
- ...
**Found / decisions:**
- ...
**Commands / paths / versions worth remembering:**
- ...
**Problems and fixes:**
- ...
**Next / handoff:**
- ...
```

---

## Current state snapshot (keep up to date)

### Server
| Item | Value |
|---|---|
| Provider / OS | Oracle Cloud, Ubuntu 24.04.5 LTS, aarch64 (ARM) |
| Resources | 2 OCPU, 12 GB RAM, 4 GB swap, 45 GB disk |
| Server IP | *(do not write it here if the repo becomes public; ask Oussama)* |
| Oussama's Linux user | `ubuntu` (admin) |
| Bilal's Linux user | `bilal` (created, no sudo, login verified) |
| Shared data folder | `/srv/meteo-data/` (group `meteo`) |
| Project folder (git clone) | `~/meteo-bigdata/` in each user's home |
| Firewall | Only TCP 22 open to the internet (plus ICMP) |

### Installed software
| Software | Version | Install path | Status |
|---|---|---|---|
| Java | OpenJDK 1.8.0_514 | /usr/lib/jvm/java-8-openjdk-arm64 | installed |
| Hadoop | 3.3.6 | /opt/hadoop | installed, HDFS + YARN running |
| Hive | 3.1.3 | /opt/hive (metastore: /opt/hive-metastore) | installed, tested |
| Spark | 3.5.10 | /opt/spark | installed, tested (local and YARN) |
| Python | 3.12.3 (system) | - | OK |

### Data
| Item | Value |
|---|---|
| Real dataset (multi-city) | NASA POWER hourly, 37 Moroccan cities, 2001-2025, 8,108,328 rows (see log 2026-12-12) |
| PFE dataset | Al Hoceima, 2015-01-01 to 2025-12-31, 96,432 hourly rows |
| Location on disk | /srv/meteo-data/alhoceima_pfe.csv, /srv/meteo-data/clean/alhoceima.csv |
| Location in HDFS | /meteo/clean/weather (37 city files, NASA POWER); /meteo/raw/alhoceima_pfe.csv kept |
| Replicated datasets (100 MB / 500 MB / 1 GB) | generated: /meteo/bench/replicated_{100,500,1024}mb (HDFS), labelled replicated |
| MapReduce outputs (37 cities) | /meteo/output/mr/{day,month,year} (HDFS) |
| Hive results (37 cities) | /meteo/output/hive/ (HDFS), hive/results/*.tsv (repo) |

### Services running / ports (SSH tunnel only)
| Service | Port | Status |
|---|---|---|
| NameNode UI | 9870 | running |
| YARN ResourceManager UI | 8088 | running |
| Streamlit dashboard | 8501 | running (tmux session dash, user bilal) |
### Task status summary
See `TASKS.md`. O1-O6, B1-B4, B6 and S1-S4 done. S5 (demo backup, slides) and S6 (submission package) todo. B5 dropped (future work).

### Open issues / blockers
- Hadoop services must be started by hand after a reboot.

---

## Decisions already made

| Date | Decision | Why |
|---|---|---|
| 2026-12-08 | Project 8 (weather analysis and forecasting) chosen by Oussama Aissati and Bilal Afallah | Bilal already did a similar PFE |
| 2026-12-08 | Oracle cloud server is the single main environment for both; Bilal's Hortonworks HDP (Hadoop 3.0.1, Hive 3.1.0, Spark 2.3.1) is fallback only | Spark 2.3.1 vs 3.5.x incompatibilities; benchmarks must run on one machine |
| 2026-12-08 | Code limited to PySpark DataFrame API and standard HiveQL | Compatibility with HDP fallback |
| 2026-12-08 | Replicated data is allowed for scalability tests only and must be labelled as replicated in the article | Fabricated results are forbidden |
| 2026-12-08 | Single-node Hadoop: parallelism studied via cores/executors, not nodes | 2 OCPU and 12 GB RAM only |
| 2026-12-08 | Task split agreed: Oussama = infrastructure, MapReduce, Hive, benchmarks; Bilal = data, ML, dashboard | See `TASKS.md` |

---

## Log (append new entries at the bottom)

### 2026-12-08 | Oussama | Planning
**Done:**
- Analysed the project sheet (project 8) and Bilal's PFE architecture.
- Task split, folder structure, environment decision and access model agreed with Bilal.
- Created `PROJECT.md`, `TASKS.md`, `PROGRESS_LOG.md`, `SSH_GUIDE.md`.

**Found / decisions:**
- See "Decisions already made" above.

**Next / handoff:**
- Oussama: create GitHub repo and invite Bilal; install Hadoop/Spark/Hive on the server (O1); create Bilal's user once he sends his SSH public key.
- Bilal: generate an SSH key, send the `.pub` file to Oussama; start B1 (data collection scripts) locally while waiting for server access.

### 2026-12-08 | Oussama | O1, O2
**Done:**
- Server set up: 4 GB swap, Java 8, Hadoop (HDFS + YARN, single node), Spark, Hive. Test jobs passed.
- GitHub repo created and pushed; Bilal invited. User `bilal` (no sudo) created, SSH login verified.
- Shared folder /srv/meteo-data (group meteo). Web UIs 9870 and 8088 work through SSH tunnel.
- Loaded Bilal's PFE dataset into HDFS; fsck HEALTHY.

**Found / decisions:**
- PFE CSV covers 2015-01-01 to 2025-12-31 (not 2014-2024): 96,432 rows, no duplicate times, no empty fields.
- Columns: time + 10 variables (dew_point_2m still present). Added a `city` column in the clean copy.
- Replication factor 1 (single DataNode). Oracle security list: only TCP 22 open (plus ICMP).
- Hive 3.x is end-of-life; kept 3.1.3 for HDP compatibility.
- YARN jobs run as `ubuntu`, so Bilal's "no sudo" is not a strict barrier.

**Commands / paths / versions worth remembering:**
- Java 1.8.0_514, Hadoop 3.3.6, Spark 3.5.10, Hive 3.1.3, Python 3.12.3
- /opt/hadoop, /opt/spark, /opt/hive; env in /etc/profile.d/meteo.sh
- HDFS: /meteo/raw/alhoceima_pfe.csv, /meteo/clean/weather/alhoceima.csv
- YARN memory 6 GB; Spark default driver 2 GB (not enforced)
- After reboot: start-dfs.sh && start-yarn.sh (never reformat the NameNode)
- Hive uses embedded Derby: one session at a time

**Problems and fixes:**
- SSH timeout: fixed with Oracle "Connect public subnet to internet" quick action.
- Slow Apache archive download: used dlcdn.apache.org for Hadoop.

**Next / handoff:**
- Oussama: O3 MapReduce (daily, monthly, yearly).
- Bilal: B1 multi-city dataset with columns `city` + the same 11 as the PFE CSV; confirm date range.

### 2026-12-08 | Oussama | O3
**Done:**
- Hadoop Streaming (Python) daily, monthly and yearly aggregation per city, with combiner.
- Ran the 3 jobs on YARN on the PFE dataset; all completed successfully.
- Verified all three outputs against pandas on the full file: OK.
- Screenshots taken for the article.

**Found / decisions:**
- Each job: 2 map tasks, 1 reduce task, 96433 map input records (with header).
- Combine output / reduce output: day 4019/4018, month 133/132, year 12/11.
- Annual mean temperature was highest (19.29 °C) and precipitation lowest (188.8 mm) in 2023, within 2015-2025.

**Commands / paths / versions worth remembering:**
- Run: cd ~/meteo-bigdata/mapreduce && bash run_mr.sh
- Input: /meteo/clean/weather ; output: /meteo/output/mr/{day,month,year}/part-00000
- TSV, no header: city, period, hours, temp avg/min/max, humidity avg/min/max, precip total, precip max hourly
- Check: verify.py (inputs in /tmp/o3/)
- Ran: hdfs dfs -chmod -R 775 /meteo/clean

**Problems and fixes:**
- None in the final runs.

**Next / handoff:**
- Oussama: O4 Hive.
- Bilal: all city CSVs in /meteo/clean/weather need the same columns in the same order. MapReduce outputs are available for the dashboard.
- Rerun O3 and verify once the multi-city data is loaded.

### 2026-12-08 | Oussama | O4
**Done:**
- Created Hive database `meteo`, external table `weather_hourly` and view `weather`.
- Ran queries: yearly/monthly temperature, yearly humidity and rainfall, seasonal, extremes, city comparison.
- Exported results to hive/results/*.tsv.

**Found / decisions:**
- Row count 96432. Yearly temperature, rain totals and max hourly rain match MapReduce.
- Rainy day = daily total >= 1 mm; seasons DJF/MAM/JJA/SON (December in its calendar year).
- 2015-2025 range: yearly rain 188.8 mm (2023) to 437.1 mm (2018); rainy days 32 (2017) to 77 (2018).

**Commands / paths / versions worth remembering:**
- Run: cd ~/meteo-bigdata/hive && bash run_hive.sh
- HDFS results: /meteo/output/hive/<name>

**Problems and fixes:**
- `column` not installed: used `expand -t 14`.

**Next / handoff:**
- Oussama: O5 benchmarks.
- Bilal: dashboard can use hive/results/*.tsv. Rerun run_hive.sh after multi-city data is loaded.

### 2026-12-09 | Oussama | O5
**Done:**
- Generated REPLICATED datasets in HDFS (/meteo/bench/replicated_{100,500,1024}mb): 14 / 70 / 143 copies of the PFE data, 1,350,048 / 6,750,240 / 13,789,776 rows. Copy k has city "<city>_rNNNN". fsck HEALTHY.
- Benchmarked the same daily aggregation: MapReduce (Streaming Python), Hive, Spark on YARN (2 executors x 1 core), Spark local[1], Spark local[2]. 3 sizes x 3 runs each.
- Summary and figures generated (summary.csv, fig_time_vs_size.png, fig_spark_cores.png).

**Found / decisions:**
- Output rows identical across engines: 56,252 / 281,260 / 574,574 (copies x 4018 days).
- Mean seconds at 100 / 500 / 1024 MB: MR 37.4 / 83.6 / 151.3; Hive 46.0 / 53.6 / 72.8; Spark YARN 51.6 / 59.4 / 70.5; Spark local[1] 19.9 / 34.4 / 52.3; Spark local[2] 19.0 / 27.4 / 37.9. Std <= 1.9 s.
- Spark local[1] -> local[2] speedup: 1.05 / 1.26 / 1.38.
- Hive and Spark on YARN have a high fixed startup cost; MR grows fastest (x4.0 for x10.2 data). MR mapper/reducer are Python Streaming, Hive/Spark are JVM: implementation comparison, not framework only.
- Settings: 2 reducers / shuffle partitions in all engines; times are wall-clock including startup; page cache not cleared. Server confirmed idle by both teammates.

**Commands / paths / versions worth remembering:**
- Generate: python3 benchmarks/generate_replicated.py INPUT.csv SIZE_MB | hdfs dfs -put - PATH
- Run: bash benchmarks/run_bench.sh "100 500 1024" 3 (ENGINES=hive to run a subset); then python3 benchmarks/summarize.py
- Results: benchmarks/results_20261209_0938.csv

**Problems and fixes:**
- First Hive run returned 1 extra row per size: CREATE TABLE ... LIKE did not copy skip.header.line.count, so the header counted as data. Fixed with ALTER TABLE ... SET TBLPROPERTIES in run_bench.sh; Hive rerun. Old Hive rows kept in benchmarks/excluded_hive_header_bug.csv.

**Next / handoff:**
- Oussama: O6 article (infrastructure side).
- Bilal: MLlib training time per model (B3) goes into O5 once available, measured on an idle server.



### 2026-12-12 | Bilal | B1, B2, B3 (work done 2026-12-09 to 2026-12-12)
**Done:**
- B1: hourly NASA POWER data for 37 Moroccan cities, 2001-2025 (`ingestion/collect_nasa_hourly.py`), cleaned with `ingestion/clean_nasa.py`, loaded in HDFS `/meteo/clean/weather` (37 files, 574 MB).
- B2: `spark_ml/b2_features.py` writes Parquet to `/meteo/clean/features/{train,test,names}`.
- B3: `spark_ml/b3_models.py` and `spark_ml/b3b_full.py` train Linear Regression, Random Forest and GBT (Spark MLlib), metrics in HDFS.
- B4 (dashboard) and B6 (article ML parts) are in progress and not pushed yet.

**Found / decisions:**
- Open-Meteo stopped the download (daily request limit, HTTP 429) at 25 cities, so the final dataset comes from NASA POWER (hourly, 2001-2025). The Open-Meteo files are not used.
- Data: 37 cities, 219,144 hourly rows per city (every hour of 2001-2025 is present, a missing value is an empty field), 8,108,328 rows in total. Tan-Tan was excluded (download incomplete, 4 years only). Duplicates removed.
- Columns (11, same names and order as the PFE file, `city` added last; `wind_gusts_10m` does not exist in NASA POWER and is not included): time, temperature_2m, relative_humidity_2m, surface_pressure, wind_speed_10m, precipitation, cloud_cover, wind_direction_10m, shortwave_radiation, dew_point_2m, city.
- NASA to Open-Meteo names: T2M, RH2M, PS, WS10M, PRECTOTCORR, CLOUD_AMT, WD10M, ALLSKY_SFC_SW_DWN, T2MDEW. Unit conversions: surface pressure kPa to hPa (x10), wind speed m/s to km/h (x3.6). The other units are used as given by NASA.
- NASA POWER is a satellite/reanalysis-based product, not station data. Open question: the time standard of the timestamps (UTC or local solar time) was not set in the download script and has not been verified.
- Features (26): current weather values, temperature lags (1, 2, 3, 6, 12, 24, 48, 168 h), rolling mean/std, 3 h changes of pressure and humidity, cyclic hour/day-of-year, all computed per city with Window functions. `dew_point_2m` is not used as a feature. Target: temperature at H+1.
- Chronological split: train 2001-2020, test 2021-2025 (1,621,451 test rows). No shuffle.
- Test results, 2021-2025 (MAE, RMSE in degrees C): Persistence (T(H+1)=T(H)): R2 0.9699, MAE 0.893, RMSE 1.309. Linear Regression (100% of train): R2 0.9958, MAE 0.324, RMSE 0.490. Random Forest (10% of train): R2 0.9896, MAE 0.535, RMSE 0.768. GBT (10%): R2 0.9904, MAE 0.555, RMSE 0.739. RF_full (100%): R2 0.9892, MAE 0.547, RMSE 0.785. GBT_full (100%): R2 0.9880, MAE 0.635, RMSE 0.826.
- Linear Regression is the best model. Training the trees on the full train set did not improve them. The comparison is not fully controlled: RF/GBT on 10% used 30 trees/iterations, the full-data runs used 20. No hyperparameter search.
- PFE baseline (Al Hoceima, scikit-learn Linear Regression, from the notebook): R2 0.9699, MAE 0.700, MSE 0.931. Indicative only (different source, period, city and features).
- Training times (s): LR 31, RF 47, GBT 53 (10% sample), RF_full 249, GBT_full 478. Measured on the shared server, NOT official benchmarks.

**Commands / paths / versions worth remembering:**
- HDFS: `/meteo/clean/weather` (data), `/meteo/clean/features/{train,test,names}`, `/meteo/models/{LinearRegression,RandomForest,GBT,RF_full,GBT_full}`, `/meteo/output/ml/{metrics,metrics_full,predictions,by_city,importances}`.
- Run: `spark-submit --master local[2] --driver-memory 3g <script>.py` (about 4 min for RF_full, 8 min for GBT_full).
- Local copy of the cleaned files: `~/clean/` (user bilal)
- Shared copy: `/srv/meteo-data/clean_nasa/` (37 files)

**Problems and fixes:**
- Open-Meteo HTTP 429: replaced by NASA POWER.
- The old PFE file `alhoceima.csv` was deleted from `/meteo/clean/weather` (different schema and period, and it would duplicate the city). Any MapReduce output computed before this change was made on that single-city file and is obsolete.

**Next / handoff:**
- Oussama, O3: re-run `bash run_mr.sh` (day, month, year) on `/meteo/clean/weather` (now 37 cities, 2001-2025). The dashboard reads `/meteo/output/mr/year` (getmerge) and still shows only Al Hoceima 2015-2025 from the old run.
- Oussama, O4: Hive external table with 11 columns: time STRING, temperature_2m, relative_humidity_2m, surface_pressure, wind_speed_10m, precipitation, cloud_cover, wind_direction_10m, shortwave_radiation, dew_point_2m (all DOUBLE), city STRING. Comma-separated, each file has a header line (`skip.header.line.count`=1), an empty field is a missing value.
- Oussama, O5: generate the replicated datasets from the new data (574 MB for the real data; label them as replicated). The training times above are indicative; please re-measure when the server is idle (3 repetitions).
- Bilal: dashboard (B4, waiting for the MapReduce output), `b3c_predictions.py` (predictions of all models, not run yet), article ML sections (B6).

### 2026-12-12 | Oussama | O2, O3, O4
**Done:**
- O2: checked the 37-city data in HDFS with fsck.
- O3: re-ran day, month and year MapReduce jobs on the 37-city data; verified against pandas.
- O4: recreated the Hive table and view for the new column order; re-ran all queries and exported results.

**Found / decisions:**
- /meteo/clean/weather: 574.0 MB, HEALTHY, replication 1, no missing or corrupt blocks.
- MR rows = pandas rows: day 337,847, month 11,100, year 925 (all OK).
- Hive: 8,108,328 rows, 37 cities. Yearly temperature (avg/min/max) and rain totals match MapReduce (925 city-years).
- NASA timestamps are in Local Solar Time: the download script sets no time-standard and the NASA POWER hourly API defaults to LST (from its documentation). State this in the article.

**Commands / paths / versions worth remembering:**
- cd mapreduce && bash run_mr.sh ; python3 verify.py (inputs in /tmp/o3/)
- cd hive && bash run_hive.sh

**Problems and fixes:**
- verify.py shows a harmless DtypeWarning (repeated header lines in the concatenated input).

**Next / handoff:**
- Oussama: O5 (update benchmark scripts, MLlib timing), then O6.
- Bilal: MR and Hive outputs for 37 cities are ready for the dashboard.


### 2026-12-12 | Oussama | O5
**Done:**
- Benchmarked the daily aggregation on the REAL 37-city data (574 MB), 3 runs per engine, all ok, 337,847 output rows.
- Re-measured MLlib training time, 3 runs per model, server idle.

**Found / decisions:**
- Mean (std) seconds: Spark local[2] 30.4 (0.5), local[1] 38.3 (1.0), Hive 59.3 (0.6), Spark YARN 63.1 (1.6), MR 193.0 (1.0). local[1] -> local[2] speedup 1.26.
- MLlib fit time, mean (std) seconds: LR 21.6 (2.6), RF 10% 56.2 (11.9), GBT 10% 51.3 (1.3), RF full 313.2 (5.1), GBT full 458.6 (3.7). Data cached before timing.
- MR map splits: {'real': '37', '500MB': '4', '1024MB': '8'}. Real data = 37 files, replicated sets = one file each.
- Earlier size benchmarks are kept: they use REPLICATED Al Hoceima (PFE) data.

**Commands / paths / versions worth remembering:**
- benchmarks/run_real.sh, benchmarks/mllib_timing.py ; results in benchmarks/real_*.csv and mllib_times.csv

**Next / handoff:**
- Oussama: O6 article (infrastructure side).
- Bilal: use these MLlib times in the article instead of the indicative ones.

### 2026-12-12 | Oussama | O5 (small files test)
**Done:**
- MapReduce daily aggregation on REAL data with CombineTextInputFormat (split max 128 MB), 3 runs.

**Found / decisions:**
- Runs: 103.0, 102.3, 117.1 s; mean 107.5, std 8.4; 337,847 output rows each.
- Map splits 37 -> 5; mean time 193.0 -> 107.5 s (1.8x faster). Small files were a major cost for MapReduce.
- Settings otherwise the same as run_real.sh (2 reducers).

**Commands / paths / versions worth remembering:**
- benchmarks/run_combine.sh ; results in benchmarks/combine_*.csv

**Next / handoff:**
- Oussama: O6 article.


### 2026-12-12 | Oussama | Decisions (S)
**Found / decisions:**
- Article in English. Dashboard in Streamlit. Kafka layer (B5) not included, mentioned as future work.
- Benchmarks report both Spark local and YARN.

**Next / handoff:**
- Bilal: write the ML sections in English; B5 is dropped.

### 2026-12-12 | Oussama | O6
**Done:**
- article/main.tex (IEEE): drafted Introduction, Architecture, Setup, benchmark results and Climate Trends.

**Found / decisions:**
- Azrou = Ifrane and Berrechid = Casablanca = Mohammedia in yearly temperature and rainfall: 34 distinct series out of 37.
- 2001-2025, mean of distinct series: temperature +0.44 C/decade (p=0.004); rainfall -21 mm/decade (p=0.55, not significant).

**Next / handoff:**
- Oussama: check references, page layout, final architecture figure (S1).
- Bilal: ML sections and Related Work in article/main.tex; note the duplicate series.

### 2026-12-12 | Oussama | O6 (data check)
**Found / decisions:**
- Hourly data (all columns except city) are identical for Azrou/Ifrane and for Berrechid/Casablanca/Mohammedia (md5 on the HDFS files): 34 distinct series.
- /srv/meteo-data/clean_nasa/ does not exist on the server, although the B1 entry says it does.

**Next / handoff:**
- Bilal: mention the 34 distinct series in the ML sections (pooled and per-city results include duplicates); check the shared copy path.


### 2026-12-12 | Oussama | O6, S2
**Done:**
- O6 sections complete; the six paper references checked against online sources.
- README.md written (dashboard instructions pending).

**Problems and fixes:**
- run_bench.sh updated for the new table and deleted alhoceima.csv (not re-run).

**Next / handoff:**
- Bilal: send dashboard run instructions for the README.

### 2026-12-13 | Bilal | B3c, B4, B6
**Done:**
- B3c: `spark_ml/b3c_predictions.py` loads the 5 saved models and writes the predictions of the last 14 days of the test set (2025-12-18 to 2025-12-31) and the RMSE/MAE per city for every model: `/meteo/output/ml/predictions_all`, `/meteo/output/ml/by_city_all`.
- B4: Streamlit dashboard `dashboard/app.py` (dark Peach Sorbet theme), 3 tabs: climate trends of the 37 cities (from the MapReduce yearly output `/meteo/output/mr/year`), model comparison (metrics, error per city, feature importance), real vs predicted temperature with a "predict the next hour" replay. Runs on the server (tmux session `dash`, port 8501) and is opened through an SSH tunnel.
- B6: ML parts of the article written in `article/ml_parts.tex` (blocks to merge into the main.tex of the article) with `article/refs_ml.bib`.

**Found / decisions:**
- Timestamps: the POWER hourly API returns local solar time (LST) by default and our download did not set `time-standard`, so all timestamps are LST (offset from UTC derived from the longitude, 15-degree bands). This answers the open question of the previous entry. It is consistent within a city and does not affect the forecasting task, but it differs from Morocco's legal time by 1-2 h and from the Open-Meteo/PFE data.
- Identical series: some close cities appear to share one NASA grid cell (reported: Azrou = Ifrane; Berrechid = Casablanca = Mohammedia), which would give about 34 distinct series instead of 37. To confirm with an md5 comparison of the data columns (a one-hour shift is possible between cities in different LST bands). No retraining needed; per-city results of such cities are not independent and the global metrics count them more than once. To be stated in the article (Data, Limitations).
- The yearly-mean heatmap shows 2018 as a cooler year for all cities. The Open-Meteo series of Al Hoceima (PFE) shows the same dip (17.51 degC in 2018, 18.27 in 2017, 18.07 in 2019). Cause not investigated.
- An out-of-time check on 2026 data was considered and skipped for lack of time: the dashboard shows the last 14 days of 2025 (held-out test data, never used for training).

**Commands / paths / versions worth remembering:**
- Dashboard data: `hdfs dfs -getmerge /meteo/output/ml/<metrics|metrics_full|predictions_all|by_city_all|importances> ~/dashboard_data/<name>.csv` and `hdfs dfs -getmerge /meteo/output/mr/year ~/dashboard_data/year.tsv`.
- Tunnel: `ssh -o ServerAliveInterval=30 -L 8501:localhost:8501 bilal@<SERVER_IP>`, then http://localhost:8501.
- Python packages in `~/venv`: streamlit, plotly, pandas.

**Problems and fixes:**
- Dashboard crash on the one-hour prediction: Spark writes timestamps ending with Z, pandas read them with a time zone and the comparison with a naive time always failed. Fixed by dropping the time zone when reading.
- The dashboard showed one city because it read an old `year.tsv`; fixed by copying the new MapReduce output (the app now reloads files when they change).
- The tunnel dropped after a while and the widgets froze ("CONNECTING"); fixed with `ServerAliveInterval`.

**Next / handoff:**
- Bilal: merge `article/ml_parts.tex` into the article `main.tex`, fill the red TODOs, take the dashboard screenshots.
- Oussama: nothing new is required from Bilal's side; the dashboard keeps using `/meteo/output/mr/year` (if the MapReduce output is regenerated, run the getmerge command above and restart the dashboard).

### 2026-12-14 | Oussama | S2 (repo cleanup)
**Done:**
- README: dashboard section, `b3c_predictions.py` step, dashboard dependencies. `dashboard/requirements.txt` added, real page icon in `app.py`.
- `ingestion/collect_nasa_hourly.py`: English docstring, removed the leftover [:60] hack (comments only, no change of results).

**Found / decisions:**
- Article review fixes (headings, Fig. 1 arrows, 2018 cross-check, figure layout) are being finished and will be pushed separately.

**Next / handoff:**
- Oussama: finish the article, S5 demo backup, S6 submission package.
- Bilal: nothing pending, his work is complete.

### 2026-12-14 | Oussama | S1, S2, S3, S4 (final article and repo cleanup)
**Done:**
- Article finished and pushed: shorter abstract, gap statement and outline in the Introduction, Related Work in three subsections (added Duffy et al., Swe et al., Driouech et al.), Data trimmed to description, evaluation protocol in Section IV, single Limitations section, floats pinned, Fig. 3 heatmap regenerated (`article/make_fig_trends.py`), dashboard-models figure removed, uncited comparison with the earlier project removed.
- README: dashboard section, `b3c_predictions.py` step, dashboard dependencies. `dashboard/requirements.txt` added, real page icon in `app.py`.
- `ingestion/collect_nasa_hourly.py`: English docstring, removed the leftover [:60] hack (comments only, no change of results).
- `spark_ml/b3c_predictions.py` copied from /home/bilal (it had never been pushed), header comment added, committed.

**Found / decisions:**
- TASKS.md: S1-S4 set to done.
- Article is within the 10-page limit.

**Next / handoff:**
- Oussama: S5 (demo backup on laptop, slides), S6 (submission package).
- Bilal: nothing pending, his work is complete.

### 2026-12-14 | Oussama | O6, S4
**Done:**
- Final review of article/main.tex: 2018 wording, YARN sentence, humidity/precipitation results, reference order, code and data availability statement.

**Found / decisions:**
- Result numbers re-checked against hive/results and HDFS outputs: all match. No missing temperatures (8,108,328 valid readings).

**Next / handoff:**
- Oussama: rebuild article.pdf, S5 (slides, demo backup), S6 (submission package).
