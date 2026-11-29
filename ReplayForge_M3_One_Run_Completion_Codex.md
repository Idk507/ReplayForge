# ReplayForge M3 — One-Run Completion Directive for Codex Desktop

**Execution environment:** Codex desktop app; select GPT-6 Luna, Medium reasoning effort if available. Windows workstation.  
**ReplayForge workspace:** `C:\Users\dhanu\Downloads\ReplayForge`  
**Checkout POC workspace:** `C:\Users\dhanu\Downloads\replayforge_checkout_poc`  
**Checkout repository:** `https://github.com/Idk507/replayforge_checkout_poc`  
**Pinned buggy commit:** `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`

## Mission and working style

Complete **M3: a genuine, provenance-bound incident-to-verified-repair demonstration** in the existing ReplayForge architecture. This is an execution directive, not a request for another proposal. Inspect relevant code, implement missing production wiring, run focused tests, fix defects, collect actual evidence, and keep progressing through independent tasks. Do not restart finished tasks or repeatedly return high-level plans. Keep a succinct execution log and update the acceptance report at each meaningful transition. If one stage requires authorization, continue unrelated safe work and consolidate any required requests into a concise checkpoint. **Do not describe blocked or simulated behavior as completed.**

Operate on the existing working tree without force-resetting, discarding, overwriting, or casually committing unrelated user changes. Minimize token consumption through narrow file reads and focused tests. Do not create a GitHub pull request for this POC. Do not execute untrusted checkout files on the Windows host or API process.

## Acceptance facts already established (do not repeat without a reason)

- Journal writer can log in and has the reviewed minimal privileges; relevant journal history is valid, and no pytest image-preparation attempt is recorded.
- The intended application database `rf_auth_local_d448de3d7a19` is at **Alembic `0031`**; migration `0032` and `0033` have been applied successfully in a restored, isolated database, **not the intended database**.
- Protected PostgreSQL 18.6 custom backup exists at `C:\Users\dhanu\AppData\Local\ReplayForge\backups\replayforge-rf_auth_local_d448de3d7a19-owned-20261028T010717Z.dump`, SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. Restoration was tested with matching revision, row counts, object owners, and event hashes.
- Offline five-wheel install and Python isolated-mode/pytest compatibility pass locally. Existing Nebius Python 3.12 slim base image UUID: `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`. Preparation request SHA256: `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`; installer SHA256: `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`.
- Durable upload/spawn operation journaling and GET-only recovery are implemented and tested. A previous OCI import is historical; it is not the pytest preparation.
- Schema-v3 per-phase bindings exist with focused verifier unit tests (39 passed), related disposable database integration tests (91 passed), and verification-journal tests (31 passed). These do not establish a production gate producer or trusted live evidence.
- Next.js build, lint, typecheck and six session Playwright tests passed. Real OAuth and live incident display remain unproven. The working tree contains significant uncommitted changes.
- No Nebius pytest-image preparation, derived image, trusted live checkout baseline/candidate/clean replay, or actual seven-gate success has been recorded. M3 remains open.

The current repository and evidence files supersede this summary if they contain more recent verified facts. Read `docs/evidence/m3-checkout-end-to-end-acceptance.md`, `docs/verification-gate-v3.md`, and relevant implementation modules, not every repository document.

## Workstream A — Intended database upgrade and journal readiness

1. Perform read-only recheck of intended database name, migration owner, current revision and local Alembic head. Confirm backup exists and exact SHA256 matches; verify retained restore evidence. Ensure no concurrent migration, lock-holder, or application operation will interfere. Inspect both migrations and their compatibility/rollback constraints.
2. **Use the pre-existing migration approval if and only if there is explicit, scoped authorization for this exact intended database/revision change. Otherwise, present one terse migration authorization request, then continue B, C and D below.** Never infer that a general “finish M3” request authorizes a privileged production-like database migration.
3. Upon authorization, apply `0031 -> 0032 -> 0033` using the approved migration-owner DSN—not the journal writer or collection identity. Do not use `stamp`, drop, reset, or broad grants. On error, stop writes, capture diagnostic evidence, and use the verified recovery plan rather than blind retries.
4. Confirm intended database is at `0033`, existing journal events/hashes remain unchanged, new upload/spawn event types are permitted, and the dedicated journal writer retains only the approved SELECT/INSERT and five column-scoped UPDATE privileges. Verify direct writer history reconciliation. Avoid inserting orphan intents: the existing preparation CLI claims the intent during an authorized submit.
5. Update migration evidence with timestamps, backup hash, command summary (redacted), revision checks and any deviations.

