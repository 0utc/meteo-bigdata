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
| Real dataset (multi-city) | not collected yet |
| PFE dataset | Al Hoceima, 2015-01-01 to 2025-12-31, 96,432 hourly rows |
| Location on disk | /srv/meteo-data/alhoceima_pfe.csv, /srv/meteo-data/clean/alhoceima.csv |
| Location in HDFS | /meteo/raw/alhoceima_pfe.csv, /meteo/clean/weather/alhoceima.csv (with `city` column) |
| Replicated datasets (100 MB / 500 MB / 1 GB) | generated: /meteo/bench/replicated_{100,500,1024}mb (HDFS), labelled replicated |
| MapReduce outputs (PFE data) | /meteo/output/mr/{day,month,year} (HDFS) |
| Hive results (PFE data) | /meteo/output/hive/ (HDFS), hive/results/*.tsv (repo) |

### Services running / ports (SSH tunnel only)
| Service | Port | Status |
|---|---|---|
| NameNode UI | 9870 | running |
| YARN ResourceManager UI | 8088 | running |
| Streamlit dashboard | 8501 | not running |

### Task status summary
See `TASKS.md`. O1 done, O2 in progress, O3 done (PFE data), O4 in progress (per-city comparison waiting for data), O5 in progress (MLlib timing waiting for B3). No B task logged yet.

### Open issues / blockers
- Waiting for Bilal's multi-city dataset (B1).
- Bilal to confirm the date range (PFE docs said 2014-2024, file is 2015-2025).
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
