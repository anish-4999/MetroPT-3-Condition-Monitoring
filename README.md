# MetroPT-3 Compressor Anomaly Monitoring

## Live Dashboard
[Open the MetroPT-3 Interactive Dashboard](https://metropt-3-condition-monitoring-gatakeq6n68kog9gqzbw3z.streamlit.app/)

A Streamlit application for **batch anomaly detection and condition monitoring** of a MetroPT-3 air-compressor sensor time series. The application converts raw sensor readings into five-minute feature windows, scores each window with a Robust Statistical Baseline and a reconstruction-based Autoencoder, and combines their persistent anomaly signals into a hybrid warning.

> **Scope — read this first:** this project is an *anomaly-based condition-monitoring prototype*. It is **not a supervised failure-prediction model**. A warning of `1` means that persistent behaviour outside the learned healthy reference was detected. It does not mean that a compressor failure has occurred or will occur, and the application does not output failure probabilities, time-to-failure, or remaining useful life (RUL).

---

## 1. What the application does

The application accepts a compatible raw sensor CSV and runs the following workflow:

1. Validates the required sensor columns and timestamps.
2. Splits the time series at long timestamp gaps.
3. Creates valid five-minute windows.
4. Recreates the 50 engineered features used by the trained anomaly detectors.
5. Loads the saved model bundle (`final_model_bundle.joblib`).
6. Calculates a Robust anomaly score and an Autoencoder reconstruction error for each window.
7. Applies the saved thresholds and a persistence rule to each detector.
8. Combines the detector warnings and displays per-window results and grouped alarm episodes.

The Streamlit dashboard contains four pages:

| Page | Purpose |
|---|---|
| **Overview** | Project summary and explanation of the monitoring approach. |
| **Sensor Monitoring** | Raw sensor preview and time-series exploration. |
| **Anomaly Detection & Alarms** | Upload raw sensor data, run batch inference, inspect anomaly scores and warning episodes, and download results. |
| **Model Performance** | Retrospective evaluation of the final hybrid method on the held-out test period. |

The upload workflow is **batch processing**, not a live connection to a compressor or a streaming ingestion service.

## 2. Dataset and failure records

The project uses the **MetroPT-3 Air Compressor** dataset from the UCI Machine Learning Repository. It contains time-series measurements from a train air-production/compressor unit. The UCI record documents 1,516,948 instances and provides four reported air-leak failure intervals used in this project for retrospective evaluation.

- Dataset: [UCI Machine Learning Repository — MetroPT-3 Dataset](https://archive.ics.uci.edu/dataset/791/metropt%203%20dataset)
- Dataset DOI: [10.24432/C5VW3R](https://doi.org/10.24432/C5VW3R)
- Dataset licence recorded by UCI: **CC BY 4.0**. Retain the source attribution and check the source page for the current terms before redistribution.

### Failure intervals used for evaluation

| Event | Recorded interval used in this project |
|---|---|
| Event 1 | 18 Apr 2020 00:00 to 19 Apr 2020 00:00 |
| Event 2 | 29 May 2020 23:30 to 30 May 2020 06:00 |
| Event 3 | 05 Jun 2020 10:00 to 07 Jun 2020 14:30 |
| Event 4 | 15 Jul 2020 14:30 to 15 Jul 2020 19:00 |

The underlying dataset is not a dense collection of labelled failures. The four maintenance-reported events are a very small number of independent failure cases. This is a central limitation of the evaluation and of any conclusion about generalisation.

### Exploratory data analysis and event reports

The repository includes a concise cross-event synthesis and the detailed event-wise investigations in [`reports/eda/`](reports/eda/):

- [Cross-event EDA summary](reports/eda/EDA_SUMMARY.md) — common patterns, event-specific differences, interpretation cautions, and the limits of the evidence.
- [Event 1 report](reports/eda/event_1_sensor_operating_condition_analysis.md) — simultaneous pre-failure variability collapse and operating-indicator analysis.
- [Event 2 report](reports/eda/event_2_sensor_operating_condition_analysis.md) — changing correlations and periodicity, pressure-recovery decline, and corrected `Caudal_impulses` HIGH-state occupancy.
- [Event 3 report](reports/eda/event_3_sensor_operating_condition_analysis.md) — multi-sensor relationship changes, window-dependent variability, ACF findings, and operational indicators.
- [Event 4 report](reports/eda/event_4_sensor_operating_condition_analysis.md) — increased pre-failure variability, operating-state changes, pressure-system indicators, and ACF findings.

The notebooks contain the executable EDA and modelling workflow; the event reports preserve the detailed written observations and numerical comparisons. The event reports are descriptive investigations, not independent confirmation of a physical failure mechanism.

### Raw CSV columns required by the inference pipeline

The uploaded CSV must contain these columns with these exact names:

**Timestamp**

- `timestamp`

**Analogue sensors**

- `TP2`
- `TP3`
- `H1`
- `DV_pressure`
- `Reservoirs`
- `Oil_temperature`
- `Motor_current`

**Digital signals**

- `COMP`
- `DV_eletric`
- `MPG`
- `LPS`
- `Caudal_impulses`

Additional columns in the CSV are ignored by `feature_pipeline.py`. Timestamps must be parseable and unique. The selected sensor columns must be numeric and must not contain missing/non-numeric values; the current pipeline raises an error rather than silently repairing missing raw readings. Use the same sensor definitions, units, and signal meanings as the MetroPT-3 data. This application is not validated for arbitrary machines or different sensor layouts.

## 3. Feature engineering

`feature_pipeline.py` recreates the feature construction used for the final unsupervised model. The timestamp index (`Window_End`) is retained as metadata for ordering and time-based persistence; it is **not** included in the model's 50 feature values.

### Window construction and quality checks

1. Parse and sort `timestamp`.
2. Start a new continuous segment when the gap between readings is greater than **30 seconds**.
3. Anchor five-minute windows to the start of each continuous segment.
4. Retain complete windows with at least **27 observations** and a maximum within-window gap of **15 seconds or less**.
5. Retain eligible internal partial windows with at least **24 observations**, a maximum gap of **15 seconds or less**, and not located at a segment boundary.
6. For rolling statistics, split calculation segments when an internal reading gap exceeds **15 seconds**.

These rules were designed around the sampling pattern and quality checks in this dataset. They should not be assumed suitable for a different sampling frequency without validation.

### The 50 model inputs

The final model uses 47 base features and three missingness indicators:

| Feature group | Count | Description |
|---|---:|---|
| Per-sensor window statistics | 28 | Mean, standard deviation, minimum, and maximum for each of seven analogue sensors. |
| Ten-minute rolling variability | 7 | Trailing 10-minute rolling standard deviation for each analogue sensor. |
| Physical/operational indicators | 9 | Duty cycle, starts per hour, average loaded duration, pressure decay rate, pressure recovery rate, high-state percentage, MPG activation frequency, LPS activation frequency, and pressure tracking error. |
| Compressor state fractions | 3 | Loaded-state fraction, State 00 fraction, and State 11 fraction. |
| Missingness indicators | 3 | Flags for missing average loaded duration, pressure decay rate, and pressure recovery rate. |
| **Total** | **50** | **Exact ordered model input schema.** |

The 50 feature names and their order are defined in `feature_pipeline.py` and checked against `bundle["feature_columns"]` before inference. Remaining engineered-feature missing values are imputed using the saved training medians. The three missingness flags preserve information about selected operational measures that may not be calculable in every window.

### Historical feature-pipeline verification

The new `feature_pipeline.py` was compared with the original notebook feature table using the same historical preparation setting that excludes the four known failure intervals. The comparison produced:

| Check | Result |
|---|---:|
| Original feature table | 49,364 rows × 50 features |
| Rebuilt feature table | 49,364 rows × 50 features |
| Timestamp indexes identical | Yes |
| Missingness mismatches | 0 |
| Maximum absolute feature difference | 0.0 |

This verifies reproduction of the historical feature calculations for that reference preparation. The Streamlit upload path uses the default `exclude_known_failure_intervals=False`, so uploaded failure-period readings are **retained** and scored.

## 4. Anomaly detection method

The final deployed hybrid consists of two detectors trained using healthy operating data. Failure labels are not used to fit these unsupervised detectors.

### 4.1 Robust Statistical Baseline

For each feature, the healthy training median is used as the centre. Scale is based on the median absolute deviation (MAD), with fallbacks to IQR-based scale, standard deviation, and finally 1 when a usable scale is unavailable.

For each five-minute window, the model calculates absolute scaled deviations, applies `log1p`, and averages the five largest feature deviations. The saved Robust threshold is **8.3048**, selected at the 99th percentile of the healthy calibration scores.

### 4.2 Reconstruction-based Autoencoder

The reconstruction model is implemented with scikit-learn's `MLPRegressor` using hidden layers `(32, 16, 32)`, ReLU activation, Adam optimisation, batch size 256, learning rate 0.001, and up to 300 iterations. A `QuantileTransformer` fitted on the healthy training data transforms features to a normal output distribution before reconstruction.

The per-window reconstruction error is the mean squared difference between the transformed input and its reconstruction across the 50 features. The saved Autoencoder threshold is the **99.8th percentile** of healthy calibration reconstruction errors (approximately **1.21356** in the saved run).

This is a reconstruction-based anomaly detector. It is not a supervised classifier trained to recognise air leaks.

### 4.3 Persistence rule and hybrid warning

Each detector first creates a raw anomaly flag for a five-minute window. The deployed persistence rule is:

- **Rule B:** at least **3 anomalous windows within the trailing 120 minutes**.
- The three windows do **not** have to be consecutive.
- The Robust and Autoencoder persistence rules are evaluated separately.
- The final hybrid warning is the logical OR of those two rule outputs.

In compact form:

```text
Robust_Rule_B = 1 when >= 3 Robust anomaly windows occur in the trailing 120 minutes
AE_Rule_B     = 1 when >= 3 Autoencoder anomaly windows occur in the trailing 120 minutes
Hybrid_Warning = Robust_Rule_B OR AE_Rule_B
```

Interpretation:

| Output | Meaning |
|---:|---|
| `0` | Neither detector met its persistence rule for this window. This does not prove the equipment is healthy. |
| `1` | At least one detector met its persistence rule. This indicates persistent unusual behaviour, not a confirmed failure. |

An anomaly can arise from harmless changes in loading, operating cycles, pressure behaviour, or other normal regime variation. The model does not determine the cause of an anomaly.

### Other models explored but not deployed

- **Isolation Forest** was evaluated as an unsupervised benchmark, but was not included in the final hybrid output.
- **Logistic Regression** and **XGBoost** were tested in separate supervised experiments using 2-hour, 6-hour, and 24-hour failure-horizon labels. Their performance was inconsistent across the four held-out failure events. XGBoost's threshold-calibrated 24-hour experiment, for example, achieved ROC-AUC **0.063** and Average Precision **0.382** on the held-out Event 1 test fold; at a 0.45 threshold, recall was approximately **0.4%**. These models were not retained in the application.

The deployed application therefore uses the Robust + Autoencoder anomaly-warning approach, not the supervised experiments.

## 5. Training, calibration, and retrospective evaluation

### Chronological split used for the unsupervised model

The final unsupervised experiment used chronological periods:

| Period | Role | Windows |
|---|---|---:|
| 01 Feb–21 Mar 2020 | Healthy training | 12,153 |
| 22–31 Mar 2020 | Healthy calibration/validation | 2,529 |
| 01 Apr–31 Aug 2020 | Held-out test | 34,665 |

The Robust and Autoencoder detectors were fitted on the healthy training windows. Their thresholds were selected using the healthy calibration period. The April–August test period was then scored with those fixed model parameters and thresholds.

### Retrospective labels

For evaluation only, `Label_24h` was defined as:

- `1` for windows in the 24 hours immediately preceding a documented failure start;
- `0` for observable windows outside those pre-failure periods;
- unlabelled (`NaN`) for windows during documented failure intervals, the 24-hour recovery periods after failures, and the dataset tail where the full future horizon could not be observed.

The labels were not used to fit the final unsupervised detectors or to generate their anomaly warnings. They were used afterward to assess how warnings overlapped with the defined pre-failure windows. This label is an evaluation proxy, not proof that a physical degradation process was present in every positive window.

### Window-level hybrid metrics

The final retrospective confusion matrix was calculated on **labelled windows only**. Of the 34,665 test windows, 33,646 were labelled and 1,019 were unlabelled/excluded from the confusion matrix.

| | Predicted normal | Predicted warning |
|---|---:|---:|
| **Actual normal** | 29,857 (TN) | 2,812 (FP) |
| **Actual pre-failure window** | 703 (FN) | 274 (TP) |

| Metric | Result |
|---|---:|
| Precision | **8.88%** |
| Recall | **28.04%** |
| F1-score | **13.49%** |
| Specificity | **91.39%** |
| Accuracy | **89.55%** |

**Interpretation:** precision is low because many warning windows occurred outside the defined 24-hour pre-failure labels. The high accuracy should not be presented as evidence of strong detection: the labelled set is dominated by normal windows, and the false-positive count is substantial. Only 274 of 3,086 labelled warning windows were inside the defined pre-failure windows.

### Event-level retrospective results

An event was counted as detected if a hybrid warning occurred in its 24-hour pre-failure evaluation window. Lead time is measured from the first hybrid warning in that window to the recorded failure start.

| Event | First hybrid warning lead time | Result |
|---|---:|---|
| Event 1 | 14.36 hours | Detected |
| Event 2 | 0.63 hours | Detected, less than 2 hours early |
| Event 3 | — | Missed |
| Event 4 | 12.12 hours | Detected |

The hybrid therefore flagged **3 of the 4** documented events retrospectively, but only **2 of 4** had a first warning at least two hours before the recorded failure start. Four events are far too few to establish reliable performance on future failures.

### Detector comparison

| Measure | Robust baseline | Autoencoder | Hybrid |
|---|---:|---:|---:|
| Documented events with a warning | 2/4 | 1/4 | 3/4 |
| Events missed | 2 | 3 | 1 |
| Events warned at least 2 hours early | 1/4 | 1/4 | 2/4 |
| Normal-period alarm episodes | 80 | 16 | 94 |
| Unlabelled-period alarm episodes | 7 | 0 | 7 |
| Approx. normal alarm episodes per day | 0.52 | 0.10 | 0.61 |

The hybrid was retained because the two detectors had complementary event coverage. This choice favoured retrospective event coverage, **not** precision or low false-alarm burden. The hybrid generated more normal-period alarm episodes than either detector alone.

## 6. Example raw-CSV inference run

The Streamlit upload workflow was run on the full MetroPT-3 CSV. That demonstration produced:

| Output | Result |
|---|---:|
| Raw sensor rows | 1,516,948 |
| Valid five-minute feature windows | 50,353 |
| Hybrid warning windows | 3,218 |
| Warning rate | 6.39% |
| UI-grouped alarm episodes | 135 |

These are **batch-inference output counts for the full uploaded file**, not the held-out test metrics above. The full-file run includes a broader time range and known failure periods; it must not be compared directly with the 34,665-window retrospective test confusion matrix.

The UI groups warning windows into episodes. A new episode starts when a warning changes from 0 to 1 or when the gap between warning timestamps exceeds 7.5 minutes. Displayed duration is an approximate five-minute-window span. These UI episode counts also use a different grouping scope from the historical test-only normal/unlabelled episode counts in the model comparison table.

## 7. Important limitations and correct interpretation

1. **Not a failure predictor.** The final model learns a reference for healthy operation and detects deviations. It does not learn a mapping from sensor data to future failure labels.
2. **No failure probability or RUL.** The system does not output the probability of a failure within 2, 6, or 24 hours, nor an estimated time-to-failure.
3. **Only four documented failures.** All event-level conclusions are based on four recorded air-leak events from one dataset. This is not enough to establish robust generalisation.
4. **High false-alarm burden.** Window-level precision was 8.88%, and the hybrid produced 94 normal-period alarm episodes in the retrospective test evaluation. A warning should be investigated, not treated as a failure diagnosis.
5. **Normal operating regimes can look anomalous.** Loading cycles, pressure fluctuations, and changes in operating behaviour can exceed thresholds even when no failure follows.
6. **Single-dataset validation.** The model has not been validated on another compressor, train, plant, sensor configuration, or sampling regime.
7. **Batch, not live, monitoring.** The current Streamlit application analyses a CSV uploaded by a user. It is not connected to a live sensor feed or maintenance system.
8. **Strict raw-data requirements.** Missing/non-numeric selected raw sensor values and duplicate timestamps cause processing errors. The input must be compatible with the MetroPT-3 signal schema.
9. **Threshold and persistence sensitivity.** Thresholds and Rule B were selected for this dataset and are not universal operating limits.
10. **Retrospective labels are approximate.** A window in the 24 hours before a recorded failure is treated as positive for evaluation. That does not establish the physical cause or prove that the anomaly was a causal precursor.

### Defensible project description

Use wording such as:

> Built an anomaly-based compressor condition-monitoring prototype using a Robust Statistical Baseline and a reconstruction-based Autoencoder. Engineered 50 features from five-minute sensor windows, calibrated anomaly thresholds on healthy data, combined persistent anomaly signals, and deployed batch CSV inference and alarm-episode visualisation in Streamlit. In retrospective evaluation on four documented air-leak events, the hybrid system flagged 3/4 events, while achieving 8.88% window-level precision and exhibiting a substantial false-alarm burden. The system detects persistent deviations; it does not directly predict failures.

Avoid describing this as a validated failure-prediction model or claiming that a warning means a failure will happen.

## 8. Setup and run instructions

### Requirements

- Python **3.12** is recommended for the project environment.
- The saved `final_model_bundle.joblib` was serialized with scikit-learn **1.9.0**. Use the same scikit-learn version when loading the bundle to reduce compatibility warnings or failures.
- `pyarrow` is included in the runtime requirements because the serialized environment may reference Arrow support during loading.

### Create an environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Run Streamlit

From the project root (the directory containing `app.py`):

```bash
python -m streamlit run app.py --server.maxUploadSize 500 --server.maxMessageSize 500
```

The repository also includes `.streamlit/config.toml` with the 500 MB upload/message limits. The command above sets the limits explicitly for the running process.

### Required runtime files

The following files must be in place:

```text
app.py
app_pages/
    overview.py
    sensor_monitoring.py
    anomaly_detection.py
    model_performance.py
feature_pipeline.py
model_pipeline.py
final_model_bundle.joblib
.streamlit/config.toml
requirements.txt
```

The Sensor Monitoring page may also require the local raw dataset at the path referenced by that page. The raw dataset is not included in this documentation bundle; download it from UCI and keep it out of version control if you do not want to commit a large data file.

### Upload size and memory

The Streamlit upload limit is configured to 500 MB. A 218 MB CSV can require substantially more RAM after it is parsed into a pandas DataFrame and expanded into window-level features. Large uploads should be run on a machine with sufficient memory. The current app reads the upload into memory rather than streaming it in chunks.

## 9. Project structure

A typical project layout is:

```text
manufacturing_project/
├── app.py
├── app_pages/
│   ├── overview.py
│   ├── sensor_monitoring.py
│   ├── anomaly_detection.py
│   └── model_performance.py
├── feature_pipeline.py
├── model_pipeline.py
├── final_model_bundle.joblib
├── .streamlit/
│   └── config.toml
├── requirements.txt
├── requirements-notebooks.txt
├── 01_data_understanding.ipynb
├── 02_model_dataset.ipynb
├── 03_model_training.ipynb
├── reports/
│   └── eda/
│       ├── EDA_SUMMARY.md
│       ├── event_1_sensor_operating_condition_analysis.md
│       ├── event_2_sensor_operating_condition_analysis.md
│       ├── event_3_sensor_operating_condition_analysis.md
│       └── event_4_sensor_operating_condition_analysis.md
└── metrot+3+dataset/          # local data; raw CSV should not be committed
    └── Data Description_Metro.pdf
```

`model_data.joblib` and `anomaly_data.joblib` are intermediate research artifacts used during experimentation. They are not required by the Streamlit inference path once `final_model_bundle.joblib` has been created.

## 10. Reproducibility and model artifact notes

- `feature_pipeline.py` is the reusable version of the notebook feature calculations.
- `model_pipeline.py` applies the saved Robust and Autoencoder parameters and persistence rules.
- The model inference function was checked against the original notebook predictions on 34,665 historical test windows: timestamps matched, maximum Robust-score difference was 0.0, maximum Autoencoder-error difference was 0.0, and warning flags were identical.
- Keep the model bundle and the two pipeline files together. If the model is retrained or thresholds change, regenerate `final_model_bundle.joblib` and rerun the feature and inference parity checks.
- Joblib model files are Python/scikit-learn artifacts. They should only be loaded from a trusted source, and compatibility is not guaranteed across arbitrary library versions.

## 11. References

1. UCI Machine Learning Repository, **MetroPT-3 Dataset**. Dataset record and licence: [https://archive.ics.uci.edu/dataset/791/metropt%203%20dataset](https://archive.ics.uci.edu/dataset/791/metropt%203%20dataset). DOI: [10.24432/C5VW3R](https://doi.org/10.24432/C5VW3R).
2. N. Davari, B. Veloso, R. P. Ribeiro, P. M. Pereira, and J. Gama, “Predictive maintenance based on anomaly detection using deep learning for air production unit in the railway industry,” *2021 IEEE 8th International Conference on Data Science and Advanced Analytics (DSAA)*, 2021. DOI: [10.1109/DSAA53316.2021.9564181](https://doi.org/10.1109/DSAA53316.2021.9564181). This paper is relevant background; this project does **not** claim to reproduce its sparse-autoencoder method.

---

## Licensing note

The MetroPT-3 dataset is listed by UCI under **CC BY 4.0**; follow its attribution requirements when sharing the data or derived materials. No separate licence has been specified for this project's application code. Add a project-code licence (for example, MIT) only after deciding what reuse permissions you intend to grant.

## Project status

The four-page Streamlit dashboard and batch raw-CSV inference workflow are implemented. The model is best presented as a **retrospective, dataset-specific anomaly-based condition-monitoring prototype** with explicit false-alarm and generalisation limitations. It should not be presented as a production-ready system or a validated future-failure predictor.
