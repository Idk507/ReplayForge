# ReplayForge active Terra/Luna handoff

## Active packet — 27 October 2026, L1 complete

**T2 progress:** Fixed the baseline driver's deadline check after a pending wait.
The pre-fix regression made two polls when one consumed the full budget; RED:
`docs/evidence/m3-t2-deadline-red.xml` (1 failed). GREEN:
`docs/evidence/m3-t2-deadline-green.xml` (6 passed); targeted Ruff and mypy
passed. A polling deadline does not interrupt an in-flight provider call.
Source/launcher composition is still open. Continue with Terra T2; do not
infer live qualification from this local test.

- **STATUS:** `READY_TERRA` for T2; L1 bounded test hardening is complete. This
  is not M3 completion.
- **COMPLETED_PACKET:** T1 initial contract slice. Retained reproduction is
  reloaded, integrity/consent checked and matched to the action's target, test
  function and literal assertion marker. `run_confined_baseline` claims once,
  maintains a heartbeat, caps polling, and retains pending/unknown semantics;
  collected terminal results are journaled before delivery. Synthetic signed
  baseline delivery reaches PATCHING or INCONCLUSIVE and reconciles redelivery
  after a simulated lost response.
- **NEXT_PACKET:** T2: source/launcher composition and runtime qualification.
  **NEXT_MODEL:** `GPT-6.1 Terra` (High, if available).
- **BASE_COMMIT_AND_DIRTY_PATHS:** `977197b`; extensive pre-existing modified and
  untracked work. Run `git status --short` and preserve it; do not reset, clean,
  commit, rewrite or remove prior evidence. This packet is uncommitted.
- **ALLOWED_NEXT_FILES:** `tests/unit/test_confined_baseline_driver.py`,
  `tests/integration/test_confined_baseline_worker.py`,
  `tests/integration/test_baseline_preparation.py`,
  `tests/integration/test_baseline_delivery.py`, `docs/baseline-worker.md`,
  `docs/m3-m4-active-handoff.md`, `todo.md`, and append-only evidence/log files.
  Read relevant implementations, but escalate contract/security changes to Terra.
- **L1 ACTUAL RESULT:** added stop-during-pending and heartbeat-loss-during-call
  unit cases, plus reproduction expiry and current-consent denial before provider
  I/O. Existing suites already covered prepared-measurement lease/expiry/tamper/
  consent, baseline receipt owner/tamper/expiry/signature, and dispatch
  cancellation/version fences. Disposable DB run of baseline dispatch:
  `docs/evidence/m3-l1-baseline-dispatch.xml`, exit 0, 14 passed. The main
  selected run `docs/evidence/m3-l1-baseline-adversarial.xml`, exit 0, 36 passed;
  unit run `docs/evidence/m3-t1-driver-unit.xml`, exit 0, 27 passed. All remain
  synthetic.
- **CHECKS AND EVIDENCE:** `uv run --no-env-file pytest -q
  tests/unit/test_confined_baseline_driver.py tests/unit/test_baseline_inspection.py
  --junitxml=docs/evidence/m3-t1-driver-unit.xml` exited 0, 27 passed. The
  disposable PostgreSQL harness ran baseline worker, preparation and delivery
  suites with `--evidence-name m3-l1-baseline-adversarial.xml`: exit 0, 36
  passed; baseline dispatch with `--evidence-name m3-l1-baseline-dispatch.xml`:
  exit 0, 14 passed. Each DB run emitted one upstream Starlette/AnyIO warning.
  The six-failure RED evidence is `docs/evidence/m3-t1-reproduction-red.xml`;
  targeted Ruff/format and mypy exited 0. All provider-shaped results are
  synthetic.
- **UNRESOLVED:** no application launcher/source-materialization vertical slice
  or live qualified runtime has been proven. Existing unmarked reproduction
  tests fail closed and need a new properly bound reproduction; do not silently
  modify an existing retained artifact. Stop/timeout does not terminate compute.
  Full T1, M3, M4 and production readiness remain open.
- **KNOWN_OPERATIONS_AND_GUARDS:** preserve all image-import attempt records,
  especially failed operation `01a17900-0b82-7006-9584-77d718afd5fa` and
  `docs/evidence/m3-runtime-import-failure-support.json`. No live call is needed
  for L1; do not retry uncertain operations. Do not publish a PR without the
  independently authenticated exact-patch approval required by AGENTS.md.
- **DONE_CONDITION:** L1 acceptance met; hand off to Terra T2 for source/launcher composition,
  runtime provenance and replay. If a contract or trust-boundary defect is
  found, document a minimal reproducible failure and switch to Terra immediately.

### Copyable Luna prompt

> Read AGENTS.md, todo.md, docs/m3-m4-active-handoff.md and the linked baseline
> files. Execute the active T2 packet: compose actual authorized source and the
> admitted baseline driver, then diagnose runtime provenance. Preserve existing
> guards, uncertain attempts and uncommitted work. Start with local tests. Do
> not make additional cloud calls without a demonstrated need. Do not mark M3/M4
> complete based on synthetic evidence.

---

## Superseded T1 starting snapshot

Updated 27 October 2026. This is the live work-packet note, not milestone evidence.
Update it at the end of a packet or before a model switch.

## Current routing

