<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 06 — Final Evaluation & Production Gate

*Phase 06 · Evaluation ★ — the gate before production*

Evaluate the champion on the locked test set exactly once. Every metric below documents whether the system meets the bar defined in Phase 1. Failing here means back to Phase 4 — not a deployment waiver.

## Steps

> One-time rule: The test set is evaluated exactly once in this phase. If results don't meet the bar, return to Phase 4 — you do not get to adjust the test set, cherry-pick a better model, or lower the threshold retroactively. Any of those actions invalidate the evaluation.

**Evaluation process steps**

1. **Run the evaluation harness on the locked test set** — Use src/evals/eval.py built in Phase 3. Load the registered champion from Phase 4. Run against test set. Compute all metrics — automated and human. Do not modify the eval code for this run. Log everything: code commit, data version, model version, timestamp, all metric values.
   - *Why:* Reproducibility matters. If you need to re-run this evaluation 6 months later, you must get the same numbers from the same inputs.

2. **Compare against Phase 1 thresholds** — For each metric: actual score vs threshold from Phase 1 Use Case Brief. Create a table: metric, threshold, actual, status (Pass/Fail). Every threshold must Pass. One Fail = return to Phase 4 with a diagnosis of why it failed.
   - *Why:* Thresholds were defined before data was seen. They represent real business requirements. They cannot be negotiated retroactively based on what the model achieved.

3. **Conduct human evaluation sessions** — Domain experts review a random sample of model outputs: 50–200 records for ML/CV, 100–300 outputs for Gen AI. Use Label Studio or Argilla for structured review. Score: correctness, quality, business appropriateness. Compute inter-annotator agreement among reviewers.
   - *Why:* Automated metrics can pass while human reviewers find the outputs unusable. Both must pass for production sign-off.

4. **Business impact validation** — Run the model on a retrospective dataset (real historical data with known outcomes). Simulate the business impact: how many additional cases would have been caught? What is the false positive cost? What is the net ROI? Present to the business owner for validation.
   - *Why:* Proving business impact with real historical data is far more compelling than abstract metrics. It also reveals whether the Phase 1 KPIs were realistic.

5. **Final go/no-go for production** — All automated metrics: Pass. Human evaluation scores: Pass. Business impact validated. Model Card reviewed. Testing sign-off from Phase 5 confirmed. Stakeholder sign-off collected. Deploy to staging first — not directly to production. Document the decision with names and date.
   - *Why:* The final go/no-go with named approvers creates accountability. If a production incident occurs, the accountability trail exists.

## Metric Tables


**🤖 Automated Metrics**

- **Accuracy / Balanced Accuracy** — Overall fraction correct. Use Balanced Accuracy for imbalanced datasets — weights each class equally. *Target: set from Phase 1 baseline. Balanced Accuracy >0.75 for imbalanced tasks.*
- **Precision / Recall / F1** — Precision: of all positive predictions, how many are right. Recall: of all actual positives, how many found. F1: harmonic mean. Choose threshold from business cost model (FP vs FN cost ratio). *Target: F1 ≥ threshold agreed in Phase 1. For high-FN-cost tasks: Recall prioritised.*
- **ROC-AUC / PR-AUC** — ROC-AUC: discrimination ability across all thresholds. PR-AUC: better for imbalanced datasets — measures precision-recall trade-off. *ROC-AUC ≥0.80 (general). PR-AUC ≥0.75 for imbalanced (<10% positive rate).*
- **RMSE / MAE / MAPE (regression)** — RMSE: penalises large errors more. MAE: robust to outliers. MAPE: interpretable as % error (avoid when true values near zero). *Target: set from Phase 1 business impact analysis. Must beat rule-based baseline.*
- **Calibration (ECE)** — Expected Calibration Error: when model predicts 70% probability, does it actually be right 70% of the time? Critical for high-stakes decisions. *ECE <0.05 for production confidence scores. Measure with reliability diagram.*
- **Fairness — Fairlearn group delta** — Compare accuracy, FPR, FNR across protected groups (age, gender, geography). Disparate impact ratio: minority performance ÷ majority performance. *Group delta <5%. Disparate impact ratio 0.8–1.2. Critical for regulated industries.*
- **Inference Latency (p50/p95/p99)** — End-to-end prediction latency including feature computation and model call. Measured on production-equivalent hardware under realistic load. *Must meet SLAs from Phase 2 TRD. p99 is the binding constraint for API SLAs.*

