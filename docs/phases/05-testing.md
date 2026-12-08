<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 05 — Testing, Bias Audit & Sign-off

*Phase 05 · QA — safety, reliability, edge cases*

Validate that the champion model is safe, fair, robust, and production-ready. Every test written here prevents a production incident. No test coverage = no deployment.

## Steps

> Testing here is not about finding bugs in code — it's about validating that the system is safe to deploy. Edge cases, bias audits, security tests, and load tests must all pass before Phase 6 evaluation. A model that passes all metrics but fails safety testing does not get deployed.

**Universal testing steps**

1. **Unit tests — ≥80% coverage on src/ modules** — Using pytest: test every data transformation, every feature engineering function, every preprocessing step. Mock external dependencies. Test edge cases: empty inputs, single-row inputs, all-null columns, extreme values. Run with pytest-cov, enforce 80% coverage as a CI gate.
   - *Why:* Untested preprocessing code causes silent failures in production that look like model degradation but are actually data bugs.

2. **Integration test — full pipeline end-to-end** — One integration test: raw input data → all preprocessing → model/pipeline → prediction output. Assert: output shape, output type, output value range, output latency. Use a fixed sample of 100 test records. This test runs in CI on every commit.
   - *Why:* Unit tests pass individually but the integrated pipeline fails — this is more common than most teams expect. Integration tests catch the gaps.

3. **Edge case and boundary condition testing** — Identify and test: missing or all-null inputs, single-class inputs, inputs outside training distribution, unicode and special character inputs (Gen AI), very small and very large inputs, concurrent requests. Document what the model does in each case — does it fail gracefully or silently?
   - *Why:* Edge cases that aren't tested become production incidents. "I didn't think anyone would send that input" is never a valid explanation after an incident.

4. **Load test — validate SLAs under production traffic** — Using Locust or k6: ramp from 10 to 200 concurrent users. Measure: p50/p95/p99 latency, error rate, memory usage, CPU usage. Validate against the SLAs defined in Phase 2 TRD. Load test must pass before sign-off — not after deployment.
   - *Why:* A model that meets latency SLAs under test load but fails at 100 concurrent requests is not production-ready, regardless of accuracy.

5. **Write the Model Card** — Document: model purpose and intended use, training data description and date range, evaluation methodology and results, known limitations, bias audit results, fairness analysis, recommended use context, out-of-scope uses, contact for questions. Required for governance sign-off.
   - *Why:* The Model Card is the accountability document. If the model causes harm, the Model Card shows whether its limitations were disclosed.

6. **Formal testing sign-off** — All test suites must pass. Technical lead, business owner, and compliance review the test results. Documented sign-off required. Open critical issues block Phase 6. Document: what was tested, what passed, what failed (with mitigation), what was waived (with justification).
   - *Why:* Undocumented waivers become undisclosed risks. Every waiver must be documented, justified, and approved by name.

## Domain Split

#### CLASSICAL ML — Fairness & Safety Tests

- **Fairlearn bias audit** — Compute performance per protected group (age, gender, race, geography). Compare: accuracy, false positive rate, false negative rate across groups. Use Fairlearn MetricFrame. Target: group performance delta <5%. Disparate impact ratio within 0.8–1.2 range.
- **SHAP explainability review** — Present top-20 SHAP features to a domain expert who did not build the model. Ask: "Does this make sense?" Any feature ranked highly that doesn't make business sense → investigate for leakage or spurious correlation.
- **Stress test — distribution shift** — Test model on: data from only the last 30 days (temporal shift), data from a new geographic region not in training, data with 20% of features missing. Document performance degradation per scenario — this informs monitoring thresholds in Phase 8.
- **Unseen category handling** — Test with unseen categorical values (new product codes, new customer types). Model must handle these gracefully — not crash, not silently produce wrong predictions. Unknown categories → use most-frequent imputation or explicit "unknown" bin.

## Mistakes

- **Skipping load testing before production [all domains]** — The model works perfectly at 1 request/sec. At 50 concurrent requests it times out. Discovered on launch day. Fix: load test is a Phase 5 requirement, not a Phase 7 nice-to-have. Validate the SLA from the TRD under realistic load.
- **No bias audit before deployment [ML]** — Model performs well on average but systematically disadvantages a protected group. Legal and reputational risk. Fix: Fairlearn bias audit is a required deliverable. If disparate impact exceeds threshold, fix before Phase 6 — not after launch.
- **Only testing with clean, typical inputs** — Edge cases — empty inputs, special characters, extreme values — cause production crashes that look like random failures. Fix: explicitly enumerate edge cases in Phase 5. For each: test, document the behaviour, and decide acceptable vs unacceptable.

## Claude Code

**UNIVERSAL — COMPLETE TEST SUITE WITH DOMAIN EXTRAS**

```text
# Share: domain type (ML/CV/GenAI), champion model/prompt, API endpoint

Generate complete test suite for [domain]:

1. UNIT TESTS (tests/unit/) — pytest, ≥80% coverage
   - Data validation functions: schema, types, null handling
   - Feature engineering: each transform with edge cases
   - Model loading and prediction shape/type/range
   - Edge cases: empty DF, single row, all-null column, extreme values

2. INTEGRATION TEST (tests/test_integration.py)
   - Raw input → preprocessing → prediction → output validation
   - Assert: output shape, dtype, value range, latency < TRD SLA
   - Fixed 100-record fixture, reproducible with seed

3. LOAD TEST (tests/load_test.py using Locust)
   - Ramp: 10 → 50 → 100 → 200 concurrent users over 5 minutes
   - Assertions: p95 latency < TRD target, error rate < 0.1%
   - Output: load_test_report.html

4. DOMAIN-SPECIFIC
   ML: Fairlearn bias audit per protected group (accuracy, FPR, FNR delta)
   ML: SHAP explainability smoke test (top-10 features make sense check)
   CV: per-class F1 on val set, flag any class < 0.6
   CV: inference latency on target hardware (p50/p95/p99)
   GenAI: 50 prompt injection tests (Garak + custom)
   GenAI: Presidio PII scan on 1000 sample outputs (target: 0 PII)
   GenAI: Pydantic schema validation on 200 structured output samples

5. MODEL CARD (docs/model_card.md)
   Purpose, training data, evaluation results, limitations, bias audit,
   fairness analysis, intended use, out-of-scope uses, contact
```

## Deliverables

- [ ] ✅ Unit Tests (≥80% coverage, CI passing)
- [ ] 🔗 Integration Test (end-to-end, in CI)
- [ ] ⚡ Load Test Report (SLAs validated)
- [ ] 📄 Model Card (complete)
- [ ] 🖊️ Testing Sign-off (documented)
- [ ] 🟢 ML: Fairlearn Bias Audit Report
- [ ] 🟢 ML: SHAP Explainability Review (expert sign-off)
- [ ] 🟢 ML: Distribution Shift Stress Test Results