## Workstream B — Complete production verification and signing plumbing NOW (independent of Nebius billing)

1. Find the actual phase journals, immutable artifacts, operation records, v3 `GateEvidence`/`SignedGates` contracts, `PreparedImageBinding`, capability assessment, `ReceiptVerifier`, and UI evidence provider. Build the smallest production deterministic gate producer rather than another synthetic preview.
2. For each baseline, patched candidate, and clean replay, bind the exact repository/commit/source-tree hash; patch digest when applicable; provider/backend, image UUID, workspace and configuration digests; run and execution IDs; operation IDs; collector identity; signed receipt metadata; artifact digests, creation times and expiry. Preserve the distinct phase-specific v3 bindings.
3. Add missing **existing-suite dispatch and independently verified receipt path**. Implement real correlation to the same patch and phase configuration, not a reconstructed Boolean from tests or an LLM statement.
4. Derive seven gates exclusively from correctly correlated, immutable, cryptographically verified production evidence: `BASELINE_REPRODUCED`, `PATCHED_REGRESSION_PASS`, `EXISTING_SUITE_PASS`, `CLEAN_REPLAY_PASS`, `PATCH_SCOPE_PASS`, `ARTIFACT_INTEGRITY_PASS`, `SECURITY_GATE_PASS`.
5. Enforce cryptographic key custody and trust boundaries: the subject sandbox/LLM may not mint its own independent assessor signature or supply a fake collector receipt. Test-origin credentials and evidence must be rejected by production gates; if independent assessor or collector trust cannot be established, explicitly mark `BLOCKED`, not `VERIFIED`.
6. Create focused unit and disposable PostgreSQL tests for happy-path **test-only** signed evidence and negative cases: phase swaps, replay substitution, wrong image, wrong commit/patch, config mismatch, altered bytes, revoked consent, expired keys, missing receipts, test transport rejection, conflicting operations and incomplete clean replay. Tests establish logic only.
7. Wire the exact production producer results through the existing API to workbench gate-by-gate evidence, with durable IDs and correct `INCONCLUSIVE` / `NOT_VERIFIED` handling. Do not fabricate real receipt data.

## Workstream C — Runtime source/candidate/replay orchestration

1. Trace the actual authorized checkout source, consent, path admission, patch gateway, materialization, baseline scheduler, repair agent, candidate scheduler, clean replay and event collector. Reuse existing modules.
2. Ensure execution is always isolated in a **qualified remote backend**. No untrusted fixture execution on Windows/API host. Preserve source, test, and patch integrity. The test file must not be weakened or patched away.
3. Implement and test recovery-safe orchestration of real baseline failure -> Nemotron analysis through configured Nebius Token Factory -> minimal admitted patch -> candidate regression and existing suite -> independent clean replay, using distinct workspaces and expected hashes. Tests may use mocked transports but cannot count as real M3 acceptance.
4. Verify durable correlation of source acquisition, consent, run ID, operation IDs, signed receipts, patch and artifact identities, reducer idempotence, cancellation and sticky uncertainty. Keep invoice/cost information out of guest credentials. If an operation becomes uncertain, reconcile through the documented read-only path and do not blindly POST again.

## Workstream D — Windows demo and release readiness

1. Use the existing Windows development environment; configure only the project dependencies actually needed. Docker/WSL2 are NOT mandatory simply because an earlier import failed. Do not disable Windows security or install privileged system services without explicit authorization.
2. Execute relevant FastAPI/UI unit checks, build, lint/typecheck, and an isolated Playwright session-mode run. Never terminate an unidentified process on port 3000 or 8000; determine ownership and use safe alternate ports if appropriate. Preserve and cite all test artifacts.
3. Add or verify a deterministic demo script: starting services, choosing the authorized pinned checkout fixture, submitting the incident, showing baseline failure, proposed repair, candidate/clean evidence, seven gate rows and final verdict. Separate mock-based rehearsal from actual remote execution.
4. Review dirty working-tree changes, record a reproducible release manifest and candidate revision without force resets. Avoid publishing, pushing, opening PRs, or deploying until separately approved.