**👤 Human Review Metrics**

- **Business Impact Validation** — Retrospective simulation on historical data. Business owner confirms the model achieves the Phase 1 KPI in a realistic scenario. Quantify: additional cases caught, FP operational cost, net ROI. *Expert agreement ≥90%. Business owner sign-off required.*
- **SHAP Explanation Plausibility** — Domain experts rate the plausibility of SHAP explanations. "Does the most important feature making sense for this prediction?" Scored 1–5. *Average plausibility ≥4/5. Any systematic "doesn't make sense" finding → investigate leakage.*
- **Failure Case Review** — Review all failure categories (false positives, false negatives) with domain experts. Classify failure root causes: data quality, distribution shift, label error, model limitation. *All failure categories documented. No undocumented failure mode.*
- **Bias Audit Sign-off** — Fairlearn report reviewed by a subject matter expert and a compliance representative. Sign-off that disparate impact is acceptable or mitigation plan is in place. *Named sign-off from compliance/legal required if system makes decisions affecting individuals.*

## Production Gate

> Production gate checklist: All items below must be checked before deployment to production. Any unchecked item requires written justification and named approval from the business owner and technical lead.

**Universal gate — all domains**

- [ ] All automated metrics meet or exceed Phase 1 thresholds on the locked test set
- [ ] Human evaluation completed with ≥100 samples reviewed by domain experts
- [ ] Business impact validated on retrospective historical data
- [ ] Phase 5 test suite passing (unit, integration, load, safety)
- [ ] Model Card written and reviewed by business owner and compliance
- [ ] Staging deployment tested — not deploying directly to production

**ML-specific gate**

- [ ] Fairlearn bias audit: group delta <5%, disparate impact 0.8–1.2 for all protected groups
- [ ] Calibration check: ECE <0.05 if model outputs probability scores

## Claude Code

**ML — COMPREHENSIVE EVAL HARNESS + FAIRNESS REPORT**

```text
# Share: champion model path, test set path, target metric thresholds, protected group columns

Build src/evals/final_eval.py — complete ML evaluation:

1. LOAD champion model artifact from MLflow registry
   LOAD test set (data/processed/test.parquet) — locked, never modified

2. COMPUTE ALL METRICS
   - Classification: accuracy, balanced_accuracy, f1 (macro/weighted),
     roc_auc, pr_auc, log_loss, confusion_matrix
   - Calibration: calibration_curve, ECE (Expected Calibration Error)
   - Per-threshold analysis: precision/recall at 0.1 increments

3. FAIRLEARN BIAS AUDIT
   - MetricFrame for: accuracy, false_positive_rate, false_negative_rate
   - Protected groups from config: ['age_bucket', 'region', 'gender']
   - Compute: group_min, group_max, group_delta, disparate_impact_ratio
   - Flag any group_delta > 0.05

4. GENERATE EVALUATION REPORT (docs/evaluation_report.html)
   - Metrics table: metric | threshold | actual | status (Pass/Fail/Warn)
   - Confusion matrix heatmap
   - ROC and PR curves
   - Calibration diagram (reliability plot)
   - Fairlearn group metrics bar chart
   - Business impact simulation results

5. GATE CHECK OUTPUT
   - True/False for each gate criterion
   - Overall: PASS or FAIL with failing criteria listed
```

## Deliverables

- [ ] 📊 Evaluation Report HTML (all metrics)
- [ ] 📋 Gate Checklist (all items checked)
- [ ] 👤 Human Evaluation Results
- [ ] 💼 Business Impact Validation
- [ ] ✅ Production Go/No-Go (named sign-off)
- [ ] 🟢 ML: Fairlearn Bias Report
- [ ] 🟢 ML: Calibration Report (ECE)
