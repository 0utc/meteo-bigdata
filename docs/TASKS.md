# TASKS.md: Task split (Oussama / Bilal)

> No fixed dates: everyone works at their own pace. Only the global deadline matters (**article and code: December 20, 2026; presentation: December 21, 2026**).
> Tick a box when a task is **done and verified** and add an entry in `PROGRESS_LOG.md`.
> Status values: `todo`, `in progress`, `blocked`, `done`.

---

## Oussama: infrastructure and Big Data processing

| ID | Task | Status |
|---|---|---|
| O1 | Server setup | done |
| O2 | Data in HDFS | in progress |
| O3 | MapReduce jobs | done |
| O4 | Hive analysis | in progress |
| O5 | Benchmarks | in progress |
| O6 | Article: infrastructure parts | todo |

### O1. Server setup
- [x] Install Java, Hadoop (HDFS + YARN), Spark, Hive on the Oracle server (ARM-compatible versions)
- [x] Configure single-node (pseudo-distributed) Hadoop and verify with `jps`
- [x] Create Linux user for Bilal (no sudo, SSH key only) and shared group/folder
- [x] Cap Spark memory per user (about 3-4 GB driver)
- [x] Check that web UIs are reachable through SSH tunnel (NameNode 9870, YARN 8088)
- [x] Create the GitHub repo and invite Bilal

### O2. Data in HDFS
- [x] Design HDFS directory layout (`/meteo/raw`, `/meteo/clean`, `/meteo/output`, `/meteo/models`)
- [ ] Load Bilal's dataset into HDFS, set the replication factor, check blocks with `hdfs fsck`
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
- [ ] Queries: seasonal comparison and per-city comparison
- [x] Save query results for the dashboard and the article

### O5. Benchmarks
- [x] Generate replicated datasets (about 100 MB, 500 MB, 1 GB), labelled as replicated
- [x] Same aggregation task in MapReduce vs Hive vs Spark on each size
- [x] Spark with 1 core vs 2 cores (`local[1]`, `local[2]`, or executors)
- [ ] MLlib training time per model
- [x] Each measurement repeated at least 3 times; results as CSV in `benchmarks/`
- [x] Figures and tables for the article

### O6. Article (infrastructure side)
- [ ] IEEE LaTeX template setup in `article/`
- [ ] Introduction
- [ ] Methodology and Proposed Architecture (system and storage/processing part)
- [ ] Implementation and Experimental Setup
- [ ] Benchmark results and scalability discussion

---

## Bilal: data and machine learning

| ID | Task | Status |
|---|---|---|
| B1 | Data collection and cleaning | todo |
| B2 | PySpark feature engineering | todo |
| B3 | Spark MLlib models | todo |
| B4 | Dashboard | todo |
| B5 | Optional: live Kafka layer | todo |
| B6 | Article: ML parts | todo |

### B1. Data collection and cleaning
- [ ] Open-Meteo download script for several Moroccan cities (Al Hoceima, Fes, Nador, Casablanca, ...) over a long range (target 2000-2025)
- [ ] Cleaning (missing values, duplicates, types), same 9 variables as the PFE
- [ ] Final CSV in `/srv/meteo-data/` on the server; script in `ingestion/`
- [ ] Short data description (rows, columns, ranges) in `PROGRESS_LOG.md`

### B2. PySpark feature engineering
- [ ] Port preprocessing to PySpark DataFrame API (Year/Month/Day/Hour)
- [ ] Lag features (`24, 48, 120, 240, 360, 480, 720` hours), per city
- [ ] Target = temperature at H+1
- [ ] Scaling and **chronological** 80/20 split (no shuffle)
- [ ] Save the prepared dataset to HDFS (Parquet or CSV)

### B3. Spark MLlib models
- [ ] Linear Regression, Random Forest, GBT (MLlib)
- [ ] Evaluation: R², MAE, RMSE on the test set
- [ ] Comparison with the PFE baseline (scikit-learn/XGBoost) in one table
- [ ] Save the best model to HDFS (`/meteo/models`)
- [ ] Training time per model (shared with O5)

### B4. Dashboard
- [ ] Climate trends (from the MapReduce/Hive outputs)
- [ ] Real vs predicted temperature
- [ ] Model selection and basic interactivity
- [ ] Runs on the server and is reachable through an SSH tunnel; screenshots for the article

### B5. Optional: live Kafka layer
- [ ] Only if everything else is done: Visual Crossing + Kafka pipeline from the PFE, adapted to the server

### B6. Article (ML side)
- [ ] Related Work
- [ ] ML parts of Methodology (features, models, evaluation protocol)
- [ ] ML parts of Results and Discussion (metrics tables, prediction figures, baseline comparison)

---

## Shared

| ID | Task | Status |
|---|---|---|
| S1 | Architecture diagram (final version) | todo |
| S2 | README with install and run instructions | todo |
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
