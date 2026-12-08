<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 07 — Deployment & Rollout

*Phase 07 · Production — careful, incremental rollout*

Package, containerise, CI/CD pipeline, canary rollout 5%→25%→100%. Every deployment has a documented rollback procedure — before traffic starts, not after something breaks.

## Steps

> The eval gate in CI is non-negotiable. Any commit that degrades model performance below threshold must not merge. This is automated — not a manual check. Human approval is only for the final canary promotion to 100%.

**Universal deployment steps**

1. **Build the FastAPI service with /predict /health /metrics endpoints** — /predict: accept input, validate with Pydantic, run inference, return structured output. /health: liveness + readiness probes (check model loaded, DB connected). /metrics: Prometheus-compatible metrics (latency histograms, request counts, error rates). Structured JSON logging with correlation IDs for every request.
   - *Why:* Structured logging with correlation IDs makes debugging production incidents possible. /health and /metrics endpoints are required by Kubernetes and load balancers.

2. **Multi-stage Dockerfile — minimal, secure, reproducible** — Stage 1: builder (installs dependencies). Stage 2: production (copies only what's needed, non-root user). Pin base image digest (not just tag). Run as non-root user. Set resource limits. Security scan with Trivy or Snyk before pushing.
   - *Why:* A container that runs as root is a security risk. Unpinned base images cause silent base image updates that change production behaviour.

3. **CI pipeline: lint → typecheck → unit tests → integration test → eval gate → build → push** — GitHub Actions or equivalent. Every PR triggers: ruff lint, mypy type check, pytest unit tests (must pass), integration test (must pass), eval harness run (must meet metric thresholds from Phase 1), Docker build + push to registry, security scan. All steps must pass — no merging on failures.
   - *Why:* The eval gate in CI ensures that no code regression degrades model performance without detection. It is the automated quality control for the entire system.

4. **Deploy to staging — test before any production traffic** — Deploy to a production-equivalent staging environment. Run smoke tests, integration tests, and a small-scale load test. Get explicit stakeholder sign-off on staging before any production traffic. Staging must be as close to production as possible — same hardware tier, same data sources, same monitoring.
   - *Why:* Differences between staging and production are always where the surprises live. The closer staging is to production, the fewer surprises.

5. **Canary rollout: 5% → 25% → 100%** — Route 5% of traffic to the new model, 95% to the old. Monitor for 24 hours: error rate, latency, business metrics. If healthy: promote to 25%, hold 24 hours. If healthy: promote to 100%. Auto-rollback trigger: if error rate >1% or p99 latency 2× baseline at any stage.
   - *Why:* A bug that affects 5% of traffic for 24 hours is recoverable. A bug that affects 100% of traffic after a big-bang deployment causes a major incident.

6. **Document and test the rollback procedure before traffic starts** — Write the exact rollback steps: how to route 100% traffic back to the previous model version, how long it takes, who executes it, what the trigger criteria are. Execute a dry-run rollback in staging before promoting to production. Never deploy without a tested rollback plan.
   - *Why:* "We don't have a rollback plan" is not a valid answer when an incident occurs at 2am. The rollback plan must exist before the canary starts.

## Domain Split

#### CLASSICAL ML — Deployment Pattern

- **Model artifact serving** — Load joblib/pickle sklearn Pipeline at API startup. Cache the loaded model in memory — do not reload per request. Validate artifact hash at startup to detect corruption. Include sklearn Pipeline version in Pydantic response schema.
- **Batch pipeline deployment** — If batch: deploy as a scheduled Airflow/Prefect job. Output predictions to a database table or object store. Include run metadata: model_version, data_version, record_count, run_duration, error_count.
- **Feature parity enforcement** — The exact same sklearn Pipeline that ran in training must run in serving. Deploy the pickled Pipeline object — not the extracted model weights. This guarantees preprocessing is identical in both contexts.
- **Auto-rollback on metric degradation** — Monitor: prediction distribution shift (PSI >0.2), F1 drop on incoming labelled data, error rate spike. Configure automated rollback trigger if any metric degrades by >15% within 48 hours of deployment.

## Mistakes

- **No eval gate in CI** — Code changes can silently break the model. Unit tests pass but performance degrades. Fix: eval harness runs in CI on every PR. If metrics fall below Phase 1 thresholds, the build fails. No exceptions.
- **Big-bang deployment to 100% traffic** — A bug at 100% affects all users simultaneously. Recovery time is maximum. Fix: always canary. 5% for 24h → 25% for 24h → 100%. Auto-rollback if error rate or latency spikes beyond threshold at any stage.
- **No rollback plan before deployment** — "We'll figure out rollback if something goes wrong" — at 2am during an incident, you will not figure it out quickly. Fix: rollback procedure is written, tested in staging, and linked from the deployment runbook before the canary starts.

## Claude Code

**UNIVERSAL — FASTAPI SERVICE + CI/CD PIPELINE WITH EVAL GATE**

```text
# Share: domain type, model artifact path, TRD latency SLAs, metric thresholds

Generate production deployment package:

1. FASTAPI SERVICE (src/api/main.py)
   - POST /predict: Pydantic input schema, validate → run inference → return
   - GET /health: {"status": "healthy", "model_version": "...", "model_loaded": true}
   - GET /metrics: Prometheus metrics endpoint
   - Structured logging: correlation_id, input_hash, latency_ms, model_version
   - Error handlers: validation errors (422), inference errors (500) with context

2. DOCKERFILE (multi-stage)
   - Stage 1 (builder): install deps from pyproject.toml
   - Stage 2 (production): copy app only, non-root user (uid 1000)
   - HEALTHCHECK CMD curl /health
   - Labels: git_commit, build_date, model_version

3. CI PIPELINE (.github/workflows/ci.yml)
   jobs:
     quality:
       - ruff check src/ tests/
       - mypy src/ --strict
       - pytest tests/unit/ --cov=src --cov-fail-under=80
       - pytest tests/test_integration.py
     eval_gate:
       - python src/evals/eval.py --set test
       - assert all metrics >= thresholds (fail build if not)
     build:
       - docker build + trivy security scan
       - docker push to registry (on main only)

4. CD PIPELINE (.github/workflows/cd.yml)
   - Deploy to staging → run smoke tests → await approval
   - Canary 5%: deploy + monitor 24h auto-rollback trigger
   - Canary 25%: promote + monitor + manual approval to 100%

5. KUBERNETES MANIFESTS (infra/k8s/)
   - Deployment, Service, HPA, PodDisruptionBudget
   - Resource requests/limits from TRD
   - Liveness and readiness probes configured
```

## Deliverables

- [ ] 🌐 FastAPI Service (all endpoints tested)
- [ ] 🐳 Dockerfile (multi-stage, non-root, scanned)
- [ ] ⚙️ CI Pipeline (eval gate included)
- [ ] 🔄 CD Pipeline (canary rollout configured)
- [ ] 📋 Rollback Procedure (tested in staging)
- [ ] 🚀 Staging Deployment (validated)
- [ ] 🟢 ML: sklearn Pipeline artifact in production
