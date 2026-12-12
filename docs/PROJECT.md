# PROJECT.md: Project 8, Weather Analysis & Forecasting with a Big Data Platform

> Reference document. Describes **what** the project is. For **who does what** see `TASKS.md`; for **what has been done so far** see `PROGRESS_LOG.md`; for **how to connect to the server** see `SSH_GUIDE.md`.

## 1. Context

| | |
|---|---|
| University | Université Abdelmalek Essaâdi |
| Program | Master Sciences et Ingénierie des Données (SID) |
| Module | Big Data : Concepts, Plateforme Hadoop et Visualisation |
| Project | **No. 8: Analyse et prévision des données météorologiques historiques** |
| Team | Oussama Aissati, Bilal Afallah (binôme) |
| Deadline | **December 20, 2026** |
| Oral presentation + live demo | **December 21, 2026** |

## 2. Objective (from the official project sheet)

Study meteorological data to identify climate trends and forecast the evolution of weather parameters, using the Hadoop ecosystem.

Official steps:

1. Collect historical weather data.
2. Store the data in **HDFS**.
3. Use **MapReduce** to aggregate data by day, month and year.
4. Use **Hive** to analyze temperature, humidity and rainfall.
5. Build a prediction model with **Spark MLlib**.
6. Visualize climate trends and prediction results.

Official technologies: HDFS, MapReduce, Hive, Spark MLlib, Python.

The course also asks us to highlight, where relevant, the contribution of **parallelism and distributed processing** (performance, scalability, resource optimization).

## 3. Deliverables

- Complete technical implementation of the solution.
- Live demonstration of the application (mandatory).
- Experimental evaluation and analysis of the results.
- Structured, commented source code, with configuration files and install/run instructions (`README.md`).
- Scientific article, **max 10 pages including references**, IEEE Conference template (LaTeX), French or English.

Required article sections: Title, Abstract, Keywords (4 to 6), Introduction, Related Work, Methodology and Proposed Architecture, Implementation and Experimental Setup, Results and Discussion, Conclusion and Future Work, References.

Rules: plagiarism and **fabrication of experimental results are strictly forbidden**. All sources must be cited.

## 4. Prior work (Bilal's bachelor PFE, "MeteoAI")

Bilal already built a similar pipeline with scikit-learn and Kafka. It is the **baseline** and a source of reusable code.

- Data: Open-Meteo API, Al Hoceima, 2015-2025, hourly, **96,432 rows**, 9 weather variables (Dew_Point dropped).
- Preprocessing: cleaning, Year/Month/Day/Hour columns.
- Feature engineering: selective lags `[24, 48, 120, 240, 360, 480, 720]` hours, target = temperature at **H+1**, `RobustScaler`, chronological 80/20 split (`shuffle=False`).
- Models: XGBoost, Random Forest, KNN, Linear Regression; metrics R², MAE, MSE.
- Streamlit app: historical prediction with a 720h sliding window.
- Live layer: Visual Crossing API, Kafka producer/consumer (1 row per minute), merge with historical data, XGBoost retraining.

**What is new in the master project:** HDFS storage, MapReduce, Hive, Spark MLlib, scalability benchmarks, and the IEEE article. The Kafka live layer is an optional bonus only.

## 5. Planned architecture

```mermaid
flowchart LR
    A[NASA POWER API<br/>multi-city CSV] --> B[Local CSV<br/>data/]
    B --> C[(HDFS<br/>/meteo/raw)]
    C --> D[MapReduce<br/>Hadoop Streaming Python<br/>daily / monthly / yearly aggregates]
    C --> E[Hive external tables<br/>temperature, humidity, rainfall analysis]
    C --> F[PySpark<br/>feature engineering]
    F --> G[Spark MLlib<br/>LR, RF, GBT]
    D --> H[(HDFS<br/>/meteo/output)]
    E --> H
    G --> H
    H --> I[Dashboard<br/>Streamlit or Zeppelin]
    J[Benchmarks<br/>MR vs Hive vs Spark<br/>1 vs 2 cores, 100MB-1GB] -.-> D
    J -.-> E
    J -.-> G
```

