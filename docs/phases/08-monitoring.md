<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 08 — Monitoring, Drift Detection & Retraining

*Phase 08 · Operations — ongoing, never-ending*

Production is the beginning, not the end. Data drifts, user behaviour changes, models decay. This phase never ends — it becomes the operational heartbeat of the system.

## Steps

> Critical rule: Never auto-deploy a retrained model. All retraining triggers generate a candidate model that goes through the Phase 4→5→6→7 pipeline again. Human approval is always required before a retrained model touches production traffic.

**Universal monitoring steps**

1. **System health dashboard — Grafana + Prometheus** — Monitor continuously: API latency (p50/p95/p99), request volume, error rate (4xx and 5xx), CPU/GPU/memory utilisation, prediction throughput. Alert on: p99 latency 2× baseline, error rate >1%, prediction volume drops >20% (may indicate upstream data issue).
   - *Why:* System health issues look like model issues. Diagnosing the right problem requires infrastructure metrics alongside model metrics.

2. **Input drift detection — weekly automated run** — Compare incoming production data distribution to training data distribution. PSI (Population Stability Index) for categorical features. KS-test or Jensen-Shannon divergence for numeric features. Run weekly with Evidently or custom scripts. Alert when PSI >0.2 or distribution shift detected.
   - *Why:* Input drift is the most common cause of gradual model decay. It is always detectable before performance degradation if you measure it.

3. **Output performance tracking with ground truth feedback** — As ground truth labels become available (e.g. the outcome occurs), compute performance metrics on the production population. Track: weekly rolling F1/AUC for ML, mAP for CV, or LLM-as-Judge score for Gen AI. Set retraining triggers when performance drops below threshold.
   - *Why:* This is the only true measure of production performance. Proxy metrics (distribution checks) are early warning — this is ground truth.

4. **User feedback loop — collect and analyse** — Embed feedback mechanism: thumbs up/down (Gen AI), analyst corrections (ML), annotation corrections (CV). Log feedback with: model version, prediction, feedback, timestamp, user context. Analyse weekly: feedback rate, feedback type distribution, feedback per model version. Feedback is the richest signal for improvement.
   - *Why:* Users see failure modes that automated metrics don't. Structured feedback collection turns user complaints into training data and product improvements.

5. **Monthly model health review** — Monthly cadence: present all monitoring metrics to stakeholders. Include: performance trend over the month, top failure categories from feedback, drift summary, cost trends, any incidents and their root causes. This is the governance rhythm for the production model.
   - *Why:* Models decay gradually. A monthly review catches slow degradation before it becomes an incident.

6. **Define and enforce retraining trigger criteria** — Document the criteria that trigger a retraining cycle: performance drop below threshold (e.g. F1 drops 5% absolute from baseline), PSI >0.25 for >2 weeks, user feedback thumbs-down rate >15%, business-requested update. When triggered: create a new Phase 4 ticket. Never auto-deploy.
   - *Why:* Retraining without defined criteria is reactive. Criteria defined here mean retraining happens at the right time — before users complain loudly.

## Domain Split

#### CLASSICAL ML — Drift & Performance

- **PSI + KS-test weekly via Evidently** — Evidently DataDriftReport: PSI per feature, KS-test for numeric distributions. Auto-generate HTML report weekly. Store in object store with date partitioning. Dashboard shows drift trend over time.
- **Prediction distribution monitoring** — Track: prediction score distribution (should be similar to validation set distribution). Sudden shift in class distribution → upstream data change or bug. Score histogram daily, alert on KL-divergence >0.1.
- **Ground truth feedback loop** — When outcomes are known (e.g. claim was actually fraud): compute actual F1/AUC on labelled production data. Plot performance over time. Retraining trigger: F1 drops >5% absolute from Phase 6 evaluation benchmark.

## Alert Thresholds

**Alert thresholds by signal and domain**

| Signal | Classical ML | Action |
|---|---|---|
| Performance drop vs Phase 6 baseline | F1 drop >5% absolute on labelled production data | PagerDuty alert → investigate root cause → consider retraining |
| Input drift distribution shift | PSI >0.2 for any key feature, KS-test p <0.01 | Slack alert → data team + ML team notified → investigate |
| System health infrastructure | p99 latency >2× baseline OR error rate >1% OR memory >90% | PagerDuty → on-call engineer |
| User feedback explicit signals | Analyst correction rate >10% of reviewed predictions | Weekly review ticket → Product + ML team discussion |
| Cost anomaly operational cost | Batch job runtime 2× baseline, unexpected data volume spike | Slack alert → investigate potential abuse or data issue |

> Retraining rule: Any alert that persists for >2 weeks without resolution, or any performance drop exceeding thresholds, initiates a formal retraining review. The review creates a new Phase 4 ticket. The retrained model goes through Phases 4→5→6→7 in full. There are no shortcuts. There is no auto-deployment.

## Claude Code

**UNIVERSAL — MONITORING MODULE + ALERTING + HEALTH REPORT**

```text
# Share: domain type, key metrics to monitor, alert thresholds, team channels

Build src/monitoring/monitor.py — full monitoring module:

1. DRIFT DETECTOR (src/monitoring/drift.py)
   - Load training reference data distribution from data/processed/train.parquet
   - PSI computation for categorical + KS-test for numeric features
   - Save weekly drift report to monitoring/reports/YYYY-MM-DD_drift.html
   - Return: drift_detected bool, drifted_features list, max_psi float

2. PERFORMANCE TRACKER (src/monitoring/performance.py)
   - Ingest labelled production data as it arrives (or daily batch)
   - Compute rolling 7-day metrics vs Phase 6 baseline
   - Compare to retraining thresholds from configs/monitoring.yaml
   - Return: metrics_dict, alerts_triggered list

3. ALERT DISPATCHER (src/monitoring/alerts.py)
   - PagerDuty: p99 latency > 2x baseline, error rate > 1%
   - Slack #ml-alerts: drift detected, performance drop, feedback spike
   - Weekly digest email: all metrics, trend charts, open alerts

4. GRAFANA DASHBOARD DEFINITION (infra/grafana/dashboard.json)
   - System: latency histogram, error rate, request volume
   - ML: prediction score distribution, performance rolling metrics
   - Data: drift scores per feature, input volume trend
   - Cost: tokens/day (GenAI) or infra cost trend (all)

5. HEALTH REPORT GENERATOR (src/monitoring/health_report.py)
   - Monthly automated report: all metrics, trends, incidents, drift summary
   - Export as HTML + send to stakeholders
   - Flag: metrics at risk (approaching threshold), metrics healthy
```

## Deliverables

- [ ] 📊 Grafana Dashboard (live, shared with team)
- [ ] 🔔 Alert Rules (tested, channels configured)
- [ ] 📋 Monitoring Runbook (what to do per alert)
- [ ] 📅 Monthly Health Report (first one generated)
- [ ] 📝 Retraining Trigger Criteria (documented)
- [ ] 🟢 ML: Evidently Drift Dashboard + PSI Tracking
