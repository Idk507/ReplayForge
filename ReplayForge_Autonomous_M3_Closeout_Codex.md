# ReplayForge — Autonomous M3 Closeout Runbook for Codex App

**Environment:** Codex desktop app, GPT-6 Luna, Medium reasoning; Windows PowerShell.  
**Workspace:** `C:\Users\dhanu\Downloads\ReplayForge`  
**Fixture:** `C:\Users\dhanu\Downloads\replayforge_checkout_poc`  
**Target repository:** `https://github.com/Idk507/replayforge_checkout_poc`  
**Pinned buggy commit to verify:** `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`  
**Nebius base image UUID:** `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`  
**Preparation request digest:** `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`

## Operating mandate

Act as the owner of the end-to-end technical implementation, not merely a planner. Work continuously through all *locally authorized*, non-destructive tasks, fix identified defects, run focused checks, and commit progress to evidence files. Do not stop to ask questions answerable from repository code, current configuration names, existing evidence, documentation, or read-only database queries. If one workstream hits a genuine external authorization or unavailable dependency, record it as `BLOCKED_EXTERNAL`, continue all independent tasks, and finish with a consolidated approval/action request. Never silently treat a safety or authorization gate as satisfied.

**Non-negotiable limits:** This instruction does **not** authorize cloud spending, new Nebius POST/DELETE operations, database DDL/GRANT/role/password changes, transmission of secrets, GitHub writes or pull-request publication, nor untrusted fixture execution on the Windows host. No implicit authorization from previous approval of a different operation. Treat the key previously pasted in chat as compromised; do not inspect or print its content. The operator reports a rotated key, but independent revocation confirmation remains open. When authorization is missing, prepare a precise, sanitized approval packet and continue other safe work. After receiving explicit approval in a later interaction, resume from the checkpoint, without replaying completed work.

## Evidence-first starting position

The five offline pytest wheels are verified. A local Windows Python 3.12 test demonstrated that the fixed installation program imports and runs pytest 9.0.3 under `-I`; this does not prove success in the remote image. The preparation adapter, 23 focused mocks, 10 disposable PostgreSQL integration tests, Ruff and mypy were previously reported passing. The intended journal has two tables: `public.image_import_attempts` and `public.image_import_events`. Read-only checks show collection role `rf_collect_f5138c9bd328` has SELECT and INSERT on both, but its missing field-specific UPDATE privileges make it unsuitable as the preparation writer. The actual `ImageImportJournal` requires UPDATE on **only** `state`, `operation_id`, `result_status`, `result_image_uuid`, and `updated_at` on `image_import_attempts`. A separate `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` is supported/expected by `scripts/import_runner_image.py` but has not been configured. Do **not** extend the collection role. One prior terminal OCI import exists; no pytest-preparation intent matching the requested digest exists. No live preparation was submitted.

## Phase 0 — Reconcile code and source without broad reinspection

1. Read only the latest sections of `docs/evidence/m3-checkout-end-to-end-acceptance.md`, `docs/evidence/nebius-pytest-preparation.md`, `docs/evidence/m3-image-journal-access-review.json`, relevant store/connection modules, `services/runner/image_preparation.py`, and `scripts/import_runner_image.py`. Inspect `git status --short`; preserve all uncommitted changes. Verify that the exact digest above still matches the serialized preparation plan; if not, explain the difference and generate a new digest, without reusing stale approval.
2. Establish which application environment variables feed API, collection, migration owner, journal, and trusted collector processes. Surface variable **names and role names only**, not DSNs or passwords. Observe precedence between `.env` and inherited PowerShell variables; avoid stale inherited `NEBIUS_API_KEY` and database settings.
3. Check the pinned fixture commit exists and matches the source hashes in retained GitHub consented acquisition records. A historical consent record is not equivalent to present authorization; do not perform remote GitHub writes.

**Exit:** a concise mapping of actual code entrypoints, backend identities, preparation plan digest and existing evidence.

## Phase 1 — Dedicated least-privilege PostgreSQL journal identity