## 6. Environment

### Main environment: Oracle Cloud server (single source of truth)

| | |
|---|---|
| OS | Canonical Ubuntu 24.04 Minimal, **aarch64 (ARM)** |
| Resources | 2 OCPU, 12 GB RAM (shared by two people) |
| Deployment | Single-node (pseudo-distributed) Hadoop; Spark on YARN or local mode |
| Planned versions | Hadoop 3.3.x, Hive 3.1.3, Spark 3.5.x (official tarballs, ARM compatible), Python 3.12 |
| Access | SSH key only, one Linux user each, Bilal without sudo (see `SSH_GUIDE.md`) |

All final code, data, MLlib training and **benchmarks run on this server** so that results are comparable and reproducible.

### Fallback: Bilal's Hortonworks HDP (Ambari)

Hadoop 3.0.1, Hive 3.1.0, **Spark 2.3.1** (Python 3.7 max). Used only for small tests or as plan B for the demo. To stay compatible: **PySpark DataFrame API and standard HiveQL only**.

### Constraints to remember

- Only 2 OCPU and 12 GB RAM: no real multi-node cluster. Parallelism is studied by varying `local[1]`, `local[2]`, and executors/cores, **not** the number of nodes. The article must say this honestly.
- ARM server: no x86-only Docker images or binaries.
- Benchmarks only run when both teammates confirm the server is idle.

## 7. Data

- **Real data:** NASA POWER hourly data (satellite/reanalysis based, Local Solar Time) for 37 Moroccan cities, 2001-2025, 8,108,328 rows (about 574 MB). It replaces Open-Meteo, whose daily request limit blocked the download.
- **Replicated data:** for scalability tests only, the real dataset is replicated to approximately **100 MB / 500 MB / 1 GB**. The article must **clearly state this data is replicated**, not real.
- Raw files in `data/` are never edited. Cleaned files are written separately.
- Large data files are **not committed to GitHub** (listed in `.gitignore`); they live in `/srv/meteo-data/` on the server.

## 8. Conventions

| Topic | Convention |
|---|---|
| Spark code | PySpark DataFrame API only (no deprecated RDD-heavy code unless required) |
| Hive | Standard HiveQL, external tables on HDFS |
| MapReduce | Hadoop Streaming with Python (`mapper.py`, `reducer.py`) |
| Train/test split | **Chronological** 80/20, never shuffled |
| Metrics | R², MAE, RMSE |
| Prediction target | Temperature at H+1 (next hour); other horizons optional |
| HDFS layout | `/meteo/raw`, `/meteo/clean`, `/meteo/output`, `/meteo/models` |
| Benchmarks | Each run repeated at least 3 times; report mean (and std); results saved as CSV in `benchmarks/` |
| Code | Commented, one script = one job, every script has a header explaining inputs/outputs and how to run it |
| Language of docs and code comments | English |

## 9. Repository structure

```
meteo-bigdata/
├── README.md          (install and run instructions, graded)
├── .gitignore
├── docs/              (PROJECT.md, TASKS.md, PROGRESS_LOG.md, SSH_GUIDE.md)
├── ingestion/         (NASA POWER download and cleaning scripts)
├── mapreduce/         (mapper.py, reducer.py, run scripts)
├── hive/              (.hql files)
├── spark_ml/          (feature engineering, training, evaluation, prediction)
├── dashboard/         (Streamlit or Zeppelin)
├── benchmarks/        (timing scripts and result CSVs)
├── article/           (IEEE LaTeX, figures)
└── data/              (gitignored; only .gitkeep and a small sample)
```

## 10. Open questions (update when decided)

- [x] Dashboard: Streamlit
- [x] Cities and years: 37 Moroccan cities, 2001-2025 (NASA POWER)
- [x] Spark on YARN or local mode: both are benchmarked and reported
- [x] Optional Kafka layer: not included (future work)
- [x] Article language: English
