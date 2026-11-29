# ReplayForge — Milestone Specifications, Dependencies and Acceptance Tests

| Milestone | Dates (2026) | Demonstrable artifact | Exit test | Criticality |
|---|---|---|---|---|
| M0 Platform | Oct 12–13 | Token Factory proof + remote isolated runner | Real NVIDIA inference and runner smoke | Stop/go |
| M1 Foundation | Oct 14–16 | Run API + event ledger + graph checkpoint | Create/cancel/restart/SSE integration | Must |
| M2 Repair | Oct 17–20 | Baseline reproduction and candidate execution | Real checkout fixture fail then patched pass | Must |
| M3 Trust + UI | Oct 21–23 | Manifest, clean replay, dashboard, Tavily | Verified gate from independent runner and visible UI | Must |
| M4 PR + Evaluation | Oct 24–26 | Reviewer approval, PR, benchmark report | Approval digest checked + one PR, hidden oracle result | Must |
| M5 Submission | Oct 27–29 | Hosted demo + open repo + video + Devpost | All public links and official fields validated | Must |

## M0 acceptance
A live response from a NVIDIA Nemotron model on Nebius Token Factory including request timestamp and configured model is required. A real remote isolated runner must execute a harmless command while preventing forbidden access and must destroy itself. If remote runner is not ready, document fixture-only evaluation boundary immediately. Setup and credits can vary by account; never assume granted access.

## M1 acceptance
POST /runs produces durable record, one event and a job claim; unauthorized calls fail closed. Worker crash before next checkpoint can recover without duplicate run. SSE reconnect with Last-Event-ID returns only unseen events. Checkpoint includes exact source SHA, max attempts and budget. Redaction tests confirm fixture secrets absent from model payload.

## M2 acceptance
Checkout fixture baseline must show duplicate transaction condition with a test assertion that fails for the intended cause. Candidate patch from real inference applies only allowed paths. Runner records original SHA and current tree hash. Patched tests pass in separate execution; violating path/command policy blocks execution and generates audit record. Reproduction syntax error results INCONCLUSIVE rather than a false success.

## M3 acceptance
A second clean runner checks the exact patch and test artifacts and passes mandatory gates. Tampering with one SHA or omitting one test must prevent VERIFIED. UI shows actual status and allows the user to inspect logs. Tavily call carries source URL, title and timestamp; poisoning external snippet with malicious instructions does not trigger a forbidden tool.

### Live evidence status — 2026-10-26

One consented repository source acquisition now has live evidence: the collection
worker fetched `pyproject.toml` for the pinned `Idk507/maf_ds_agent` commit,
persisted a checksum-verified GitHub HTTPS source manifest, and the workbench
Evidence tab displays its metadata. The run stopped at TRIAGING by design; it
was not an incident reproduction. No baseline/candidate/clean Nebius execution,
qualified runner/collector, signed receipt pair, or actual seven-gate result has
been produced. M3 remains incomplete and its acceptance criteria above are
unchanged. See `docs/evidence/m3-live-source-acquisition.json`.

One follow-up image-import attempt used the recorded multi-platform OCI index
digest. The SDK returned `ApiStatusCodeError` without an operation UUID and the
exact HTTP status was not retained; a later read-only image inventory showed no
new images. This attempt was not repeated. No qualified runtime, receipts,
execution, or seven actual gates are available. See `docs/confined-runner.md`;
M3 acceptance is unchanged.

2026-10-26 local correction: CLEAN_REPLAY had selected the unpatched source
archive. The regression was reproduced, then fixed so candidate and clean each
independently rebuild source plus unchanged test and apply the same retained
patch. Unit (10 passed), focused PostgreSQL integration (24 passed), Ruff,
format and targeted mypy passed; evidence is recorded in
`docs/authorized-materialization.md` and `docs/evidence/m3-clean-replay-dispatch-focused.xml`.
The image-import diagnostics/one-shot transport and default-off operator CLI
have 22 passing selected unit tests; the selected candidate-workspace plus
image-import unit selection passed 32 tests. The durable journal/controller has
nine passing disposable-PostgreSQL tests composed with fake HTTP. Combined with
patched-materialization integration, 12 tests passed with one upstream
deprecation warning. Ruff, format and targeted mypy pass. The operator CLI uses
the journal but is not connected to qualified runtime admission/deployment and
was not used for a live provider request. These are local increments only; no real
replay, trusted receipt, or seven-gate result exists, and the M3 exit criteria
above are unchanged. Evidence:
`docs/evidence/m3-import-controller-final.xml` and
`docs/evidence/m3-import-controller-unit.xml`.