1. Inspect whether the dedicated journal role already exists and can be used. Prefer an existing approved journal-specific identity; otherwise produce minimal, administrator-reviewed SQL to create one (but **do not execute** it without explicit approval). Do not use the collection role as a shortcut. Preserve migration-owner separation.
2. Read the exact journal SQL: attempts table needs SELECT, INSERT, and narrowly scoped UPDATE only for `state`, `operation_id`, `result_status`, `result_image_uuid`, and `updated_at`; events table needs SELECT and INSERT. Check existing schema USAGE, table ownership, any row-security policies or triggers, and constraints. Do not grant DELETE, unrestricted UPDATE, TRUNCATE, CREATEROLE, CREATEDB, or schema CREATE. No sequence/function grant is needed unless current code inspection disproves the reported finding.
3. Provide a sanitized admin SQL patch using placeholders for a *verified journal writer role*, e.g. `GRANT UPDATE (state, operation_id, result_status, result_image_uuid, updated_at) ON public.image_import_attempts TO <JOURNAL_WRITER_ROLE>;` and corresponding SELECT/INSERT and schema USAGE. Treat identifiers as SQL identifiers, not untrusted interpolated strings. Explain idempotence and rollback/revoke plan. If an authorized administrator has not approved it, save a ready-to-run patch and mark only that operation blocked.
4. Configure `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` using the application's existing protected secret mechanism, **only if the needed approved writer identity/credential already exists and configuration changes are within granted workspace permissions**. Never print complete DSNs. Verify fresh process environment precedence and avoid passing the URL to an untrusted sandbox. Do not change the API or collection DSN to use the journal writer.
5. Perform *read-only* identity, grants and history reconciliation against the intended DB through the actual journal connection. Do not insert dummy intent records into the live journal just to get a journal ID. Use disposable PostgreSQL for positive/negative write tests and restart/cancellation/uncertain-state tests.
6. Record table/column privileges, owner identity, role boundaries and a read-only summary of existing history. If writer connection cannot be validated, stop all provider POST work, but continue phases that are local-only.

**Exit:** an operational dedicated journal connection with verified least privilege and durable recovery, or a single precise administrator action that remains outstanding. Never treat prior disposable DB tests as proof that the intended writer works.

## Phase 2 — Offline preparation acceptance and single-submit safety

1. Reuse five existing verified wheels; do not re-download. Confirm per-file exact filename, size, SHA256, lockfile mapping, base image UUID, and unchanged installer code/hash. Confirm live payload serializes `shell=false`, `env={}`, `preserve_env=false`, `networking.enabled=false`, `disposable=false`, fixed UID/GID 0 **only for install**, a bounded timeout/output/layer, and five uploaded-file references.
2. Inspect the exact append-only event lifecycle: durable intent **before first upload**, separate upload intents/results, known spawn operation UUID **persisted before polling**, explicit terminal image UUID validation, sticky uncertainty, and GET-only recovery. Ensure the controller cannot create a second intent in response to a retry or restart. Test mock failures around each durability boundary.
3. Validate install behavior on a disposable local environment only: isolated-mode imports, `pip --no-index`, fixed target, no download and no production source. Already-reported passing checks can be referenced rather than repeated unless relevant source has changed.
4. Prepare a **single approval packet**, including project, request digest, verified wheels, root-run setup limitation, expected uploads and retained image, potential charges (unknown), data retention unknowns, rollback/cleanup limitations, exact command/entrypoint, journal ID only after proper real journal claim, and operation reconciliation procedure. Do **not** submit uploads/spawn until explicit operation-specific authorization.
5. On a later turn with approval, first revalidate live journal and request digest. Then run exactly one journaled preparation using `scripts/import_runner_image.py` or the current reviewed entrypoint, **not ad hoc REST snippets**. Preserve exact file identifiers, operation UUID, terminal result, and derived image UUID. If any submission is uncertain, never retry POST; use permitted provider history/known-operation GET only. Never invent success.

**Exit:** verified local request readiness, plus a safely blocked live operation until approval, OR actual retained derived image evidence following approval.

## Phase 3 — Independent derived-image smoke and runtime qualification

1. Once a derived UUID actually exists, prepare the minimal fixed, disposable Python diagnostic: Python >=3.11, pytest version/import/CLI, non-root UID/GID 1000, no inherited credentials, no Docker socket, network disabled, bounded output/process limits and operation terminality. This separate remote execution requires its own explicit approval; do not reuse preparation authorization.
2. Bind the **actual** base image, derived UUID, wheel hashes, setup operation UUID, configuration/plan digest, and diagnostic operation ID to immutable journal/artifact records. A source image UUID alone is not OCI provenance. Escalate missing provider provenance guarantees as an explicit capability limitation.
3. Qualify confinement independently under the existing `PreparedImageBinding`, `CapabilityVerifier`, `ConfinedMeasuredBackend` and receipt-verification contracts. Assessor signing key must be a real separately controlled signer; do not mint self-serving signatures inside the execution guest. Verify resource constraints, credential isolation, filesystem boundaries, no new privileges, network policy and collector provenance using authenticated provider/assessor evidence. Reject `TEST_TRANSPORT`, mock credentials, unsigned diagnostics or invented receipts in production.
4. If unsupported controls cannot be established on Nebius, mark runtime `UNQUALIFIED` and, if the dual-backend adapter exists, evaluate an independently qualified NVIDIA OpenShell implementation as a *separate* path. Do not silently downgrade the seven-gate policy or mix evidence between providers.

**Exit:** qualified exact derived image and independently trusted collection chain, or a documented external security/provenance blocker.

## Phase 4 — Real checkout incident reproduction and repair

