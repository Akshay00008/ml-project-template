<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 02 — Technical Requirements & Architecture

*Phase 02 · Design — Universal base + domain divergence*

Translate the Use Case Brief into a buildable Technical Requirements Doc. Create CLAUDE.md first — it becomes project memory for every subsequent Claude Code session.

## Steps

> The TRD is the engineering contract. CLAUDE.md is the project memory for every session. Both are created here before any other code. Architectural decisions made casually in Phase 2 become expensive constraints in Phase 7.

**Universal architecture steps**

1. **Create CLAUDE.md — the project memory file** — This is the first file created in the repo. Contains: project purpose and domain type, all data file paths and formats, model names and pinned versions, key coding conventions (naming, imports, file structure), environment setup commands, run commands (test, eval, serve, lint). Claude Code reads this at the start of every session.
   - *Why:* Without CLAUDE.md, every session starts from scratch — 10–15 messages re-establishing context. With it, Claude has full project context instantly.

2. **Design the data pipeline architecture end-to-end** — Map the entire flow: source system → ingestion layer → raw storage → processing/feature layer → model-ready format. For each stage: format, schema, SLA, volume, update cadence, validation checkpoints. Draw this as a diagram (ASCII or Mermaid in the TRD).
   - *Why:* A misunderstood pipeline causes training-serving skew — the silent killer of ML performance where training and serving compute different features from the same raw data.

3. **Write data schema contracts** — For every feature/column: name, type, nullable, valid range, expected distribution. For CV: image format, resolution range, colour space (RGB/BGR), normalisation stats. For Gen AI: document types, max chunk size, required metadata fields. These contracts are enforced by validation code in production.
   - *Why:* Schema drift in production causes silent failures. Contracts catch them at the ingestion boundary before they reach the model.

4. **Design model serving architecture** — Batch (scheduled job, SQL output) vs synchronous REST API (per-request, latency SLA) vs streaming (SSE, WebSocket for Gen AI). Define: latency SLAs (p50/p95/p99), throughput (req/sec at peak), availability (99.9%/99.99%). Document in TRD — this decision is locked here.
   - *Why:* Batch vs real-time is not a Phase 7 decision. It changes everything upstream: feature store design, model size, containerisation, scaling strategy, and infrastructure cost.

5. **Configure experiment tracking before any experiments run** — MLflow (self-hosted, open-source) or Weights & Biases (managed, powerful dashboards) for ML/CV. LangFuse for Gen AI (traces, prompt versions, cost per call, latency per step). Configure, run a dummy experiment, confirm logging works before Phase 4 starts.
   - *Why:* Retrofitting tracking after 20 experiments means those experiments are permanently lost. You will need to reproduce experiment #23 six weeks later.

6. **Scaffold the complete project structure** — Generate: src/ with submodules (data, features, models, api, evals), tests/ mirroring src/, docs/decisions/ (for ADRs), notebooks/ (exploration only — never production code), scripts/, pyproject.toml, pre-commit hooks (ruff, mypy, black), GitHub Actions skeletons (ci.yml for tests, cd.yml for deployment).
   - *Why:* Good structure prevents the "spaghetti notebook goes to production" anti-pattern that causes ~40% of ML production incidents.

7. **Document Architecture Decision Records (ADRs)** — For every non-obvious choice (model family, database, serving framework, cloud service, data format): write a 1-page ADR with context, decision, alternatives considered, consequences. Stored in docs/decisions/. Numbered sequentially: ADR-001-llm-selection.md, ADR-002-vector-store.md.
   - *Why:* "Why did we use Qdrant?" "Why LightGBM not XGBoost?" Without ADRs, this knowledge disappears with the engineer who made the decision.

## Domain Split

#### CLASSICAL ML — Stack Decisions

- **Feature Store Strategy** — Offline store (training batch reads): Parquet on S3, BigQuery, or Feast. Online store (real-time serving): Redis, DynamoDB, or Feast online. Feature freshness SLA must be compatible with serving latency budget.
- **Training Infrastructure** — Small/medium (<10M rows): CPU cluster or local. Large datasets: Spark + distributed (Dask-ML, Ray). AutoML for fast baselining: FLAML, H2O AutoML. Always run a manual baseline alongside AutoML.
- **Serving Pattern** — Real-time: FastAPI + joblib load at startup. Batch: Spark/SQL scheduled job → output table. Embedded: model shipped with application binary. Cost varies 10–100× between these options.
- **Model Registry** — MLflow Model Registry for champion/challenger versioning. Tag every run: dataset_version, feature_version, code_commit. Never retrain without versioning all inputs simultaneously.
- **Key Tools** — sklearn, XGBoost, LightGBM, CatBoost, Optuna, SHAP, Evidently, MLflow, Feast

## Mistakes

- **No CLAUDE.md — repeated context re-entry every session** — Every session Claude Code re-understands the project from scratch, wasting 10–15 messages. Fix: CLAUDE.md is the first file created in the repo. Includes paths, versions, conventions, and run commands.
- **Training vs serving skew [ML/CV]** — Different preprocessing in training vs API causes silent model failures. High training metrics, poor production results. Fix: one sklearn Pipeline or transform config, two entry points. The same code must run in both training and serving.
- **No experiment tracking before experiments start** — Retrofitting MLflow/W&B after 20 experiments means those experiments are permanently lost. Fix: configure and test experiment tracking in Phase 2. Run a dummy experiment to confirm it works. First real experiment is tracked from Day 1 of Phase 4.
- **Batch vs real-time decided in Phase 7** — Switching from batch to real-time in Phase 7 requires redesigning the feature store, API, and infrastructure. Fix: this is a Phase 2 architectural decision. It is in the TRD. It is approved before Phase 3 starts.

## Claude Code

**UNIVERSAL — TRD + PROJECT SCAFFOLD + CLAUDE.md**

```text
# Paste: Use Case Brief, domain type, tech constraints

Generate for domain [ML/CV/GenAI]:

1. TRD — data pipeline (ASCII diagram), model/system architecture,
   serving strategy (batch vs real-time), latency SLAs (p50/p95/p99),
   infra requirements per env (dev/staging/prod), experiment tracking
   setup instructions, cost model (training + inference at scale)

2. PROJECT SCAFFOLD
   src/{data/,features/,models/,api/,evals/}
   tests/ mirroring src/, docs/decisions/, notebooks/, scripts/
   pyproject.toml (all deps pinned), .pre-commit-config.yaml
   Makefile: make test, make eval, make serve, make lint, make format
   .github/workflows/{ci.yml,cd.yml} skeletons

3. CLAUDE.md
   - Project purpose + domain type (first line)
   - All key paths: data/, models/, configs/
   - Pinned model versions and names
   - Coding conventions + preferred import patterns
   - Run commands: test, eval, serve, lint (exact commands)
   - Branch naming and commit format conventions

4. ADRs for each non-obvious architectural choice
5. .env.example with all required vars + descriptions + examples
```

## Deliverables

- [ ] 📋 TRD (approved)
- [ ] 🏗️ Architecture Diagram
- [ ] 📁 Project Scaffold (repo initialised)
- [ ] 📄 CLAUDE.md (first file, committed)
- [ ] 📝 ADRs for key decisions
- [ ] ⚙️ Experiment Tracking (configured + tested)
- [ ] 💰 Cost Model
- [ ] 🟢 ML: Feature Store Design + Freshness SLAs