## Workstream E — Authorized Nebius retained image and live proof

Once A is complete and provider use has separately been authorized:

1. Recheck no matching pytest-preparation attempt exists by exact project/source/request digests. Verify fixed base UUID and five wheel hashes. Clear stale inherited process values safely without printing secrets.
2. The exact separate **billable approval scope** is five fixed verified wheel uploads to the current Nebius project and one retained, network-disabled `disposable=false` Python 3.12 setup spawn (`timeout=300`, bounded output/layer). Account-specific pricing and retention are unknown; no automatic deletion is guaranteed. If not explicitly approved, ask *once for this exact scope*, proceed with other work and mark live preparation blocked.
3. Once approved, invoke the EXISTING `scripts.prepare_nebius_pytest_image` operator path; journal an intent before each POST, validate returned wheel UUID/digest, journal the instance UUID before polling, and persist terminal state and derived immutable image UUID. Never resubmit an uncertain POST. Use GET-only recovery for known operations.
4. Independently verify derived image identity and lineage and separately request authorization for one **disposable fixed diagnostic** (not checkout code). Check `python -I -m pytest --version`, non-root UID/GID, disabled network, empty guest credentials, absent Docker socket, operation terminality and evidence hashes. An installed pytest is not a qualified runtime.
5. Establish independent assessor/capability attestation and production collector/receipt trust. Enforce the qualified confinement profile (filesystem/uid/gid, network, CPU/memory/PID/time/output limits, cleanup/retention) with evidence grounded in real provider behavior. If an essential guarantee is unavailable, stop untrusted execution and report `BLOCKED` without forging attestations.
6. Upon separate approval for paid Nemotron inference and real checkout sandbox operations where required, execute actual pinned fixture baseline, repair, candidate/existing tests and independent clean replay using the existing workflow. Persist actual signed receipts and immutable artifacts; run production seven-gate derivation and display in the workbench. Mark `VERIFIED` only if all seven actual gates pass.
7. Do **not** create a GitHub PR. M4 is explicitly outside POC publication scope.

## Continuity and authorization rules

- Execute A preflight + B/C/D safe code/test work concurrently where helpful; don't block unrelated engineering while waiting on a required human approval.
- Local, project-scoped code/test/config changes and task-owned disposable test infrastructure are in scope. Do not seek confirmation for every routine test or file edit.
- Privileged intended-database migration, machine-wide changes, external writes, potentially billable Nebius calls, and new paid inference require explicit, narrowly scoped user approval. One approval authorizes only its exact action; do not use it for other requests. Minimize interruptions by batching requests clearly, not by assuming consent.
- Credential values, full DSNs, private keys and signed secret material must never be printed, committed, or copied into evidence. Focus on engineering progress rather than repeatedly narrating prior credential history.
- Write periodic short checkpoints to `docs/evidence/m3-checkout-end-to-end-acceptance.md`; no generic replanning or superficial success reports. Provide the final report only when all possible authorized work is complete or true blocking conditions remain.
- If a dependency or vendor feature prevents live proof, state exactly which gate is blocked, what documented guarantee is missing and the smallest compatible solution. Avoid silent fallback to local execution.

## Final acceptance evidence (mandatory)

Produce a single consolidated M3 report with actual: migration version and backup verification; journal role/history and operation IDs; returned image UUID if any; independent runtime controls and signed capability evidence; exact checkout source/commit/patch; baseline/candidate/existing-suite/clean replay execution IDs and receipt hashes; deterministic seven-gate outcomes; workbench run/evidence rendering and targeted build/browser tests; and the release revision or reproducible state.

**M3 complete** only if actual authorized runtime execution produces independently trusted receipts and every mandatory live gate passes. Otherwise report accurate partial completion, reason and remaining approval, without claiming M3/M4 acceptance.

**Start now:** inspect the latest acceptance report and targeted code, revalidate the protected backup/current revision, complete B/C/D implementation without interruptions, and advance A/E as soon as the specifically required authorizations are in place. Do the work; don't just summarize it.