- Status: `READY_TERRA`.
- Current next packet: `T1`.
- Recommended next model: `GPT-6.1 Terra`.
- Suggested starting reasoning: `High`, if available in the current client.
- Reason: baseline integration still needs retained-reproduction binding,
  lease maintenance and production-shaped signed-delivery recovery coverage.
- Next Luna packet: `L1`, not ready until T1's contracts and initial checks pass.
- M3: open. M4: open. Public deployment acceptance: open.

Read [model routing](m3-m4-model-routing.md) for the switch rules and prompts,
and [the technical plan](m3-m4-terra-completion-plan.md) for stage requirements.

## Starting code and worktree

Base commit recorded in the previous handoff is `977197b`; verify actual HEAD
and `git status --short` before editing. Many implementation/evidence files are
untracked and substantial unrelated UI/auth changes exist. Preserve all of them.
The [previous snapshot](evidence/m3-m4-terra-handoff-snapshot.json) is historical;
later documentation edits intentionally change some of its document fingerprints.

Existing T1 code to reuse:

- `services/persistence/baseline_producer.py`:
  `BaselineProducerJournal`, preparation/receipt retention and known-operation
  restore; does not sign or execute workloads.
- `services/runner/confined_baseline_provider.py`:
  `ConfinedBaselineProvider`, exact measured/confined binding and backend factory.
- `services/orchestrator/confined_baseline.py`:
  `advance_confined_baseline`, one-shot dispatch and one collection pass;
  TEST results remain REPRODUCING.
- `services/orchestrator/produced_baseline_delivery.py`:
  `deliver_produced_baseline`, journal-backed handoff to the existing reducer.
- `services/runner/confined.py` and `durable_producer.py`:
  shared durable confined backend accepts baseline and replay journals.

Migration `0032_baseline_producer.py` has disposable-DB acceptance; the last
observed application DB was 0031. Recheck read-only; do not assume it is upgraded.

## Retained local evidence

- `docs/evidence/m3-baseline-producer-final.xml`: 43 passing synthetic DB cases.
- `docs/evidence/m3-baseline-producer-fenced.xml`: 26 passing focused DB cases.
- `docs/evidence/m3-confined-baseline-worker.xml`: 4 passing controller cases,
  zero failures/errors/skips, with mocked provider responses.
- Targeted Ruff/format and mypy on the new baseline composition passed.
- The database runs have one upstream Starlette/AnyIO deprecation warning.

These are prior observations, not instructions to rerun unchanged tests. Run the
applicable commands after new code changes and record the exact new results.
The disposable PostgreSQL harness is `scripts/test_postgres.py`; do not use the
application database for its fixtures or copy its administrator password here.

## T1 task and done condition

1. Load and validate the retained reproduction before baseline dispatch, including
   target/source/context and intended failure binding. The current new provider
   validates checkpoint refs but does not reload that artifact.
2. Implement a bounded worker/launcher driver for this existing controller.
   Keep one live lease and heartbeat appropriately; do not reacquire for each poll.
   Preserve pending/unknown semantics and all submission guards.
3. Prove matched/invalid production-shaped synthetic baseline delivery, queued
   patch handoff, exact duplicate delivery and crash-window recovery.
4. Add the representative ownership/consent/lease/expiry/corruption checks needed
   by the integration, keeping test-origin evidence unable to enter PATCHING.
5. Stabilize the contracts, run relevant tests/checks and write L1's bounded
   coverage/documentation packet with exact files and expected outcomes.

Primary edit area: the four T1 modules above, existing reproduction/worker ports,
the necessary launcher glue, and related baseline integration tests. Modify a
shared journal/reducer only if a demonstrated integration defect requires it;
preserve existing replay and auth behavior and test the affected consumers.

T1 is complete only when a coherent admitted baseline worker path and its recovery
tests pass locally. That completes a packet, not the live M3 milestone.

## External facts to preserve

- Failed image import operation: `01a17900-0b82-7006-9584-77d718afd5fa`.
- Evidence: `docs/evidence/m3-runtime-import-failure-support.json`.
- Ready support packet: `docs/m3-nebius-import-support.md`; no email was sent.
- Preserve all `pinned-image-import*` and `m3-runtime-import*` attempt records.
- No qualified live runtime, three trusted live M3 receipts, seven real gates
  or real M4 publication has been established by this workstream.
- Necessary bounded provider calls have standing user authorization; credentials
  alone are not evidence, and uncertain submissions cannot be blindly repeated.
- Actual PR publication still needs independently authenticated exact-patch
  human approval through the existing runtime boundary.

## Next packet template to fill after T1

Do not treat this unfilled template as READY_LUNA.

```text
STATUS: READY_LUNA / READY_TERRA / EXTERNAL_BLOCKER
COMPLETED_PACKET:
NEXT_PACKET:
NEXT_MODEL:
BASE_COMMIT_AND_DIRTY_PATHS:
IMPLEMENTED_CONTRACTS:
ALLOWED_NEXT_FILES:
EXACT_NEXT_BEHAVIORS_AND_NEGATIVE_CASES:
CHECK_COMMANDS_AND_ACTUAL_EXIT_CODES:
EVIDENCE_PATHS_AND_ORIGIN:
UNRESOLVED_FAILURE_REPRODUCTION:
KNOWN_OPERATIONS_AND_GUARDS:
DONE_CONDITION:
```
