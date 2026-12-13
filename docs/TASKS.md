# TASKS.md: Task split (Oussama / Bilal)

> No fixed dates: everyone works at their own pace. Only the global deadline matters (**article and code: December 20, 2026; presentation: December 21, 2026**).
> Tick a box when a task is **done and verified** and add an entry in `PROGRESS_LOG.md`.
> Status values: `todo`, `in progress`, `blocked`, `done`.

---

## Oussama: infrastructure and Big Data processing

| ID | Task | Status |
|---|---|---|
| O1 | Server setup | done |
| O2 | Data in HDFS | done |
| O3 | MapReduce jobs | done |
| O4 | Hive analysis | done |
| O5 | Benchmarks | done |
| O6 | Article: infrastructure parts | done |

### O1. Server setup
- [x] Install Java, Hadoop (HDFS + YARN), Spark, Hive on the Oracle server (ARM-compatible versions)
- [x] Configure single-node (pseudo-distributed) Hadoop and verify with `jps`
- [x] Create Linux user for Bilal (no sudo, SSH key only) and shared group/folder
- [x] Cap Spark memory per user (about 3-4 GB driver)
- [x] Check that web UIs are reachable through SSH tunnel (NameNode 9870, YARN 8088)
- [x] Create the GitHub repo and invite Bilal

### O2. Data in HDFS
- [x] Design HDFS directory layout (`/meteo/raw`, `/meteo/clean`, `/meteo/output`, `/meteo/models`)
- [x] Load Bilal's dataset into HDFS, set the replication factor, check blocks with `hdfs fsck`
- [x] Screenshots of the NameNode UI for the article

### O3. MapReduce (Hadoop Streaming, Python)
- [x] Mapper/reducer: aggregation by **day** (avg/min/max temperature, humidity, precipitation)
- [x] Same by **month**
- [x] Same by **year**
- [x] Run scripts and short documentation in `mapreduce/`
- [x] Verify results against a pandas computation on a sample

### O4. Hive
- [x] External tables on the HDFS data
- [x] Queries: monthly and yearly temperature trends
- [x] Queries: humidity and rainfall analysis (totals, rainy days, extremes)
- [x] Queries: seasonal comparison and per-city comparison
- [x] Save query results for the dashboard and the article

### O5. Benchmarks
- [x] Generate replicated datasets (about 100 MB, 500 MB, 1 GB), labelled as replicated
- [x] Same aggregation task in MapReduce vs Hive vs Spark on each size
- [x] Spark with 1 core vs 2 cores (`local[1]`, `local[2]`, or executors)
- [x] MLlib training time per model
- [x] Each measurement repeated at least 3 times; results as CSV in `benchmarks/`
- [x] Figures and tables for the article

### O6. Article (infrastructure side)
- [x] IEEE LaTeX template setup in `article/`
- [x] Introduction
- [x] Methodology and Proposed Architecture (system and storage/processing part)
- [x] Implementation and Experimental Setup
- [x] Benchmark results and scalability discussion

---

## Bilal: data and machine learning

| ID | Task | Status |
|---|---|---|
| B1 | Data collection and cleaning | done |
| B2 | PySpark feature engineering | done |
| B3 | Spark MLlib models | done |
| B4 | Dashboard | done | 
| B5 | Optional: live Kafka layer | todo in the future |
| B6 | Article: ML parts | done |

### B1. Data collection and cleaning
- [x] Download script for 37 Moroccan cities, hourly 2001-2025 (NASA POWER, because the Open-Meteo daily limit blocked the download)
- [x] Cleaning (duplicates, missing years, units), Open-Meteo column names and order (9 weather variables)
- [x] Final CSV in HDFS `/meteo/clean/weather` and in `~/clean/` on the server (user `bilal`); scripts in `ingestion/`
- [x] Short data description (rows, columns, ranges) in `PROGRESS_LOG.md`

### B2. PySpark feature engineering
- [x] Preprocessing in PySpark DataFrame API (calendar features: hour, day of year, cyclic encodings)
- [x] Lag features (1, 2, 3, 6, 12, 24, 48, 168 hours) and rolling means, per city (Window functions)
- [x] Target = temperature at H+1
- [x] **Chronological** split by date: 2001-2020 train, 2021-2025 test (scaling is inside the Linear Regression pipeline, B3)
- [x] Save the prepared dataset to HDFS (Parquet, `/meteo/clean/features`)

### B3. Spark MLlib models
- [x] Linear Regression, Random Forest, GBT (MLlib)
- [x] Evaluation: R², MAE, RMSE on the test set
- [x] Comparison with the PFE Linear Regression baseline: numbers in PROGRESS_LOG (the table goes in the article)
- [x] Save the best model to HDFS (`/meteo/models`)
- [x] Training time per model (indicative, shared server; O5 to re-measure)

### B4. Dashboard
- [x] Climate trends (from the MapReduce yearly output, 37 cities; Hive not used)
- [x] Real vs predicted temperature (last 14 days of the test set, all models)
- [x] Model selection and basic interactivity (city, models, one-hour prediction replay)
- [x] Runs on the server and is reachable through an SSH tunnel; screenshots for the article

### B5. Optional: live Kafka layer
- [ ] Only if everything else is done: Visual Crossing + Kafka pipeline from the PFE, adapted to the server

### B6. Article (ML side)
- [x] Related Work
- [x] ML parts of Methodology (features, models, evaluation protocol)
- [x] ML parts of Results and Discussion (metrics tables, prediction figures, baseline comparison)

---

## Shared

| ID | Task | Status |
|---|---|---|
| S1 | Architecture diagram (final version) | todo |
| S2 | README with install and run instructions | in progress |
| S3 | Abstract, Keywords, Conclusion and Future Work | todo |
| S4 | Final proofreading, references check, page limit (10 pages) | todo |
| S5 | Slides and demo rehearsal | todo |
| S6 | Final submission package (article, code, config, instructions) | todo |

## Working agreements

1. **Pull before you start, push when you stop** (see the workflow in `docs/SSH_GUIDE.md`).
2. **Announce heavy jobs** in the team chat ("I'm using the server for Spark training"). Benchmarks only run when the server is confirmed idle.
3. **Log everything** that matters in `PROGRESS_LOG.md`: what was done, what was found, versions, paths, errors and fixes.
4. If a task needs the other person's output, write it in the log under "Handoffs".
5. Never commit private keys, passwords or large data files.