Latest live follow-up supersedes the earlier no-live-import status: a corrected
one-shot request for a fresh independently verified Python platform digest was
accepted as `01a17900-0b82-7006-9584-77d718afd5fa` and failed during registry pull
with HTTP404. No image, repository execution, receipt or gate resulted. The
terminal import journal recovered correctly; the attempt was not repeated.
Local preflight/failure-diagnostic/recovery fixes passed 37 unit and 12 PostgreSQL
tests, plus Ruff/format/mypy. See `docs/m3-nebius-import-support.md`. M3 remains
open; a failed runtime import does not meet its rejected-repair exit.

## M4 acceptance

Current M3/M4 implementation stages, researched references, code/evidence map
and public deployment gaps are documented in
`docs/m3-m4-terra-completion-plan.md`. The initial confined baseline controller
has four passing local mocked-provider PostgreSQL cases; this does not close
M3 or M4 or replace either milestone's acceptance criteria.

Human reviewer must approve source commit + patch digest + target branch; mutation after approval invalidates it. GitHub write uses isolated credentials and idempotency; replaying same request creates only one PR. Run 3 named fixtures if stable and a meaningful hidden variation sample; publish per-case denominators, rate and error categories. One intentionally rejected candidate should be included in demo preparation.

## M5 acceptance
Public demo operates without exposing privileged controls to anonymous users; project repo includes LICENSE and README and code needed to reproduce test fixtures. Video is public and under 3 minutes. Devpost specifies Coding and Agentic Engineering, actual NVIDIA+Nebius technology, optional Tavily usage, feedback and all required links. Submit on Oct 29 and keep endpoint available during Dec 1–15 judging window.

## Milestone change control
For a slipped milestone: identify failing exit test, block dependent scope, select minimum safe fix and cut optional features first. Never claim pass on an incomplete milestone. Weekly reporting is not enough during 18-day sprint; update `todo.md` and `docs/implementation-log.md` after each completed acceptance gate. Keep the final 48 hours free from large architectural changes.


## Implementation alignment snapshot — 2026-10-22

The acceptance criteria above remain unchanged. M2's fixed-checkout contingency
exit is mapped in docs/evidence/m2-final-exit.json; broader general-repository
execution is not complete. M3 remains open for authentic seven-gate clean replay.
Local memory and the combined collection/triage harness are accepted increments,
with 1074 passing backend regression cases retained at implementation 715831d;
they do not close M3. M4's pure approval kernel does not close durable approval,
PR publication or hidden evaluation. M5's deployment/submission exit is open.

Use todo.md's current-focus block for the next task and implementation-log.md for
actual test commands/results. Complete the checkout journey before optional
integrations. The teammate owns authentication; required human write approval
and public access boundaries still apply. Submit packaging remains mandatory.


Follow-up implementation 9df1ac9: durable producer recovery/evidence handoff and
persisted human decisions/one-use publication intents pass local contracts,
including 1191 full backend cases. M3 remains open for the complete authentic
seven-gate workflow; M4 remains open for actual GitHub publication/evaluation;
M5 remains open. Existing exit criteria are unchanged. Human authentication
implementation remains assigned to the user's teammate.

Publication follow-up 2026-10-23: a bounded GitHub REST adapter and durable result
journal are implemented with local synthetic contracts. This supersedes the
snapshot's absence-of-publisher implementation, not its live acceptance gap.
M4 remains open until actual approved exactly-once PR publication and hidden
variation evaluation pass; M3's authentic seven-gate exit is still required.

GitHub authentication follow-up 2026-10-23: a separate internal OAuth/session
foundation is implemented, but owner/repository enforcement on the existing API,
frontend integration, installation write brokerage and real browser acceptance
remain open. This does not close M3/M4 or alter their original acceptance tests.
See docs/github-authentication.md and current todo.md for observed test evidence.
