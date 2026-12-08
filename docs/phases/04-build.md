<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 04 — Build, Modelling & Experimentation

*Phase 04 · Build — maximum domain divergence*

Log everything. Start with the dumbest baseline. Build complexity only when simpler approaches fail. Register the champion model before Phase 5.

## Steps

> Build in one branch per phase per experiment. Use the eval harness built in Phase 3 to score every experiment — not intuition. The champion model is the one with the best validated metric on the validation set. Never evaluate on the test set during this phase.

**Universal build steps**

1. **Log every experiment from the first one** — Every training run, prompt test, or architecture experiment gets logged: code commit hash, data version, hyperparameters, all metrics, training time, model size. No exceptions. Name experiments descriptively: "lgbm-v1-no-leakage-fix" not "experiment_47".
   - *Why:* The best model is often experiment #12. Without tracking you cannot reproduce it, compare it, or explain it to stakeholders.

2. **Start with the naive baseline — always** — For ML: DummyClassifier first. For CV: pre-trained model with no fine-tuning (zero-shot). For Gen AI: simplest possible prompt with no examples. Score it against the eval harness. This is experiment #1. Every subsequent experiment must beat it or be discarded.
   - *Why:* Starting with complexity means you'll never know if the complexity was necessary. The baseline sets the floor every experiment must beat.

3. **Optimise for business-aligned metrics only** — Use the business metric from Phase 1 as the primary optimisation target. If accuracy alone doesn't capture business value (e.g. false negatives cost 10× more than false positives), build a custom loss or decision threshold. Never optimise for a metric stakeholders can't explain.
   - *Why:* Optimising the wrong metric is the most common way to build a technically impressive model that fails in production.

4. **Register the champion model with all artifacts** — When a model/prompt beats the current best on the validation set, register it immediately: model weights, preprocessing config, feature list, eval scores, experiment metadata, training data version. The champion is what moves to Phase 5 — not "the latest version".
   - *Why:* Without a registered champion, Phase 5 testing is done on an ambiguous target. "Which version did we test?" is a question that should never arise.

## Domain Split

#### CLASSICAL ML — Experiment Ladder

- **Follow the complexity ladder** — Step 1: DummyClassifier baseline. Step 2: LogisticRegression (simple, interpretable). Step 3: RandomForest (captures non-linearities). Step 4: XGBoost/LightGBM (gradient boosting, usually wins tabular). Step 5: LightGBM with Optuna HPO. Move to next step only when the current one plateaus.
- **Build all transforms as sklearn Pipelines** — ColumnTransformer + Pipeline: imputation → encoding → scaling → model. All feature engineering in the pipeline — not in data preprocessing scripts. The pipeline is the artifact: pickle it, version it, serve it. Training and serving run the same object.
- **Cross-validation with StratifiedKFold** — 5-fold StratifiedKFold for validation. TimeSeriesSplit for temporal data. Evaluate on CV mean ± std — not on a single train/val split. Variance across folds tells you how stable the model is.
- **Hyperparameter optimisation with Optuna** — Define the search space for your champion algorithm. Run 100–300 trials with Optuna. Use MedianPruner to terminate bad trials early. Log best params to MLflow. Only tune after the base model beats the baseline — don't tune a bad model.
- **Feature importance + SHAP analysis** — After champion selection: compute SHAP values for all features. Review top 20 features with a domain expert. Flag features that "don't make sense" — they are often data leakage or spurious correlations. Remove and retrain.

## Mistakes

- **Skipping the naive baseline [all domains]** — Teams jump to XGBoost or fine-tuning without establishing a floor. Fix: experiment #1 is always the simplest possible approach. Every subsequent experiment must beat it. This creates discipline and prevents premature complexity.
- **Evaluating on the test set during experimentation [all domains]** — Once the test set is "peeked" at, it can no longer serve as an honest final evaluation. Fix: the test set is touched exactly once — in Phase 6 final evaluation. All experimentation uses the validation set only.
- **Hyperparameter tuning before the model architecture is validated [ML]** — Tuning a fundamentally wrong model is wasted compute. Fix: validate that the model architecture outperforms the baseline before running HPO. Tuning is the last step, not the first.

## Claude Code

**ML — FULL EXPERIMENT RUNNER + MLFLOW LOGGING**

```text
# Share: data paths, target column, metric to optimise, class weights if needed

Build src/models/train.py — complete ML experiment runner:

1. BASELINE EXPERIMENT
   - DummyClassifier(strategy='most_frequent') logged as run_001_dummy_baseline
   - LogisticRegression(max_iter=1000, class_weight='balanced') as run_002_logreg

2. TREE MODEL LADDER
   - RandomForestClassifier (n_estimators=100, class_weight='balanced')
   - XGBClassifier (scale_pos_weight for imbalance, eval_metric='aucpr')
   - LGBMClassifier (is_unbalance=True, metric='average_precision')
   Each: StratifiedKFold(n_splits=5), log CV mean±std for all metrics

3. MLFLOW LOGGING per experiment
   - params: all hyperparameters + data_version + feature_count
   - metrics: accuracy, balanced_accuracy, f1, roc_auc, pr_auc, log_loss
   - artifacts: confusion_matrix.png, feature_importance.png, model.pkl
   - tags: experiment_type, dataset_version, git_commit

4. OPTUNA HPO for LightGBM champion
   - Search space: num_leaves, learning_rate, min_child_samples, subsample
   - n_trials=200, MedianPruner, CV objective
   - Log best params + val score to MLflow

5. SHAP ANALYSIS for champion model
   - TreeExplainer for LightGBM/XGB, compute on val set
   - Summary plot, beeswarm plot → save to docs/
   - Flag features with unexpected importance for domain expert review
```

## Deliverables

- [ ] 📊 Experiment Log (all experiments tracked)
- [ ] 🏆 Champion Model/Prompt Registered
- [ ] 📈 Validation Metrics (val set only, test set untouched)
- [ ] 📋 Experiment Summary Report
- [ ] 🟢 ML: Experiment Ladder Completed (DummyClassifier → LightGBM HPO)
- [ ] 🟢 ML: SHAP Analysis + Domain Expert Review
- [ ] 🟢 ML: sklearn Pipeline Artifact (pickled + versioned)
