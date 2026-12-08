<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 01 — Use Case Definition & Scoping

*Phase 01 · Discovery — Universal for all domains*

Before a single line of code: define the problem, align stakeholders, validate data, and get a signed Go/No-Go. Every hour here saves 40 hours in Phase 4.

## Steps

> This phase prevents the most expensive mistake in AI/ML: building the wrong thing. The output is a signed Use Case Brief — the project contract between team and stakeholders.

**Universal steps — all domains follow these exactly**

1. **Write the problem statement** — One clear paragraph: the pain being solved, who experiences it, what happens today without AI, what success looks like. No technical language. Must be readable by a business stakeholder.
   - *Why:* A vague problem statement causes scope creep and misaligned success metrics. Precise language forces real alignment before work begins.

2. **Map all stakeholders and their goals** — Sponsor (budget), business owner (success definition), data owners (access control), end-users (daily use), compliance/legal (constraints), ops/infra (runs it in prod). Document what each cares about and what each can block.
   - *Why:* Discovering a compliance blocker in Phase 6 has killed real projects. Find all blockers now — stakeholder mapping is cheap insurance.

3. **Define 3-tier success metrics** — Business KPI (e.g. "reduce churn by 15%") → Product metric (e.g. "90% of flagged accounts reviewed by analyst") → Technical metric (e.g. "F1 ≥ 0.82 on holdout"). All three must trace to each other. Document together, get stakeholder agreement on all three.
   - *Why:* Technical metrics that don't trace back to a business KPI are theatre. Teams optimise the wrong thing and don't discover it until launch.

4. **Audit data availability — with the actual data owner present** — For each source: confirm access is granted (not assumed), document volume and date range, flag PII/GDPR exposure, note freshness cadence. Pull a sample on the call. If you cannot pull a sample, you do not have the data yet.
   - *Why:* "We assumed we had the data" is a top-3 project killer. Run this audit before any Go/No-Go — in the presence of the data owner.

5. **Determine AI approach and Build vs Buy** — Classic ML (tabular, interpretability needed) vs CV (image/video) vs Gen AI (language, unstructured). Then: custom model vs fine-tuned vs prompt-only vs managed API vs no-AI rule-based. Document the decision as an ADR with rationale and alternatives considered.
   - *Why:* Choosing Gen AI for a problem a simple classifier solves wastes months and money. The simplest solution that meets the bar wins.

6. **Write the explicit Out-of-Scope list** — List every adjacent use case, edge case, future phase, and discussed-but-not-included functionality. Read it aloud at the sign-off meeting. Get written acknowledgment from every stakeholder.
   - *Why:* Scope creep causes 60%+ of project delays. An explicit exclusion list with written acknowledgment is the only reliable defense.

7. **Build the risk register** — Identify risks: data (availability, quality, drift), technical (novel architecture, SLA feasibility), ethical (bias, fairness, explainability), regulatory (GDPR, HIPAA, EU AI Act). Rate impact × likelihood. Assign owner and mitigation per high-risk item.
   - *Why:* Risks documented in Phase 1 can be mitigated. Risks discovered in Phase 7 abort launches.

8. **Formal Go/No-Go decision — written sign-off required** — Present Use Case Brief to stakeholders. Hard No-Go criteria: data unavailable, no clear success metric, unresolvable compliance issue, no business champion, infeasible timeline. Document decision and conditions for re-evaluation.
   - *Why:* Skipping sign-off means goalposts will move. Written decisions create accountability — "we agreed" stops being arguable months later.

## Domain Split

> All 8 universal steps apply. Domain-specific items below are additional questions and constraints to address per problem type. Add them as a "Domain-Specific Considerations" section in the Use Case Brief.

#### CLASSICAL ML

- **Define the target variable exactly** — Binary classification, multi-class, regression, multi-label, ordinal, ranking, or clustering? What column or derivation is predicted? Who owns the label definition long-term?
- **Establish a non-ML baseline first** — What is current rule-based or human performance? What does DummyClassifier score? ML must beat both. Without a baseline you cannot claim improvement.
- **Batch vs real-time scoring decision** — Batch (overnight, scheduled) vs online (API, sub-100ms). This determines the entire serving architecture — decide now, not in Phase 7.
- **Explainability requirement** — Does regulation or business require explanation per decision? (GDPR Art. 22, credit scoring). Constrains model choice to interpretable or explainable-by-design architectures.
- **Label quality and volume** — Human, system, or derived labels? How noisy? How many labelled rows? Is active labelling budget available if more data is needed?

## Mistakes

**Most common Phase 01 mistakes**

- **Skipping the non-ML baseline [ML]** — Teams build complex models without knowing if a rule-based system already solves 80% of the problem. Fix: always document current performance before Phase 1 sign-off. Your model must beat the baseline to justify its existence.
- **Assuming data exists without confirming access** — "The data is in the warehouse" — then legal blocks access for 3 months. Fix: sit with the data owner and pull a sample before Go/No-Go. If you cannot pull a sample, you do not have the data.
- **No explicit out-of-scope list** — Every stakeholder adds "one small thing" until scope doubles. Fix: write the out-of-scope list, read it aloud at the sign-off meeting, get written acknowledgment from every stakeholder present.
- **Missing compliance reviewer until Phase 6** — GDPR, HIPAA, EU AI Act blockers discovered late mean complete redesign. Fix: include legal/compliance at Go/No-Go. Discuss data handling, explainability, and decision accountability in that meeting.

## Claude Code

**UNIVERSAL — PARSE PRD/BRD → USE CASE BRIEF**

```text
# Paste PRD, BRD, or stakeholder email below

Read the documents and produce a complete Use Case Brief:

PROBLEM STATEMENT — one paragraph, business language only
DOMAIN — Classical ML / Computer Vision / Gen AI + sub-type
THREE-TIER METRICS — Business KPI → Product metric → Technical metric
DATA AUDIT — source, volume, access status, PII, freshness per dataset
APPROACH — build vs buy + architecture recommendation + rationale
RISK REGISTER — top 5 risks, impact x likelihood (H/M/L), owner, mitigation
OUT OF SCOPE — explicit exclusions with justification
GO/NO-GO CHECKLIST — 10 criteria each: Pass / Fail / Unknown + note

Flag any critical domain-specific concerns (labelling budget, token cost, compliance).
```

**ML — BASELINE BENCHMARK ANALYSIS**

```text
# Provide: sample data (CSV/parquet), current rule logic, business context

Analyse this ML use case and produce a baseline benchmarking report:
1. NAIVE BASELINES: DummyClassifier (most_frequent, stratified, uniform) on sample data
2. CURRENT SYSTEM: score provided rule-based logic on same data
3. MINIMUM VIABLE TARGET: minimum F1/AUC representing meaningful improvement
4. DATA VIABILITY: sample size, class balance, feature richness assessment
5. RECOMMENDATION: is ML justified? What approach is most promising?
Output: docs/baseline_analysis.md + data/baseline_scores.json
```

## Deliverables

**Required before moving to Phase 02**

- [ ] 📄 Use Case Brief (signed)
- [ ] 👥 Stakeholder Map
- [ ] 📊 3-Tier Success Metrics
- [ ] 🗃️ Data Availability Matrix
- [ ] ⚖️ Risk Register
- [ ] 🚫 Out-of-Scope List
- [ ] ✅ Go/No-Go Sign-off (written)
- [ ] 🟢 ML: Non-ML Baseline Scores
- [ ] 🟢 ML: Target Label Definition
