<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 03 — Data Preparation, EDA & Validation

*Phase 03 · Data — domain divergence begins here*

Build the foundation your model stands on. Bad data cannot be fixed by a better algorithm. Critical: build the eval harness in THIS phase — not Phase 6.

## Steps

> Critical rule: Build your evaluation harness and golden eval set in this phase — before any modelling. Teams that build eval in Phase 6 produce biased results because they've already seen the data. Evals built here are clean, independent, and trustworthy.

**Universal data steps**

1. **Build and stress-test the ingestion pipeline on full data** — End-to-end: source → raw storage → processed → model-ready. Test on a sample first, then on the full dataset. Measure: total load time, error rate, data completeness, row counts per source. Set up automated daily/weekly pipeline runs before Phase 4 begins.
   - *Why:* A pipeline that "works on my laptop" failing on full data is discovered in Phase 7. Run the full pipeline in Phase 3 — fail fast while changes are cheap.

2. **Define and implement the split strategy — then lock the test set** — Separate train / validation / test sets. The test set is locked immediately after creation — never touched until final Phase 6 evaluation. Prevent leakage: time-series data must split on time (never random). Stratify on the target variable for classification tasks. Document: split ratios, date boundaries, stratification logic.
   - *Why:* Data leakage produces metrics that look great in development and collapse in production. The split strategy is the first line of defense against this.

3. **Write the data validation suite** — Using Pandera, Great Expectations, or custom assertions: validate schema, types, null rates, value ranges, referential integrity. Run validation automatically in the ingestion pipeline. Fail loudly with actionable error messages on violations. Log all violations to a data quality dashboard.
   - *Why:* Silent data quality issues are the hardest production bugs to diagnose. Explicit validation converts them into loud, actionable errors caught at the ingestion boundary.

4. **Build the evaluation harness — the most critical step in this phase** — Create src/evals/eval.py that scores every model/prompt against the locked test set. For ML/CV: load test set → run model → compute all metrics → generate HTML report. For Gen AI: load golden Q&A pairs → run full pipeline → compute RAGAS + LLM-judge + BERTScore → output report. Run it now with a naive baseline — confirm it works before Phase 4 starts.
   - *Why:* Eval built before modelling is honest. Eval built after modelling may have been unconsciously shaped by what the model learned to do well.

5. **Write the data quality and lineage report** — Document: every data source (system, owner, access method, SLA), quality issues found (nulls, outliers, duplicates, inconsistencies), cleaning decisions made (imputation choices, rows removed and why), assumptions made, open questions with owners. This is the permanent audit trail for the dataset version used in this project.
   - *Why:* 6 months later: "where does this feature come from?" Without lineage documentation, nobody knows — including the engineer who built it.

## Domain Split

#### CLASSICAL ML — EDA & Feature Work

- **Full column profiling with ydata-profiling** — Automated EDA report: distribution per column, missing rate heatmap sorted by null%, correlation matrix, duplicate rows, constant features. Flag: columns >30% null, near-zero variance, high cardinality categoricals (>1000 uniques).
- **Target variable deep analysis** — Class distribution histogram. Imbalance ratio — if majority:minority >5:1, plan SMOTE, undersampling, or class_weight='balanced'. Regression: distribution shape, outlier counts, skewness test (log transform if highly skewed).
- **Leakage scan — treat as critical** — Spearman correlation of every feature vs target. Features with |corr| >0.95: investigate for temporal leakage, post-event features, business IDs that encode the outcome. One leaked feature invalidates the entire model.
- **Temporal drift analysis** — Plot feature distributions per quarter/month. Features that drift over time are the first to cause model decay in production. Flag them and plan monitoring cadence for each flagged feature.
- **Feature engineering baseline** — Date decomposition (year/month/DOW/is_weekend/is_holiday), interaction terms for known business relationships, rolling aggregation windows (7d/30d/90d). All transformations go into the sklearn Pipeline — never standalone scripts.

## Mistakes

- **Building eval set AFTER modelling [all domains]** — You've unconsciously built toward the eval data. Results look better than reality will be. Fix: eval set is built and locked in Phase 3. It is never modified or expanded after this point.
- **Random split on time-series data [ML]** — Future data leaks into the training set. Model appears to predict the future — it's actually memorising the past. Fix: always split on the time axis. Train before date X, validate X→Y, test Y→now. Visualise the split boundaries explicitly.
- **Not scanning for feature leakage [ML]** — A post-event feature (e.g. claim_status before claim filed): 99% training accuracy → 60% production accuracy. Team celebrates in Phase 4, fails in production. Fix: systematic leakage scan is a required step in the EDA pipeline, not optional.

## Claude Code

**ML — EDA + LEAKAGE SCAN + VALIDATION + SPLIT**

```text
# Share: data schema, sample CSV/parquet, target column, date column if any

1. EDA NOTEBOOK (notebooks/01_eda.ipynb)
   - ydata-profiling report → profile.to_file("docs/eda_report.html")
   - Missing value heatmap sorted by null%
   - Target distribution + class balance + imbalance ratio
   - Correlation heatmap (top 30 features by variance)
   - Outlier detection: IQR + Z-score per numeric column
   - Time-series: monthly distribution plots if date column present

2. LEAKAGE SCANNER (src/data/leakage_scan.py)
   - Spearman correlation vs target for all features
   - Flag |corr| > 0.9 with explanation and risk level (HIGH/MEDIUM)
   - Point-in-time check: flag columns that could encode future events
   - Output: data/leakage_scan_report.json

3. VALIDATION SUITE (src/data/validation.py using Pandera)
   - Schema: type, nullable, value range checks from EDA findings
   - run_validation(df) → logs violations, raises on critical ones
   - Integrate into ingestion pipeline automatically

4. SPLIT SCRIPT (src/data/split.py)
   - Auto-detect: temporal split if date column, else stratified
   - Output: data/processed/{train,val,test}.parquet
   - Log: class distribution per split, date ranges, row counts
   - Save split metadata to data/split_metadata.json

5. DATA QUALITY REPORT (docs/data_quality_report.md)
   Issues found, cleaning decisions made, assumptions, open questions
```

## Deliverables

- [ ] 🔄 Ingestion Pipeline (full-data tested)
- [ ] ✂️ Train/Val/Test Split (test set LOCKED)
- [ ] 🛡️ Data Validation Suite (running in pipeline)
- [ ] 📊 Data Quality & Lineage Report
- [ ] 🧪 Eval Harness (built, baseline run confirmed)
- [ ] 🟢 ML: EDA Report HTML
- [ ] 🟢 ML: Leakage Scan (results documented)
- [ ] 🟢 ML: Feature Engineering Baseline in Pipeline
