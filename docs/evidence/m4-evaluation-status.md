# M4 evaluation status — 2026-10-29

This is an inventory and accounting report, not a benchmark run. The report
generator labels the output `UNAUTHENTICATED_AGGREGATE`; input rows cannot
authorize a verification gate.

| Evaluation case | Fixture | Status | Attempts |
|---|---|---:|---:|
| Checkout idempotency | `checkout_retry` | Available; not executed | 0 |
| ETL aggregation drift | `etl_aggregation_drift` | Unavailable: fixture/source absent | 0 |
| Concurrency race | `concurrency_race` | Unavailable: fixture/source absent | 0 |
| Hidden variation sample | `checkout_retry_holdout` | Unavailable: no approved seeded holdout | 0 |

Observed totals: 1 available case, 3 unavailable cases, 0 attempts, 0 live
attempts. Rates and cost-per-case are null because their denominators are zero.
No hidden-oracle outcome or live success rate is claimed.

The available checkout fixture was not run: the host is not an approved place to
execute repository code, and no qualified remote runtime is available. The
separate `m4-rejected-candidate-policy.xml` records one local unit test rejecting
a candidate diff that edits `checkout/tests/test_payments.py`. It is synthetic
policy evidence, not an executed repair or live M4 rejection trial.

Non-executing check on 2026-10-28: `uv run python -m scripts.check_checkout`
returned `M2_FIXTURE_ACCEPTED`, no failed evidence checks, and
`can_authorize_execution=false` plus `can_authorize_verification=false`. The
command validates retained M2 evidence only; it does not execute or measure the
evaluation fixture and is not counted as an evaluation attempt. Output:
`m4-checkout-fixture-static-check-20261028.json`.

The workbench exposes the same snapshot at `/evaluation` through an accessible
read-only panel. Report schema v2 retains per-attempt trace ID, origin, status,
failure category, evidence references, model/provider labels, estimated provider
cost when supplied, and latency when measured. A trace ID is required for every
counted attempt. The panel displays those details while preserving the
`UNAUTHENTICATED AGGREGATE` label. This inventory contains zero attempt rows, so
no trace/cost/latency observation is claimed. A browser-only synthetic
`TEST_TRANSPORT` row verified the display contract; it is not part of the
inventory or a benchmark result.

The report CLI writes both the retained JSON and the static workbench copy; the
UI validates the schema. Desktop and mobile rendering passed the focused browser
test, with screenshots at `m4-evaluation-status-desktop.png` and
`m4-evaluation-status-mobile.png`. The panel does not treat an aggregate row as
a trusted receipt or gate.

Reproduce the inventory summary with:

```powershell
uv run python scripts/report_m4_evaluation.py
uv run pytest -q tests/unit/test_benchmark_evaluation.py tests/unit/test_publication_patch.py -k "benchmark or publication_rejects_candidate_that_edits_regression_test" --junitxml=docs/evidence/m4-benchmark-evaluation-unit.xml
```

Observed result: 8 passed, 16 deselected; Ruff, formatting, and targeted mypy
passed for the accounting implementation. On 2026-10-28, the focused report
contract tests passed 9/9 at `m4-evaluation-trace-accounting-20261028.xml`; the
combined disposable API/browser suite passed 15 tests, including an attempt-row
display check at `m4-critical-path-web-20261028.xml`. A locator-only first
browser attempt failed to match text split by a line break; the DOM showed the
trace in its row, the assertion was changed to a row-level check, and both
focused browser tests then passed; the follow-up trace/cost/latency display run
passed 2/2 at `m4-evaluation-trace-panel-20261028.xml` using an explicitly
`TEST_TRANSPORT` mock row. Ruff, format, mypy, web lint, typecheck and production build passed. Full M4 acceptance remains open: no eligible measured
fixture execution, actual human-approved publication, three stable fixtures,
or approved hidden variation sample is evidenced.

### Responsive panel follow-up — 2026-10-29

Visual review of the retained mobile capture found the five-column table
required horizontal scrolling and hid the rightmost fields. The panel now
reflows each case and attempt into a labeled mobile card while retaining the
semantic table header for assistive technology. Targeted command
`npm test -- tests/evaluation.spec.ts` passed **2/2** after rebuilding the
production bundle. It checks the unauthenticated zero-attempt denominators, no
document-width overflow, visible mobile Attempts/Note labels, and a synthetic
`TEST_TRANSPORT` row with trace, failure category, cost and latency. The mock
row is only a display test; it is not added to the evaluation report. Refreshed
captures are `m4-evaluation-status-desktop.png` (1280x988) and
`m4-evaluation-status-mobile.png` (390x1548); JUnit is
`m4-evaluation-responsive-20261029.xml`.