1. Confirm current authenticated repository membership and explicit execution consent for the pinned commit, source root and allowed test files. Acquire bounded source through the existing GitHub auth broker. Never use an unpinned branch or infer consent from a public repo.
2. Run the **original** regression on a qualified sandbox; capture actual failure and artifacts. No checkout code execution on Windows API host.
3. Invoke the real Nemotron model via the configured Nebius inference path for diagnosis/patch. Log sanitized model and request identifiers only, not secrets. Preserve admission policy, patch digest and original fixture tests. Do not hardcode/fake a successful patch.
4. Run candidate and independently materialized clean replay in qualified execution contexts with phase-specific configuration bindings; correlate runtime, image, execution ID, tests, source digest and patch digest.
5. Require separate operation-specific approval for potentially billable inference/execution if not already explicitly authorized. No GitHub PR or remote writes for this POC.

**Exit:** durable actual baseline, candidate and clean results with trusted receipts or a precise gated blocker.

## Phase 5 — Seven-gate deterministic verdict and UI

1. Inspect the seven **actual named gates** in the repository; do not invent a different policy. Bind phase configuration sets individually. Produce each gate only from real immutable input/artifact bytes and verified receipts, not a model's assertion or synthetic DB rows.
2. Test negative cases: missing/expired signer, wrong source, patch/image mismatch, swapped phase config or execution ID, changed artifact bytes, incomplete/unreconciled provider operation and fabricated test-origin receipts.
3. Record `VERIFIED` only if all seven mandatory gates pass. Otherwise mark appropriate `INCONCLUSIVE`, `NOT_VERIFIED`, or `BLOCKED` and retain all failures.
4. Exercise loopback API/workbench with persisted actual run data, including refresh and restart. Synthetic UI tests prove rendering only, not a live fix. Do not alter tests to hide failures.

**Exit:** independently reviewable verification and live workbench rendering, or honest incomplete status.

## Phase 6 — Demo/release readiness, working tree and final handoff

1. Inspect the intended application DB's actual Alembic revision using an authorized migration owner; take/verify backup. Do not stamp/upgrade intended schema or adjust roles without approval. Validate API, worker, collector and journal role boundaries and configuration precedence.
2. Run the smallest complete local API/workbench rehearsal using safe fixtures, check auth, session, project, repository selection, consent, run persistence, events, failure states, and UI visibility. Do not send paid requests solely for rehearsal.
3. Review uncommitted changes, separate unrelated work, produce a candidate release commit/branch plan. Do not discard user work, force push or publish GitHub PR. Record exact local revision, failing checks, remaining blockers, demo script and rollback steps.
4. Update `docs/evidence/m3-checkout-end-to-end-acceptance.md`, `docs/evidence/nebius-pytest-preparation.md`, and a concise `docs/evidence/m3-final-closeout.md`. Each phase must have `PASS`, `FAIL`, `BLOCKED_EXTERNAL` or `NOT_RUN`, evidence path, actual execution ID (where one exists), hashes, and next action. Update `todo.md` only for proven completion.

## Autonomous execution scheduling

- Perform all offline/read-only tasks that can be completed without fresh approval, including adapter reviews, role SQL preparation, unit/integration tests using disposable PostgreSQL, deterministic gate implementation, UI wiring, and release inspection.
- When encountering an approval boundary, **do not terminate the entire engagement prematurely**: mark that phase pending and proceed to any independent next phase. If the next phase depends on live outputs, implement/test the code path using clearly labeled synthetic evidence without claiming live acceptance.
- Group all remaining human actions into one final block: role provisioning/grants, secure DSN configuration where operator-only, credential revocation confirmation, one Nebius retained setup approval, separate diagnostic approval, subsequent live checkout execution/inference approval, intended-DB schema/grant changes, and GitHub remote writes (excluded).
- Each remote attempt requires exact scope and operation-specific authorization; avoid repeated user prompts for already approved *identical* actions, but do not treat a general "work autonomously" directive as spending or privilege escalation permission.
- Prefer targeted repository exploration and focused pytest/Ruff/mypy checks. Never burn time/tokens rerunning already passed tests absent relevant modifications.
- Do not promise background execution: complete all immediately available work in this Codex session and report any remaining external prerequisites.

## Final report format

Report: (a) actual files changed; (b) exact tests and result counts; (c) database-role grants and current journal accessibility; (d) Nebius uploads/operation IDs only if actually submitted; (e) derived UUID/diagnostic only if real; (f) provenance/attestation verification facts; (g) baseline/candidate/clean results; (h) seven gate verdicts; (i) UI/demo status; (j) one consolidated blocker/approval checklist. Never represent mocked tests, local Windows validation, or provider acceptance of a POST as live repair evidence.

**Start now at Phase 1.** Do not start by rewriting this runbook or proposing another architecture. Inspect the journal role/permissions and existing connection configuration and then continue through all available safe workstreams.
