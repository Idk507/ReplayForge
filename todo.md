# ReplayForge — Delivery Tracker

### Final hackathon submission preflight — 2026-10-29

- [x] Fresh local workbench production build, lint, typecheck, and evaluation UI
  checks passed. The evaluation page still reports 1 available fixture, 3
  unavailable, and 0 attempts. Fresh API/workbench acceptance passed 15 browser
  tests on disposable PostgreSQL; JUnit:
  `docs/evidence/m5-final-api-workbench-20261029.xml`.
- [x] Read-only GitHub check confirmed public repository/default branch `main`
  and readable README. Root `LICENSE` is absent (404). Local branch
  `codex/m2-checkout-closure` is dirty and has not been published. `.env` and
  the local private PEM are ignored and not tracked. A fresh exact-value scan
  of 1,152 tracked/nonignored files found 0 matches; see
  `docs/evidence/m5-secret-exposure-final-20261029.json`.
- [x] Prepared a 2:45 narration, Devpost answer draft, license-selection guide,
  and one fixed synthetic Nebius inference request with cost estimate in
  `docs/submission/`. No Nebius inference/sandbox operation or external write
  occurred; GitHub and web checks were read-only.
- [ ] Owner approval is still required for one paid Token Factory inference
  request; public demo hosting, license choice/publication, YouTube upload, and
  Devpost submission also remain owner/operator actions.
- [~] M3 remains incomplete: the intended DB remains at 0031 (local head 0036),
  and no production trust, derived pytest image, qualified runtime, live
  checkout phases, or trusted seven-gate result exists. M4 remains incomplete:
  zero benchmark attempts and no public PR acceptance.

**Planning date:** Monday 12 Oct 2026 | **Hard deadline:** Fri 30 Oct 2026, 10:00 PDT / 22:30 IST. The initial tracker started with all boxes unchecked; later dated entries record observed implementation and test results.

### M3 Azure ES256 durable pipeline — 2026-10-28 (supersedes v5 unwired note below)

- [x] Wired explicit v5 ES256 envelopes through `ProductionGateProducer`,
  verification journal, retained decoder, evidence evaluator, and worker. Added
  migration 0036 for explicit envelope version and exact canonical signed bytes;
  old unversioned v4 records remain readable. Cross-profile signer/verifier
  pairing is rejected.
- [x] Disposable PostgreSQL combined integration run:
  `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --pytest-target tests/integration/test_verification_journal.py --evidence-name m3-azure-es256-v5-durable-acceptance.xml --timeout-seconds 1200`
  -> **64 passed, 0 failed, 0 errors, 0 skipped**, 222.54 seconds; evidence
  `docs/evidence/m3-azure-es256-v5-durable-acceptance-final.xml`. The
  verification-journal-only fix rerun passed **35/35** in 29.56 seconds.
- [x] `positive_v5` demonstrated four synthetic durable phases, seven PASS
  gates, exact envelope byte retention, independent signature verification,
  restart, concurrent finalization, exactly-once VERIFIED, idempotent retry,
  and tamper rejection. Test envelope ID and phase-operation bindings are in
  the JUnit artifact. This is not live Azure or M3 evidence.
- [x] Focused ES256/v4/worker unit suite: 49 passed. Ruff and targeted mypy
  passed for changed production modules; diff check passed with existing
  repository LF/CRLF warnings.
- [x] Disposable migration rehearsal advanced the harness from 0031 through
  0036 as part of that passing integration run; the intended application DB
  was not touched.
- [~] Production deployment trust loader is still Ed25519-document-only; the
  v5 path has been accepted with explicitly injected test trust but lacks the
  reviewed v5 trust document profile, production Azure key/version anchor, and
  actual worker managed identity. Azure inventory has no ReplayForge worker
  host or Key Vault/HSM. The running local CLI is not a production host.
  Intended DB remains revision 0031; no live cloud writes, Nebius action, or
  checkout execution occurred. M3 remains incomplete.

### M3 operator readiness recheck — 2026-10-28

- [~] Azure compatibility reviewed against Microsoft documentation. Added an
  isolated ES256/P-256 v5 Key Vault adapter while retaining the historical
  Ed25519 v4 verifier. 42 focused adapter/v4 tests pass; Ruff, format, targeted
  mypy and diff checks pass. Azure account inventory remains blocked by the
  Azure Cloud Intelligence connector returning SSE 404; no trust resource or
  live signature exists. The current production worker, persistence and trust
  loader remain v4-only. Operator has no GCP credentials; the historical Google
  KMS candidate noted below is superseded and not an active path. See
  `docs/evidence/azure-es256-trust-assessment.md`.
- [x] Read-only Azure Portal check: active Visual Studio subscription; current
  portal principal has Owner at subscription scope; `Microsoft.KeyVault` is
  registered; 10 existing resources, no Key Vault/Managed HSM. The empty
  `placement-readiness` group is in South India. Portal display-name mismatch
  with local project owner remains to confirm. No resources or role grants
  changed. Azure MCP still returns HTTP 404; no CLI token inspected.
- [x] Azure CLI read-only check after operator asked to use CLI: active enabled
  subscription and same tenant as Portal; CLI principal has subscription-scope
  Owner; `Microsoft.KeyVault` is Registered; scoped ARM inventory returned no
  Key Vault/Managed HSM resources. Plain `az resource list` hit a stale
  `az config defaults.group` (`rg-frontier-embedder-dev`); avoided changing this
  global setting and used explicit subscription scope. The adapter now rejects
  Azure CLI fallback credentials. Focused ES256/v4 suite: 43 passed; targeted
  Ruff, format, mypy and diff checks pass. No Azure writes. See assessment.

- [x] Reconciled the intended database read-only as `rf_migrate_d448de3d7a19`: target `rf_auth_local_d448de3d7a19`, revision 0031; local Alembic head 0035. Rehashed protected backup SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`.
- [x] Reconciled image journal read-only as `rf_image_journal_writer`: one old terminal failed OCI import, valid event hashes, no pytest preparation intent. Recomputed all five wheel file sizes and hashes; all match the manifest. No POST.
- [x] Fixed worker startup's overbroad database privilege requirement: it now checks column-level `UPDATE` for exactly the run and lease fields used by the worker. Disposable PostgreSQL worker/verification suite -> 27 passed, 0 failed; evidence `docs/evidence/m3-worker-column-grants-green.xml`. Ruff, format and targeted mypy passed.
- [x] Prepared (did not apply) `docs/evidence/m3-verification-worker-grants.sql` and non-deployable trust field scaffold `docs/evidence/m3-verification-trust.production.template.json`. Official KMS docs reviewed: Google Cloud KMS software Ed25519 supports the current raw message shape/size; Google Cloud HSM does not list Ed25519; AWS direct sign input limit is smaller than the observed synthetic envelope. No real KMS trust or credentials were provisioned.
- [~] Worker DB login is absent; role/grants and migration 0031->0035 require scoped operator authorization. Production signer, public trust anchors, collector/assessor identities and qualified phase bindings remain unprovisioned. The five wheel uploads plus retained setup spawn remain separately billable and unapproved. No runtime diagnostic or checkout code execution occurred. M3/M4 remain incomplete; current details and official references are in `docs/evidence/m3-trust-provisioning-and-live-readiness.md` and `docs/evidence/m3-checkout-end-to-end-acceptance.md`.

### M3 deployment trust composition — 2026-10-28

- [x] Added `services/orchestrator/deployment_trust.py` to load strict public
  Ed25519 trust anchors and phase bindings from an operator-owned config, then
  compare an externally supplied KMS/HSM signer identity before composing the
  existing verification worker trust interfaces. No keys are generated or
  private key bytes loaded by ReplayForge.
- [x] Focused trust/worker units: 24 passed. Disposable PostgreSQL worker
  startup/security acceptance: 27 passed, 0 failed. Ruff, format, and targeted
  mypy passed. Final evidence after key-material role checks:
  `docs/evidence/m3-deployment-trust-worker-startup-key-isolation.xml`.
- [x] Documented deployment schema, trust roles, adapter API, safe process
  environment, and outstanding operations in
  `docs/evidence/m3-trust-provisioning-and-live-readiness.md`; added empty
  nonsecret configuration hooks to `.env.example`.
- [x] Restored the verified 0031 backup into a unique disposable PostgreSQL
  clone; Alembic upgrade to 0035 passed with row counts and image-event hashes
  unchanged. Evidence: `docs/evidence/m3-disposable-0031-to-0035-migration-rehearsal-attempt2.json`.
- [~] No real signer/KMS adapter or production collector/assessor trust is
  provisioned, and no dedicated verification-worker database role exists.
  Intended DB remains 0031 vs local head 0035 and migration awaits scoped
  authorization. No image-preparation
  POST, derived image, qualified runtime, or trusted checkout execution exists.
  Do not mark M3/M4 complete.

### M3 worker/finalization acceptance — 2026-10-28

- [x] Added explicit configuration/injected-trust worker composition and
  restart-safe finalization of retained four-phase evidence in
  `services/orchestrator/verification_worker.py`; no keys are generated and no
  provider operation is dispatched by this worker.
- [x] Durable evidence delivery can defer finalization until the worker claims
  the retained bundle. Two concurrent workers finalize at most once; restart,
  independent persisted signature validation and cooperative shutdown passed.
- [x] Disposable PostgreSQL acceptance:
  `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-production-worker-security-matrix.xml --timeout-seconds 900`
  -> **26 passed, 0 failed**, exit 0. Four persisted phases yielded seven
  synthetic PASS gates and one signed envelope; 18 adversarial mutations left
  zero verification rows and the run unverified. Evidence:
  `docs/evidence/m3-production-worker-security-matrix.xml`.
- [x] Added bounded CLI process entry requiring operator-supplied trust module;
  no `--run` or missing trust performs no worker/DB activity. Worker/reproduction/
  signing focused units -> 22 passed; targeted Ruff, format and mypy checks
  passed. Workbench/API acceptance -> 7 passed; no UI source changed in this slice.
- [~] Production trust host provisioning, migration of intended DB from 0031 to
  local head 0035, billable image preparation, runtime qualification and all
  trusted live checkout phases remain pending. Synthetic worker acceptance is
  not live M3 acceptance. Full detailed state:
  `docs/evidence/m3-checkout-end-to-end-acceptance.md`.

### M3 one-run completion continuation — 2026-10-28

- [x] Added and ran `test_production_verification_finalizes_complete_four_phase_run`
  against the disposable PostgreSQL harness. The actual `ProductionGateProducer`
  loaded all four journaled phases, signed a v4 envelope through injected
  synthetic test-only trust, persisted it, independently revalidated the stored
  signature and evidence bytes, and advanced the disposable run to VERIFIED.
  The repeat-finalization assertion returned the same ref/version with exactly
  one verification row. Seven gates passed. Evidence with concrete synthetic
  run/envelope/phase/operation IDs: `docs/evidence/m3-four-phase-positive-acceptance-final.xml`.
  Final command: `uv run python -m scripts.test_postgres
  --pytest-target tests/integration/test_production_verification_loader.py
  --evidence-name m3-four-phase-positive-acceptance-final.xml
  --timeout-seconds 300` -> 8 passed, 0 failed, exit 0; one Starlette/AnyIO
  deprecation and one pytest xunit2 `record_property` warning. Focused
  reproduction/signing units: 16 passed. Ruff and targeted mypy passed.
  Several preserved red attempts exposed and fixed missing-column SQL, mutable
  version evidence, terminal reproduction-read admission, fixture key mismatch,
  and trusted signer identity validation. This closes the positive synthetic
  producer proof only. The worker/finalization continuation directly below
  extends this result with restart and adversarial acceptance. Production trust
  provisioning and genuine live M3 evidence remain open. M3/M4 remain open.

- [~] A durable production gate producer is implemented in
  `services/orchestrator/production_verification.py`. It loads and validates
  the durable source, patch, baseline and three replay phase records, rechecks
  external receipt/assessor trust, derives seven fixed gates and calls the
  externally signed journal acceptance path. The positive synthetic
  four-phase finalization now passes (details and run IDs above). A prior
  disposable PostgreSQL run passed 40 focused denial/journal cases
  (`docs/evidence/m3-production-gate-acceptance-final.xml`); 45 gate/signing
  unit tests passed (`docs/evidence/m3-production-gate-signing-final.xml`).
  This is not production or live M3 acceptance. A bounded worker entry point
  and synthetic restart/finalization acceptance are recorded in the newer
  worker/finalization section above; production trust provisioning and genuine
  live evidence remain absent.
  This continuation corrected suite-plan path validation so the authorized
  source test paths and separately retained generated reproduction path must
  be bound together. Rerun: `uv run python -m scripts.test_postgres
  --pytest-target tests/integration/test_production_verification_loader.py
  --pytest-target tests/integration/test_verification_journal.py
  --evidence-name m3-four-phase-producer-recheck.xml --timeout-seconds 300`
  -> 40 passed, exit 0; unit gate/signing checks -> 45 passed, 5 DB tests
  skipped outside the harness; Ruff, format, targeted mypy and diff check pass.
  Evidence: `docs/evidence/m3-four-phase-producer-recheck.xml`,
  `docs/evidence/m3-four-phase-current-check.xml`, and positive acceptance
  above. Next: add full mutation/race finalization coverage and connect explicit
  startup trust at a real worker entry point; keep finalization after all four
  phase receipts are durably terminal.

- [x] Workbench verification rows now expose optional authenticated phase,
  execution ID/reference, provider operation ID, immutable image UUID/digest/config refs,
  and workspace digest; verdict missing/failed gate names are rendered when
  present. Older summaries remain renderable with unavailable details labeled.
  Focused browser test, build, lint and typecheck evidence:
  `docs/evidence/m3-workbench-gate-details.json` and
  `docs/evidence/m3-workbench-gate-details.xml`.
- [x] Added a bounded whole-suite receipt verifier that checks signed report
  bytes, exact existing-suite plan/path binding, every declared test file's
  JUnit class presence, and zero failures/errors/skips. Test-origin receipts
  remain explicitly non-authoritative. Focused results: 31 passed;
  `docs/evidence/m3-existing-suite-receipt-unit.xml`.
- [x] Added `EXISTING_SUITE` as a separately planned, budgeted and dispatched
  replay phase. Immutable reservation, operation correlation, sticky uncertain
  POST handling, GET-only recovery, capability admission, receipt validation,
  and evidence retention use the existing lease/consent fences. Forward
  migration `0034_existing_suite_replay.py` expands phase constraints; it was
  applied only in the disposable PostgreSQL harness. Focused dispatch and
  delivery acceptance: 37 passed at
  `docs/evidence/m3-existing-suite-lifecycle-final.xml`; targeted receipt and
  reservation unit checks: 43 passed. The intended DB is still `0031`.
- [x] Added an owner-authenticated, read-only execution status endpoint and
  workbench phase panel. It distinguishes planned, uncertain, known/pending,
  terminal-unverified and retained-unverified states; it performs no provider
  I/O and grants no execution or verification authority. API check: 2 passed at
  `docs/evidence/m3-execution-status-api-final.xml`; browser check: 1 passed at
  `docs/evidence/m3-execution-status-workbench.xml`.
- [x] Added forward migration `0035_capability_attestation_payload.py` after
  `0034`; fresh baseline and replay submissions now retain exact canonical
  signed assessor payload bytes alongside the existing digest. Historical rows
  stay `NULL`; downgrade refuses to discard new retained payloads. Dispatch
  checks that the digest matches the stored bytes. `recheck_retained_capability`
  verifies size, canonical serialization, digest, signature, phase-plan
  binding, freshness and required controls using injected assessor trust.
  Disposable PostgreSQL baseline/replay dispatch suites passed 14 and 22
  respectively; JUnit files `m3-capability-payload-retention-baseline.xml` and
  `m3-capability-payload-retention-replay.xml`. Focused capability suite:
  101 passed at `m3-retained-capability-unit.xml`. Ruff and mypy passed. No
  intended database migration occurred.
- [x] Upgraded authenticated gate envelopes to v4 with image UUID, image digest,
  runtime configuration, and workspace digest bindings for all four execution
  phases. Non-execution gates bind to candidate runtime identity.
- [x] Added an injected external gate signer with explicit key ID, no key
  generation, fail-closed errors, and TEST_TRANSPORT rejection. Added independent
  persisted-envelope signature revalidation against retained artifact bytes.
  Wired the external signer into the journal acceptance boundary. Disposable
  PostgreSQL journal acceptance: 33 passed at
  `docs/evidence/m3-gate-persistence-revalidation.xml`; focused unit checks: 45
  passed. Ruff, formatting, mypy, web lint, and web typecheck passed.
- [x] Extended durable produced-replay delivery to accept the separate
  EXISTING_SUITE receipt journal; produced-delivery PostgreSQL tests passed 5
  at `docs/evidence/m3-produced-suite-delivery.xml`. Image UUID display browser
  acceptance passed 1 at `docs/evidence/m3-gate-image-uuid-workbench.xml`.
- [~] Initial four-phase producer implementation is now present, but acceptance
  remains incomplete: no valid positive four-phase PostgreSQL finalization
  fixture or provisioned application trust configuration exists. The historical
  “loader still missing” note is superseded by the implementation and test
  record above. No synthetic gate claims were promoted to live evidence.
- [~] Qualified runtime, live source-to-repair orchestration, and real gate
  receipts remain blocked on intended DB migration approval, billable retained
  image preparation, independent runtime/collector trust, and separate live
  diagnostic/inference authorization. No remote operation or checkout execution
  occurred in this continuation.

### Dedicated journal writer recovery — 2026-10-28

- [x] Read-only check of `rf_auth_local_d448de3d7a19` confirms the dedicated
  `rf_image_journal_writer` exists with LOGIN, NOINHERIT, and no SUPERUSER,
  CREATEDB, CREATEROLE, or REPLICATION. It has CONNECT and `public` USAGE (no
  CREATE); SELECT/INSERT on both image journal tables; only column UPDATE on
  `state`, `operation_id`, `result_status`, `result_image_uuid`, and
  `updated_at`; no DELETE/TRUNCATE/full-table UPDATE. `rf_collect` remains
  SELECT/INSERT-only. No group memberships or owned sequences were found.
- [x] Reconciled history read-only: one prior TERMINAL/FAILED OCI import and
  its known operation remain; no preparation intent or upload/spawn event
  exists. No row was changed. Database revision remains `0031`; local Alembic
  head is `0033`. Migrations were not applied.
- [x] The configured `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` connects directly
  as `rf_image_journal_writer`. A READ ONLY transaction confirmed the intended
  database, exact grants, existing failed OCI import event chain checksums, and
  no matching preparation attempt. Evidence:
  `docs/evidence/m3-journal-writer-live-check.json`.
- [x] The migration-owner connection targets the intended DB and owns all four
  migration-relevant tables. A protected ownership-preserving backup was
  created, restored and checked in a disposable DB. Migrations `0032`/`0033`
  were rehearsed to `0033` on that disposable restore, including the new table
  and journal-writer event checks. Evidence: `docs/evidence/m3-database-backup.json`.
- [~] Intended DB remains at `0031`; applying `0032`/`0033` still needs scoped
  authorization. The backup SHA, exact scope and rollback guards are in
  `docs/evidence/m3-checkout-end-to-end-acceptance.md`. Alembic offline SQL is
  unsupported by `migrations/env.py`; do not bypass it.
- [x] Fresh workbench production build, lint, typecheck and session-mode
  Playwright acceptance: 6 passed, 0 failed/skipped. The Playwright providers
  are intercepted/synthetic. Retained JUnit, screenshots and loopback health
  evidence: `docs/evidence/m3-environment-release-checks-20261028.json`.
- [~] Retained Nebius preparation, image diagnostics, trusted runtime
  qualification, real checkout replay, production phase-journal gate producer,
  and seven live gates remain open. M3/M4 are not complete.

### M3 final execution preflight — 2026-10-27

- [x] Offline preparation preflight passed: five wheel hashes, base image,
  fixed serialized request, installer digest, and temporary Python 3.12.12
  `pip --target` plus isolated pytest import/version/fixed assertion. Evidence:
  `docs/evidence/m3-checkout-offline-preflight.json`. This is local
  compatibility evidence only.
- [x] Read-only Nebius operation discovery found only the previous smoke and
  known image import; no preparation operation exists. Evidence:
  `docs/evidence/m3-nebius-operation-preflight.json`. No POST was sent.
- [~] Stage 1 remains blocked: read-only checks now confirm `rf_collect` has
  SELECT/INSERT on attempts and events but lacks the required scoped UPDATE
  grants; no dedicated journal role or `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`
  exists in the inspected configuration. The existing history was reconciled
  read-only. A grant template is prepared but unapplied. See
  `docs/evidence/m3-image-journal-access-review.json` and
  `docs/evidence/m3-image-journal-admin-grants.sql`.
- [x] Added an offline-default pytest preparation CLI, per-wheel upload and
  spawn-intent journal events, and forward migration `0033`. Targeted mocked
  and disposable PostgreSQL validation is retained in
  `docs/evidence/m3-image-preparation-cli-checkpoint.xml` and
  `docs/evidence/m3-image-preparation-upload-journal-final.xml`. No Nebius POST
  was made; M3 remains open pending journal access, approval, runtime trust and
  the real checkout evidence.

### M3 autonomous closeout update — 2026-10-27

- [x] Focused preparation CLI/adapter suite: 30 passed; evidence
  `docs/evidence/m3-image-preparation-cli-checkpoint.xml`. Ruff check and
  format and targeted mypy passed.
- [x] Updated image journal lifecycle suite: 13 passed on disposable
  PostgreSQL 18; evidence
  `docs/evidence/m3-image-preparation-upload-journal-final.xml`. No intended DB
  write occurred.
- [x] Deterministic gate verifier: 25 unit cases and 31 disposable PostgreSQL
  verification-journal cases passed; evidence
  `docs/evidence/m3-final-gate-verifier-unit.xml` and
  `docs/evidence/m3-final-verification-journal.xml`. No live seven-gate
  evidence exists; production gate producer and per-phase bindings remain open.
- [x] Read-only auth check confirmed active pinned checkout consent and approved
  `checkout/` root; current GitHub connector login `Idk507` has admin permission.
  Source remains at TRIAGING; no checkout code was executed.
- [~] Actual app database revision read as `0031`; checkout Alembic head is
  `0033`. Neither migration was applied. Dedicated journal writer/URL remains
  absent; administrator grant template is ready but unapplied.
- [~] Existing local workbench evidence remains 12/12 browser checks. Current
  loopback API/workbench GETs respond; npm lint/typecheck pass. Fresh build and
  Playwright were not run because existing Next dev owns port 3000.
- [~] M3/M4 remain open pending writer provisioning, approved retained image
  preparation and diagnostic, runtime trust, real baseline/candidate/clean
  receipts, and all seven real gates. Full closeout:
  `docs/evidence/m3-final-closeout.md`.

### Checkout source and restart recovery follow-up - 2026-10-27

- [x] Added disposable-PostgreSQL coverage for consent revoked after collection
  admission but immediately before source I/O. The focused collection-broker
  integration file passed 12 tests; evidence:
  `docs/evidence/checkout-poc-consent-revoked-before-source.xml`. Ruff check and
  format passed. This proves the DB fence in the synthetic provider harness;
  it does not qualify the live runner or complete the checkout repair.

- [x] Preserved original run/manifest and collected `tests/test_payments.py`
  in new consented run `711722c0-26b3-4684-b276-4a35325cc777` at the pinned
  commit. Manifest `b5161c5d7e2de503ec5d12f6274bba9339e9504205e963cd45797e73ce2bcd59`;
  test blob `efbfb597e9816b031a549dac4a2f90294094837a`, SHA256
  `44fb9260355015fdebc1ba57936e776459adfa85416e69daad871316761beeed`,
  1633 bytes. Identity matched local pinned Git object. Context budget still
  omits test body; no fixture code was run.
- [x] Focused worker restart test passed: `tests/unit/test_source_broker.py`,
  32 passed; evidence `docs/evidence/checkout-poc-worker-restart.xml`.
  Fake provider/lease model only; PostgreSQL recovery is not claimed.
- [~] Next independent local task: continue the admitted reproduction and
  materialization handoff tests, then identify gaps in trusted receipts and
  seven-gate persistence. Live sandbox execution remains blocked on runtime
  qualification and explicit operation authorization. See
  `docs/evidence/checkout-poc-recovery.md`.

### Nebius registry diagnosis — 2026-10-27

- [~] The exact failed platform manifest hash matched on a fresh read-only
  Docker Hub request; its config and four layer HEAD requests all returned 200.
  Evidence: `docs/evidence/m3-registry-blob-diagnosis.json`. Provider-side 404
  cause remains unknown; support packet updated. No paid import was repeated.

### Checkout authenticated collection — 2026-10-27

- [~] The user connected the checkout fixture at the requested commit with
  execution and `checkout/` consent. Run `816556c3-4ed0-4c28-aa1b-2a00e4dd6031`
  acquired `checkout/payments.py` from GitHub and reached TRIAGING. Its
  manifest omitted the sentence-final test path. The incident selector is fixed
  and 13 focused tests pass; the existing manifest has not been altered.
  Evidence and next steps: `docs/evidence/checkout-poc-recovery.md`. No live
  execution or M3/M4 completion is claimed.

### GitHub identity and local configuration diagnosis - 2026-10-27

- [~] The existing PEM path is configured and the key parses as RSA. The auth
  database links `Idk507` to an existing internal owner, and both session API
  role guards and `services.auth.local:create_from_env` passed. The pinned
  checkout commit returned HTTP 200 on the public GitHub commit endpoint, but
  no checkout connection or execution consent exists. `.env` now retains the
  API URL as its sole active database assignment and keeps the collection URL
  commented for worker-only use. The intended DB was not migrated. Details:
  `docs/evidence/checkout-poc-recovery.md`.

### Patch/publication compatibility follow-up - 2026-10-27

- [x] Inert publication patch application now accepts the valid Git
  no-final-newline marker already accepted by patch admission/candidate replay.
  It preserves an unchanged unterminated final line exactly and normalizes a
  replaced line to LF. CRLF and NUL remain denied. RED: 2 publication tests
  failed before the change; GREEN: `tests/unit/test_publication_patch.py`,
  16 passed. The combined patch gateway/candidate/publication run passed 42;
  evidence: `docs/evidence/checkout-poc-publication-compat.xml`. Ruff, format
  and targeted mypy passed. This closes the narrow
  format compatibility item, not any live M3/M4 acceptance. See
  `docs/patch-admission.md` and Stage 5 in
  `docs/m3-m4-terra-completion-plan.md`.

### Checkout POC verification update - 2026-10-27

- [~] Disposable PostgreSQL 18 migration and focused integration now pass:
  migration `0032`, 12 passed across session access and baseline producer
  schema, one upstream warning. The test collision was fixed with a distinct
  synthetic owner, keeping the pinned mock commit. Evidence:
  `docs/evidence/checkout-poc-postgres-rerun.xml`.
- [~] Real loopback API plus browser workbench acceptance against a second
  disposable database passed 12 Playwright tests. The synthetic incident was
  created, persisted, cancelled and reloaded; verification gates remained
  missing. Evidence: `docs/evidence/checkout-poc-workbench-disposable.xml` and
  desktop/mobile screenshots. This proves local wiring, not GitHub identity,
  fixture source acquisition, execution or trusted verification.
- [~] Broader independent DB suite passed 111 tests on a third disposable
  PostgreSQL cluster: confined baseline worker, preparation/delivery, patched
  materialization, verification and evidence journals. Migration `0032` passed;
  cluster removed. Evidence: `docs/evidence/checkout-poc-independent-integration.xml`.
- Intended app DB remains unchanged and revision unreadable. `.env` contains
  duplicate API URL entries: first API role can read repository grants; second
  collector role cannot, and is the effective value. No migration-owner URL is
  configured. GitHub App private key, local owner UUID, and approved repository
  list are also absent, so real fixture consent/source acquisition remains
  blocked. M3/M4 remain open. See the full report and structured result in
  `docs/evidence/checkout-poc-test-report.md` and
  `docs/evidence/checkout-poc-disposable-acceptance.json`.

### Checkout POC update - 2026-10-27

Disposable PostgreSQL 18 was initialized on loopback and migrated to code head
0032; its temporary cluster and roles were removed. The PostgreSQL integration
attempt exited 1 (11 passed, 1 failed): the explicit checkout consent case
collided with another test using the same fixed synthetic repository/commit and
hit the intended immutable-connection conflict. The test now uses a distinct
synthetic commit. The rerun after that test-only isolation fix is pending.
Focused local suite rerun: 304 passed in 2.43s. Intended DB remains unchanged;
API/workbench intake was not run. M3/M4 remain open. See
`docs/evidence/checkout-poc-test-report.md`.

## Current focus - core repair orchestration, 2026-10-26

- [~] Checkout POC recovery: Task 2 now has one consistent, opt-in `checkout/`
  source root across grant admission, authenticated selection, patch context,
  patch/candidate checks and publication. The repository form defaults this
  path off; a separate checkbox is required. Local evidence:
  `docs/evidence/checkout-poc-final-tests.xml` (304 passed), Ruff and targeted
  mypy passed. The latest local browser run
  passed 4 synthetic session tests; build, lint and typecheck passed. PostgreSQL
  18 is running, but no migration-owner URL is configured; the actual revision
  is unreadable to either runtime role and the 0032 tables are absent. Ports
  8000/3000 are stopped. No database migration, authenticated intake, live
  source acquisition, provider receipt, seven-gate verdict or M3/M4 completion
  is claimed. See `SHIP_STATUS.md` and the POC report for the exact blocker and
  next task.

- [~] Ship mode: see `SHIP_STATUS.md` for the candidate baseline, loopback-only
  deployment commands and open release blockers. The local API environment
  template now names its token, owner and repository list. Synthetic config
  validation passed; no fresh deployment or reachable local endpoint was observed.
  `main` lacks the workbench; select and review an immutable release revision.

- [~] T2 live baseline authorization now requires a current-access callback and
  rechecks it before submission and collection. A revoked callback after a
  submission intent leaves a sticky unknown outcome and no provider request.
  RED `m3-t2-live-auth-red.xml` (1 failed); GREEN unit
  `m3-t2-live-auth-green.xml` (8 passed) and disposable PostgreSQL
  `m3-t2-authorization-focused.xml` (28 passed, one upstream warning). Ruff and
  targeted mypy passed. No live execution or milestone completion is implied.

- [x] Baseline driver deadline regression: a pending wait that consumes the
  remaining polling budget no longer starts an additional collection pass.
  RED `docs/evidence/m3-t2-deadline-red.xml`: 1 failed; GREEN
  `docs/evidence/m3-t2-deadline-green.xml`: 6 passed. Targeted Ruff and mypy
  passed. This bounds new polls, not an already in-flight provider request.
  Source/launcher composition and live runtime qualification remain open.

- [~] T1 initial baseline contracts: retained reproduction is reloaded and bound
  to its target, top-level test and assertion marker before dispatch; one bounded
  driver maintains the lease and the terminal operation is journaled. Synthetic
  delivery/recovery covers matched and invalid baselines. Disposable PostgreSQL:
  `docs/evidence/m3-t1-baseline-final.xml` 34 passed; unit evidence
  `docs/evidence/m3-t1-driver-unit.xml` 26 passed; targeted Ruff/format and mypy
  passed. T1 is not a live repair or a complete launcher/source handoff.
  **L1 complete:** 36 baseline worker/preparation/delivery DB tests, 14 dispatch
  DB tests and 27 driver/inspection unit tests passed; see `docs/evidence/m3-l1-*`.
  Next: Terra T2. M3/M4 remain open.

- [x] Terra/Luna development allocation and switch prompts documented in
  `docs/m3-m4-model-routing.md`; `docs/m3-m4-active-handoff.md` tracks the current
  packet. Luna L1 is complete; next: Terra T2. This is sequential developer-model routing;
  application Nemotron configuration and M3/M4 acceptance remain unchanged.

- [x] Current researched M3/M4 handoff for GPT-6.1 Terra:
  `docs/m3-m4-terra-completion-plan.md`, with official references, actual gaps,
  staged implementation/acceptance, deployment checks and a copyable prompt.
  `docs/evidence/m3-m4-terra-handoff-snapshot.json` fingerprints code and evidence.
  This completes the documentation request, not M3/M4.

- [~] Confined baseline provider/controller and produced-report delivery now
  compose the durable journal with admitted dispatch and protected collection.
  RED: four failures for the absent controller; GREEN: four disposable-PostgreSQL
  mocked-provider cases passed in `m3-confined-baseline-worker.xml`, covering
  submit/collect/restart, pending/unknown no-repeat and TEST delivery rejection.
  Targeted Ruff and mypy passed. Retained-reproduction loading, the heartbeat
  driver and production-shaped acceptance/recovery were subsequently added;
  full launcher/source wiring and remaining negative cases remain open.

- [~] Baseline durable producer: research and ordered design in
  `docs/m3-baseline-runtime-research-draft.md`. Migration0032 adds bounded,
  append-only preparation and receipt tables. Disposable PostgreSQL evidence:
  `m3-baseline-schema-red.xml` (1 failed before migration) and
  `m3-baseline-schema.xml` (2 passed, one upstream deprecation warning),
  covering upgrade, role grants, foreign key and nonempty downgrade denial;
  `m3-baseline-schema-final.xml` passed 13 schema and baseline-delivery tests.
  The baseline journal now retains/restores measured preparations and signed
  receipt carriers under the current fences and connects to the durable confined
  backend. Synthetic PostgreSQL evidence: 43 passed in
  `m3-baseline-producer-final.xml` (including existing replay producer tests),
  and 26 passed in `m3-baseline-producer-fenced.xml` after strengthening intent
  validation; each had one upstream deprecation warning. The worker factory,
  durable delivery and application migration remain pending. No live execution
  or receipt is claimed.

- [x] Reject measured baseline plans in the ordinary prepared baseline provider:
  it lacks the durable premeasurement and confined collector those plans require.
  RED: 1 failed (`m3-baseline-measured-provider-red.xml`); GREEN: 29 focused
  tests (`m3-baseline-measured-provider.xml`), Ruff and targeted mypy passed.
  The baseline-specific durable measured/confined provider remains open.

- [x] Patch-generation preflight rejects source text the current diff
  admission cannot represent (CR or NUL) before model budget
  reservation or inference. RED: 2 failed (`m3-patch-source-preflight-red.xml`);
  GREEN: 45 focused tests (`m3-patch-source-preflight.xml`), Ruff, formatting and
  targeted mypy passed. The former missing-final-LF rejection is superseded by
  the support below. CRLF support remains open.

- [x] Missing-final-LF source patch support: produce the standard newline marker,
  validate marker position and apply it against exact original bytes. RED: one
  failed (`m3-patch-no-final-newline-red.xml`); GREEN: 56 focused tests
  (`m3-patch-no-final-newline.xml`), Ruff and targeted mypy passed. These local
  checks do not establish remote execution or advance M3.

- [!] Latest live M3 attempt: used standing user authorization for one fresh,
digest-pinned image import after independently verifying Docker Hub's manifest.
Local schema advanced 0027 to 0031; runtime received only SELECT/INSERT on the
new baseline/materialization tables. The corrected request omitted destination
tag and was accepted as operation `01a17900-0b82-7006-9584-77d718afd5fa`, then
failed during registry pull with HTTP404 and no image. PostgreSQL recovery
verified the terminal operation/event chain. The old digest also still returns
HTTP200 directly from Docker Hub. This disproves the destination-tag change as
a sufficient fix; exact provider-internal cause remains unconfirmed. No repeat
was made. Ready support packet: `docs/m3-nebius-import-support.md`; evidence:
`docs/evidence/m3-runtime-import-failure-support.json`. Billing was not returned.
No repository code, inference or GitHub write ran. M3 remains open for a qualified
runtime, independent trusted receipts and seven real gates; a failed import is
not a rejected repair journey.

- [x] Live-diagnostic follow-up: retain only terminal failure class/upstream HTTP
status/error hash, preserve original observation times on cached recovery, and
validate strict finite polling bounds before DB/provider actions. RED: six
failed/11 passed in `m3-live-diagnostics-red.xml`. GREEN: 37 selected unit tests,
12 disposable-PostgreSQL tests, Ruff/format and targeted mypy passed; one upstream
deprecation warning. Evidence: `docs/evidence/m3-live-diagnostics-unit.xml` and
`docs/evidence/m3-live-diagnostics-postgres.xml`. These are local regression tests.

- [~] Task 2 — safe diagnostics, one-shot adapter, durable journal and
operator controller/CLI implemented; provider/runtime acceptance remains open.
Inspected
`contree-sdk==0.3.6`: high-level `images.import_from()` polls before returning
and its start method has timeout/rate-limit retries. The opt-in REST adapter
requires a durable claim before one POST, persists a valid 201 operation UUID
before polling, and allows bounded GET-only collection. Migration0031 and
`ImageImportJournal` retain sticky source-digest claims, safe diagnostics,
known operations, terminal results and integrity-checked event order. The
operator controller resumes only a known operation with GET; the CLI is
default-off and requires `--live` for a provider call. RED:
`docs/evidence/m3-image-import-journal-red.xml` isolated provider rejection
being excluded by the original DB state constraint (four restart/binding tests
passed). GREEN: seven disposable-PostgreSQL importer/journal tests passed and 30
related unit tests passed. Controller recovery added two tests; the final
combined PostgreSQL selection passed 12 tests with one upstream deprecation
warning, and the selected unit suite passed 32. Ruff check/format and targeted
mypy passed. Evidence: `docs/evidence/m3-import-controller-final.xml` and
`docs/evidence/m3-import-controller-unit.xml`. Earlier RED/GREEN journal evidence is
preserved in `m3-image-import-journal-red.xml` and
`m3-image-import-journal.xml`. The old index observation retained
only `ApiStatusCodeError`; its status/request ID/operation ID cannot be
recovered. The SDK digest-target-tag issue remains a plausible, unconfirmed
cause; the new adapter omits the tag. Local adapter/journal composition is
tested, but no qualified runtime admission/deployment trust or live provider
outcome is established. No live import was attempted in that local slice; see the latest live attempt above. Do not
launch repository code or treat a provider UUID as runtime qualification. See
`docs/m3-luna-recovery-plan.md`, `docs/confined-runner.md` and
`specs/contracts.md`.

- [x] Task 1 — clean replay semantic correction, 2026-10-26. RED reproduced
2 failures / 8 passes in `tests/unit/test_candidate_workspace.py`: clean
selected unpatched `x=1` while candidate used patched `x=2`, with differing
workspace hashes. The selector now uses a separately rebuilt patched workspace
for both candidate and clean; phase journals/operations remain distinct. GREEN:
unit 10 passed; focused disposable-PostgreSQL materialization/replay 24 passed,
1 upstream deprecation warning; Ruff/format/mypy passed. Evidence:
`docs/evidence/m3-clean-replay-dispatch-focused.xml` and
`docs/authorized-materialization.md`. This local correction is not live replay
or M3 acceptance. Task 2 is currently partial; details are in
`docs/m3-luna-recovery-plan.md`.

- [x] Authorized source-to-workspace handoff (historical status retained; its
clean-replay statement below was superseded by Task 1),
2026-10-26. The internal auth broker now fetches only current-consent manifest
paths and validates each returned Git blob/SHA256/length. The worker composition
uses this handoff for baseline and patched workspace materialization. A found
phase-selection defect is fixed: CLEAN_REPLAY now receives a fresh archive of
the original source plus unchanged reproduction test; CANDIDATE receives the
patched archive. **SUPERSEDED:** that clean archive was unpatched and the runner
never applied the patch afterward. Task 1 now independently rebuilds candidate
and clean from pinned source/test and applies the retained patch; see newer
evidence above. The source-broker acceptance remains valid. Original tests:
candidate workspace unit10passed; full unit812
passed; contract227passed; disposable PostgreSQL collection/materialization14
passed, all exit0. Ruff/format/mypy passed. Evidence:
docs/authorized-materialization.md and
docs/evidence/authorized-source-materialization-focused.xml.
The unit/contract/PG assertions are local/fake-transport tests; live source
acquisition is separately evidenced below. Nebius executions, trusted signed
receipts, seven gates, and a demonstrated repair journey remain open.

- [x] Live authorized source fetch through the M3 worker and inspectable source
manifest, 2026-10-26. Connected `Idk507/maf_ds_agent` at
`08d828835fcb0cada16aca45c721ad0075e0c70e`, consented to bounded remote tests,
then one `.env.worker` collection tick fetched only `pyproject.toml` through the
auth broker. Worker exit0 `PROCESSED`, durable checkpoint `TRIAGING` v4; stored
manifest digest verified and bound to the pinned run/repository/commit. No source
execution, inference, sandbox command or GitHub write. Evidence:
`docs/evidence/m3-live-source-acquisition.json`.
- [x] Source manifest is now visible in the workbench Evidence tab as bounded
metadata only; source bytes are never rendered. Local validation: targeted
workbench2passed, session bridge1passed, production build passed. Seven gates
remain MISSING on this source-check run; no M3 repair acceptance follows.

- [x] Local confined measured runner/collector and durable candidate/clean
recovery: implementation2fca083. Latest backend acceptance covers1470distinct
collected tests exactly once:1021unit/contract and150+150+149Postgres tests,
zero failures/errors/skips. Ruff/format274files,mypy137sources,secret scan pass.
The monolithic600second attempt did not finish; preserve that result. Wrapper
fcc8e41 now exposes a bounded timeout(default900seconds). All grouped DBs/roles
were disposable and cleaned. Evidence:docs/evidence/confined-checks.json.

- [!] Live runtime preparation: corrected Docker digest import failed HTTP404,
operation01a173a3-0a88-765e-91e1-7a4a476328da; no resultimage. Earlier missing
scheme failure is also retained. No automatic paid retry, inference or GitHub
write. Billing was not returned. See docs/confined-runner.md for exact source
and limitations. Current catalog UUID is not verified OCI provenance.

Follow-up 2026-10-26: one multi-platform OCI index digest attempt returned SDK
`ApiStatusCodeError` without an operation UUID; exact HTTP status was not
retained. Read-only image inventory found no new image. No retry was made. This
does not establish a runnable image or trusted capabilities. Evidence:
`docs/evidence/pinned-image-import-index-attempt.jsonl`,
`docs/evidence/pinned-image-import-index-observation.json`, and
`docs/evidence/pinned-image-import-index-discovery-v2.json`.

- [ ] Complete baseline/patch/candidate/clean orchestration and workbench handoff
against a qualified pinned runtime; capture all seven actual gates. Then exact
human approval, real idempotent PR and hidden variation evaluation. M3/M4 remain
open; M2 fixed fixture accepted, M5 deployment/submission open. No further runner
hardening round is scheduled; prioritize this vertical feature journey.

- [x] Accepted baseline-to-patch-to-verification queue handoff and exact
candidate archive packaging: PATCHING is opt-in, membership/consent-fenced and
uses a sticky bounded model request; candidate source hunk application is
in-memory, manifest/context/patch-bound and keeps the retained test unchanged.
Local acceptance: 1,037 unit/contract tests, 39 launcher/candidate tests and six
disposable-PostgreSQL patch-worker tests all passed; see docs/patch-worker.md and
docs/evidence/patch-worker-*.xml. This does not materialize a candidate remotely,
execute it, generate gates, verify a repair, or close M3/M4.

- [x] Candidate/clean phase-specific durable workspace custody: migration0030
separates immutable candidate and clean upload intents, known operations and
measurements under the current patch, consent, lease and VERIFYING fence. Local
focused disposable-PostgreSQL acceptance: two tests passed with exit 0 in 6.04s
(`docs/evidence/patched-materialization-focused.xml`); the three-case rerun also
exercised one-POST known-operation recovery through the fixed materializer.
Remote measurements remain explicitly pending.

## Historical durable live materialization, 2026-10-25

- [x] Implementation554bf3d: original-source/new-test upload, pre-POST durable
intent/budget, immutable known operation and measured result, fenced recovery.
One live inert upload/readback succeeded:2files/36bytes; no test code executed.
Acceptance:1436 backend tests passed,zero failures/errors/skips,527.75s,exit0;
988 unit/contract;9 focused PG. Ruff/format270files,mypy135sources,secret scan
pass. UI/dependencies unchanged; previous audits/browser evidence retained.
Source:docs/materialization.md; evidence:docs/evidence/materialization-checks.json.
Initial event-allowlist and duplicate-test-name failures retained as RED archives.

Current kernel diagnostics found default root RW/seccomp0/NoNewPrivs0, then proved
root setup supports CPU/memory/PID cgroups. An unsigned confined diagnostic
observed child uid/gid1000,caps0,read-only root,seccomp2,NoNewPrivs1,fork/root-write
denial,CPU100000/100000,memory128MiB,pids16,tmpfs16MiB/256inodes. This supersedes
any suggestion that guest kernel confinement is unsupported. It does not
establish all22controls or deploy a production workload launcher.

Next critical work: finish/test confined measured workload launcher, OCI-source/
prepared-environment/collector bindings, baseline/patch/candidate/clean replay and
all gates. M3/M4 remain open,including actual exact human-approved PR and hidden
evaluation. M2 fixed fixture remains accepted; M5 open. Three diagnostic VM
operations accompanied the one upload; billing not collected. No inference or
GitHub write. Application DB migrations/grants unchanged; tests used disposableDB.

## Historical authenticated review and scoped publication - 2026-10-25

- [x] Implementationb26e8c3 connects session/CSRF/exact human review, durable
receipt recovery, one-repository/two-permission App token minting and existing
approval-bound publisher. Workbench checks displayed diff SHA256; approval and
draft PR creation are separate explicit actions. App keys excluded from Git;
local key reference configured,publication activation unchanged/default-off.
Acceptance:1418 backend tests passed,zero failures/errors/skips,541.64s,exit0;
979 unit/contract;9 focused PostgreSQL;6 session/review browser;9 workbench browser
with1 existing opt-in real API skip. Ruff/format263files,mypy131sources,UI lint/
types/build,dependency audit and secret-value scan pass. Mobile screenshot
visually reviewed. One upstream backend warning and color-env browser warnings
remain. See docs/evidence/session-publication-checks.json and
docs/authenticated-approval.md. No live model/sandbox/GitHub API call or write.

M3/M4 are NOT complete: actual admitted materialization/measured collector/live
repair gates, exact subsequent human review/real PR and hidden evaluation remain.
M2 fixed-fixture contingency remains accepted; M5 remains open. No application
DB migration/grants/public deployment was performed. Next critical dependency is
actual prepared workspace and independently evidenced runner/collector identity;
a provider UUID or signing key alone cannot establish those facts.

## Historical source archive packaging - 2026-10-25

- [x] Implementation155e3f6 packages the exact original manifest subset with Git
blob/SHA256/length verification, deterministic USTAR and bounded wire/member sizes.
Negative tests cover content drift, missing/extra files, ancestors and long paths.
Acceptance:1393 backend tests passed,zero failures/errors/skips,499.38s,exit0;
963 unit/contract passed; Ruff/format258files,mypy128sources,secret-value scan pass.
Evidence:docs/evidence/source-archive-checks.json. One upstream warning remains.
No provider calls,charges or remote writes. This is packaging,not remote upload
or complete-checkout/attestation proof. M3/M4/M5 remain open; M2 fixture unchanged.
Next:durable remote materialization and independently measured saved workspace,
then full baseline/patch/replay gates and approved publication/deployment.

## Historical concrete prepared baseline provider - 2026-10-25

- [x] Concrete NebiusBaselineProvider replaces the interface-only resolution gap,
implementation80d544f. Stable plan/execution/tree/image/runner/configuration and
retained reproduction bindings are checked without construction I/O. Baseline
claims filter by configured run ID plus REPRODUCING; unrelated jobs are untouched.
Context managers close REST clients; live dispatch remains explicitly opt-in.
No prepared facts, collector identity or production verdict is invented.

Acceptance:1382 backend tests passed,zero failures/errors/skips,468.36s,exit0;
952 unit/contract passed;11 provider unit cases passed. Concrete provider composes
with authenticated collection/triage and actual REST serializer using fake HTTP.
Ruff/format256files, mypy127sources, lock/dependency audit/secret-value scan pass.
See docs/evidence/concrete-baseline-checks.json and docs/baseline-worker.md.
One upstream deprecation warning remains. UI code/dependencies are unchanged;
previous browser acceptance is historical. No live calls, charges or remote writes.

Production-ready remains false. Next critical task is actual trusted materializer/
prepared-image and collector deployment/bindings, followed by baseline receipt ->
patch -> candidate/clean replay -> mandatory seven-gate acceptance. The adapter
consumes independently established facts; it does not establish them or install
an automatic production registry. Application database migration/grants and live
runtime wiring remain deliberate deployment work, not claimed by local tests.
M2 fixed-checkout contingency remains accepted; M3/M4/M5 exits remain open,
including exact human approval, write brokerage/live PR and hidden evaluation.

## Historical baseline queue/dispatch focus - 2026-10-25

- [x] Local reproduction-to-baseline handoff and durable admitted submission:
e78ea60/a061648. Authenticated triage queues REPRODUCING atomically; collection
workers cannot steal those jobs. Baseline worker resolves an operator-prepared
workspace, reserves budget and records immutable submission binding before POST.
Restart/timeout/concurrency do not repeat submission; saved JUnit is mandatory.
- [x] b742a76 isolates migration smoke tests without deleting submission ledgers
or weakening rollback protection. Workbench explains TRIAGING/REPRODUCING pending
states and preserves missing verification gates; mobile screenshot reviewed.

Final acceptance:1371 backend tests passed,zero failures/errors/skips,471.58s,
exit0. Real REST-serializer focused16passed22.59s; migration15passed19.22s.
Auth browser4passed; workbench9passed/1 opt-in real API skip. UI lint/typecheck/
build, ruff/format254files, mypy126sources, lock and dependency audit pass.
See docs/evidence/baseline-worker-checks.json and docs/baseline-worker.md.
Previous full1370pass/1 migration-reset failure retained, never claimed green.
One upstream deprecation warning remains. No cloud calls/charges/remote writes.

Next: actual trusted materialization/prepared-image and measured collector wiring,
then admitted baseline receipt -> patch -> candidate/clean replay -> mandatory
seven-gate acceptance. Prepared workspace provider is an internal deployment
port; no default production registry or public execution endpoint is installed.
Actual source/image/configuration/assessor/collector bindings cannot be inferred
from expected hashes or image UUIDs. Migration0028 was applied only to disposable
test databases; application database/worker grants need deliberate local setup.

M2 fixed-checkout contingency remains accepted. M3 live full repair/verification,
M4 exact human approval/live PR/hidden evaluation and M5 deployment/submission
remain open. This work is not a claim that the complete demo is ready.

## Historical authenticated triage focus - 2026-10-24

- [x] Local authenticated collection-to-triage worker handoff, implementation
4917e5c. Current user/installation/consent check via auth broker precedes existing
budgeted inference journal. Worker receives no GitHub or vault credentials.
Explicit triage/inference/cost flags required; default remains no I/O/inference.
Fake-provider acceptance retains reproduction and stops at REPRODUCING; revoked
consent prevents inference and completed-job polling makes no second model call.

Acceptance:1357 backend tests passed,zero failures/errors/skips,454.73s,exit0;
focused PostgreSQL12passed27.55s; unit/contract941passed5.19s. Ruff/format250files,
mypy124sources, lock, dependency audit and configured-secret-value scan pass.
See docs/evidence/auth-triage-checks.json and docs/authenticated-triage.md.
One upstream deprecation warning remains. No UI source/dependency changes; prior
browser acceptance is historical. Auth API8000 restarted without access logs.
No live inference, sandbox execution, paid call, remote write or deploy occurred.

Next critical dependency: admitted baseline materialization/collection with actual
trusted source/image/configuration and assessor/collector key bindings. Existing
PreparedImageBinding/CapabilityAttestation cannot be invented from expected hashes
or image UUIDs. Live triage remains unverified; collection-only DB role is not a
triage deployment role. Follow the dedicated restricted grants/startup guide.

M2 fixed-checkout contingency remains accepted. M3 full repair/seven-gate live
acceptance, M4 exact human approval/live PR/hidden evaluation, M5 deployment and
submission remain open. Reproduction proposal is not a verified repair. No
milestone exit criteria or publication approval requirements were weakened.

## Historical collection focus - reconciled 2026-10-24

Implementation 3f5704f adds the authenticated collection broker, isolated worker
launcher and selected-file acquisition under the original registered grant.
Full backend regression:1335passed,zero failures/errors/skips,499.37s,exit0.
This full run predates the dependency-only pytest/certifi updates; post-update
unit/contract922passed6.54s and focused PostgreSQL evidence are recorded in
collection-worker-checks.json. Ruff/format/mypy/lock and dependency audit results
are recorded there. See docs/authenticated-collection.md for safe startup.

- [x] Authenticated intake-to-collection-to-TRIAGING handoff, including current
membership/consent and lease/version fences. Live small-file read retained one
context file/source manifest at exact pinned SHA; no inference/sandbox/write.
README metadata-only and missing-file INCONCLUSIVE results are preserved.

M2 fixed-checkout contingency remains accepted. M3 authentic seven-gate replay
and integrated repair worker, M4 session-bound approval/live PR/hidden evaluation,
and M5 deployment/submission remain open. No milestone checkbox is closed by
collection acceptance. Repository selection currently pins the default-branch
SHA; explicit branch/commit selection remains follow-up work.

Next: incident-driven bounded relevant-file selection and triage/repair worker
handoff on a small real incident, then authentic runner/verifier acceptance.
The live acceptance incident explicitly requested collection only; no repair
or VERIFIED claim may be inferred from reaching TRIAGING. Approval/publication
requires exact independently authenticated human authority and explicit writes.

### Latest demo increment - implementation a79a994

- [x] Incident/traceback references select at most16 approved relative files
before network acquisition, preserving the registered grant and bounded fallback.
Full final PostgreSQL1346passed447.25s,zero failures/errors/skips,exit0, after
pytest/certifi remediation. Unit/contract932passed; auth browser4passed;
workbench7passed/1 opt-in API skip. Ruff/format249/mypy124/UI lint/typecheck/lock
pass. Audit has no known vulnerabilities; configured-secret-value scan passes.
See docs/evidence/demo-context-checks.json and docs/demo-runbook.md.

Next critical task supersedes the earlier path-selection item: integrate the
admitted triage/baseline/patch/replay worker on the tiny checkout incident.
Production trust bindings, exact human approval/live PR, hidden evaluation and
public deployment remain open. Demo is not complete. Local API8000 started;
web restart with temporary config was rejected by automatic approval policy.
No bypass, paid call or external write occurred in this increment.

## Historical focus snapshot � reconciled 2026-10-23

Implementation `0042c9d` adds the bounded GitHub publisher, exact Git text/tree/
commit construction, approval-bound controller and immutable result recovery.
`7c88d10` corrects the test's expected sanitized PostgreSQL permission denial.
Latest full local evidence: `docs/evidence/m4-publisher-final-postgres.xml`,
**1234 passed**, zero failures/errors/skips, 446.58s, exit 0. Ruff and formatting
(224 files), strict mypy (111 sources), scoped credential-pattern and diff checks
pass. `docs/evidence/m4-publication-checks.json` records the exact JUnit checksum.

M2 remains accepted within the fixed-checkout contingency. M3 remains open for
authentic seven-gate production, admitted baseline/materialization and the full
worker/UI journey. M4 now has a locally tested actual REST publisher and durable
PR result journal, beyond its approval/intent policy. Live approved publication
and hidden evaluation remain open; M4 is not complete. M5 packaging/deployment/
submission remain open. Authentication was reassigned to this workstream on 2026-10-23; see tasks/plan.md.

The publisher loads the exact reviewed diff from retained evidence, reloads
trusted human permission/approval/current consent before every POST, checks actual
Git object hashes, creates only a new deterministic branch and draft PR, and
recovers matching remote objects after uncertain responses. It never executes
repository code on the host, force-pushes, merges or changes the target branch.
Results/event/checkpoint commit atomically; cancellation is never reopened.
Test transport cannot become real PR evidence. Test ports and all human/gate
identities in this regression are synthetic. No external write or paid call ran.
See `docs/github-publication.md` and `docs/implementation-log.md`.

Next critical task: authentic deterministic seven-gate production and admitted
small-fixture worker integration. Production signer/OCI/configuration assessment
and teammate-owned human identity integration remain prerequisites for live
VERIFIED acceptance. Then obtain exact current approval and explicit write
authorization for one tiny draft PR, verify retry discovery, and run meaningful
hidden evaluation. Preserve the original milestone exits; local contracts alone
cannot close them. No public approval route or automatic writer was enabled.

## Status conventions

`[ ]` not evidenced; `[x]` verified by committed change and test artifact; `[!]` blocked; `[~]` working but not acceptance-ready (replace symbols manually when appropriate). A task is complete only when its acceptance test has been actually run and evidence logged in `docs/implementation-log.md`. Track owner, commit, observed execution date and blocker there. Critical path is M0 -> M1 -> M2 -> M3 -> M4 -> M5.

## M0 — Day 1–2, Oct 12–13: Platform viability (stop/go)

- [~] First code unit: bounded Nebius catalog/completion probe, offline negative tests and Windows setup. See implementation log; live inference, CI and clean-clone acceptance remain pending. Changes are local and uncommitted.
- [ ] Register on Devpost; confirm eligibility and rules. Acceptance: project draft exists in account.
- [ ] Apply Nebius program credits; verify account key is private. Acceptance: console or API usage visible, never print key.
- [~] Live catalog + one Nemotron completion passed on 2026-10-15 (HTTP 200, 22 input / 27 output tokens). Sanitized report and trace: m0-live-inference-attempt.json. Cost unknown; provider request ID not captured; merge/complete M0 acceptance pending.
- [~] One live synthetic sandbox probe passed on 2026-10-15: Python 3.12.13, UID/GID 1000, loopback only, no credential environment, correlated terminal compute confirmed (m0-live-sandbox-attempt.json). CPU/memory/PID/read-only-root and deletion/retention guarantees remain unverified; arbitrary repository execution stays disabled.
- [ ] Verify Tavily key or SDK access for actual runtime call. Acceptance: search returns source URLs.
- [~] Authorized live README fetch passed through ReplayForge for Idk507/maf_ds_agent at 08d828835fcb0cada16aca45c721ad0075e0c70e. CLI access metadata reports admin/push capabilities; separate read-only installation and exact token scopes remain pending. See m1-live-github-checks.json.
- [ ] Create repo skeleton and OSS license. Acceptance: clean clone and CI smoke.
**Gate:** stop broad implementation if no viable Nemotron inference or isolation design is available; resolve blockers first.

Local evidence update (2026-10-12): the fixed remote sandbox probe, typed
contracts, cancellation handling and offline negative tests are implemented.
The observed suite is 66 passing tests, with lint, format, strict types, lock
and wheel build checks passing. See `docs/implementation-log.md` and
`docs/sandbox-smoke.md`. No M0 live acceptance box is complete: the sandbox
CLI reports missing configuration, and no cloud execution was authorized or
performed. The probe supports trusted synthetic inputs only; production runner
capabilities remain unverified. Changes are local and uncommitted.

Additional local evidence (2026-10-12): curated Tavily documentation queries,
sanitized source contracts and an offline-first smoke CLI are implemented.
The full suite now has 110 passing tests (44 new research tests); lint, format,
strict types, lock validation, wheel build and isolated imports passed. See
`docs/tavily-research.md` and `docs/evidence/m0-tavily-tests.xml`. Live Tavily
access and M3 authentic agent-path acceptance remain unverified. No live M0
checkbox is completed by these offline tests.

## M1 — Oct 14–16: Control plane + agent loop

- [~] Pydantic schemas and enums: local RunState, stages, artifact references and action budgets validated; full agent/API contracts and durable integration remain pending. See implementation log.
- [~] Postgres/Alembic checkpoint, event outbox and fenced job leases: real local process-death, rollback, concurrency and recovery tests passed. Three expired collection claims now atomically close the run as INCONCLUSIVE with LEASE_EXHAUSTED; cancellation and audit rollback tested. Full domain schema, later-stage failure routing and merged acceptance remain pending. See m1-exhaustion-checks.json.
- [~] FastAPI run creation, GET and cancellation: loopback-only bearer authentication, repository UUID scope and real DB tests passed. Redacted incident reports now commit atomically with intake; owner, checksum, expiry, idempotency and rollback tested. Repository consent resolution, rate limiting and production auth remain pending. See m1-incident-checks.json.
- [~] Finite SSE replay pages: Last-Event-ID reconnect returns unseen persisted events in real DB/API tests. Continuous streaming/UI reconnect and deployment acceptance remain pending.
- [~] GitHub pinned snapshot: bounded acquisition and provenance tests pass; authorized live README fetch/hash passed on a pinned maf_ds_agent commit (m1-live-github-checks.json). Excluded secret files are omitted without blob fetch while content admission remains denied. Opt-in encrypted source subsets now pass round-trip, binding, tamper, owner, expiry and transactional PostgreSQL tests (m1-encrypted-snapshot-checks.json). Bounded active/historical key rotation and restart reconstruction now pass tests (m1-key-rotation-checks.json). Production key provisioning/recovery, complete replay packaging, least-privilege installation and full live worker acceptance remain pending.
- [~] Redactor/context collector: sanitized bundles persist atomically with hashed checkpoint references; owner/expiry/checksum API reads and rollback tested with PostgreSQL. Bounded approved-root dependency identities and aggregate digest now persist with source-manifest binding; restart and legacy-artifact tests passed (m1-dependency-provenance-checks.json: 377 tests, 57 PostgreSQL cases). Discovery, complete retention and later-agent graph integration remain pending.
- [~] LangGraph collection recovery, scoped loader and bounded polling tested with PostgreSQL. Metadata source manifests now commit atomically with context/checkpoint/job completion and expose owner-scoped verified reads. Polling has bounded ticks, idle waits, cooperative stop and no automatic exception retry (m1-durable-worker-checks.json). Opt-in sealed snapshot storage and keyring loader integration passed within 371 tests, including 55 PostgreSQL scenarios (m1-key-rotation-checks.json). Explicit offline-default worker CLI, loopback runtime-role guard and cooperative signals now pass startup/stop/failure PostgreSQL tests (m1-worker-startup-checks.json: 391 tests, 61 PostgreSQL cases). Production key provisioning/recovery, purge, service supervision, full graph/live worker acceptance and action reconciliation remain pending.
**Gate:** fixture run reaches TRIAGING with durable trace and controlled outcome.

## M2 — Oct 17–20: Real execution and repair

**Written milestone exit: COMPLETE for the existing fixed-checkout contingency
(2026-10-19).** Every criterion in milestones.md's M2 acceptance section is
mapped to observed evidence in `docs/evidence/m2-final-exit.json`. The current
exit run passed 18 tests with zero skips and verified committed live-artifact
checksums. This does **not** close the broader production implementation rows
below, authorize arbitrary repositories, or issue VERIFIED. Proceed to M3
evidence presentation/trust work within the explicit fixture boundary.

- [~] SandboxBackend supports the fixed probe and separate fixed-checkout contingency runner; real inferred baseline, Git-applied candidate and clean replay have passed. The general repository capability gate still requires 22 assessed controls (m2-runner-admission-checks.json). Production assessor/key, real capability evidence, complete general adapter and API/metadata denial acceptance remain pending.
- [~] Fixed pytest-file command planning and typed bindings now pass offline injection/scope/artifact/stage/budget tests (m2-command-plan-checks.json: 417 tests total). Plans cannot authorize execution. Strict modify-only Python unified-diff admission now passes source/baseline/test binding, path, format and size negatives (m2-patch-admission-checks.json: 447 tests, 61 PostgreSQL cases). Remote dispatch, git apply --check/application and executable evidence remain pending; atomic baseline reservations are evidenced below.
- [x] Fixed checkout baseline: the real inferred regression failed for duplicate charging on the original fixture commit in a remote sandbox, with no setup error. Original source/tree and unchanged test identities are captured in m2-checkout-e2e/report.json and committed in 7cf4349. Hidden-oracle evaluation is not claimed.
- [x] Nemotron hypothesis/repro generation with schema validation: real inference generated the runnable checkout regression, which failed for the intended duplicate-charge assertion remotely. Real inferred patch applied with git apply and passed in two fresh executions with unchanged test/source identities (2026-10-19, m2-checkout-e2e/report.json; committed 7cf4349). This is fixture acceptance, not a production VERIFIED verdict.
- [~] Bounded unauthenticated JUnit inspection now rejects setup/import/syntax/skip/count/hash/target mismatches and qualifies an exact assertion marker (m2-baseline-inspection-checks.json: 469 tests, 61 PostgreSQL cases). Explicit Ed25519 receipt signature/correlation and actual-report binding now pass offline forgery/freshness/execution/tree/origin negatives (m2-runner-receipt-checks.json: 491 tests). A match still cannot authorize PATCHING; Append-only baseline action/receipt journal now passes restart, concurrent replay, owner/lease/version, retention, rollback and exhausted-budget evidence tests (m2-baseline-journal-checks.json: 502 tests, 71 PostgreSQL cases). Atomic baseline intent + one-command debit, version increment and budget audit now pass concurrent replay, rollback, owner, cancellation, lease, version, budget and completed-action tests (m2-dispatch-reservation-checks.json: 509 tests, 78 PostgreSQL cases). Bounded unverified provider-operation recovery metadata now passes restart, concurrent replay, unique operation binding, owner/lease/version/cancellation, zero-budget, rollback, permission and corruption checks (m2-operation-journal-checks.json: 534 tests, 93 PostgreSQL cases). No external dispatch is enabled. Production signer, live provider lookup/polling and submission controller, reducer acceptance, live runner admission and genuine baseline failure remain pending.
- [x] Fixed checkout inferred candidate: allowed-path diff checked/applied with git, then passed the unchanged regression in separate candidate and clean-replay sandboxes; tree identities match. Committed patch/test/report artifacts: 7cf4349, m2-checkout-e2e/. Scope is the fixed visible fixture; hidden-oracle/holdout acceptance is not claimed.
- [~] Action ceilings plus durable 900-second active-time and $2 estimated-spend budgets validate and fail closed. Exhaustion atomically records BUDGET_EXHAUSTED, transitions INCONCLUSIVE and closes the lease (historical m2-budget-exhaustion-checks.json: 638 tests). Model request/operator-estimate/configured-timeout reservation is now evidenced below. Actual provider pricing/usage, absolute-time reconciliation and sandbox dispatch accounting remain unverified; this budget layer does not authorize external actions.
- [x] Request-bound production-controller inference reservations: exact outbound body SHA256, model/endpoint, 1200-token profile, configured timeout and operator cost declaration now commit with the existing sticky intent and atomic call/time/estimate debits before provider submission (3c8e2b3). Missing/mismatched policy prevents submission; exhaustion closes INCONCLUSIVE; concurrency, rollback, failure/restart and oversized-response negatives pass. Evidence: m2-model-budget-final-postgres.xml, 765 passed, zero skips. This is configured-timeout accounting and an operator estimate, not absolute wall-time enforcement or verified billing.
- [x] Known-operation read-only recovery controller: owner-scoped journal ID, active lease and version fencing bind one bounded REST GET; terminal states append transactionally, restart skips HTTP, and unknown submission never resubmits. Commit `b4c9b9b`; `m2-operation-recovery-postgres.xml`: 788 passed, zero skips, 148.40 seconds, exit 0. HTTP is synthetic in these tests; live production admission, submission, signed report delivery and polling-worker scheduling remain pending. See `docs/operation-recovery.md`.
**Gate:** actual buggy fixture transitions through reproduced failure into candidate tested patch.

- [x] Restart-safe signed baseline delivery (`6ee1a71`): migration 0015 retains bounded JUnit bytes atomically with the authenticated receipt; owner/expiry/digest checks guard private reads. Delivery resumes after acceptance rollback, reconciles concurrent completion, rejects conflicting redelivery and reuses the existing authenticated reducer. Evidence: `m2-baseline-delivery-postgres.xml`, **802 passed, zero skips**, 132.64 seconds, exit 0; Ruff lint/format and strict mypy passed. Synthetic signing authority tests contracts only; production collector/signing and assessed runner integration remain open. See `docs/baseline-delivery.md`.

- [x] Opt-in durable collection-to-triage worker handoff (`7c43858`): context/checkpoint and next-stage queue commit atomically; stage-scoped claims isolate collection from triage; successful reproduction retention closes its job atomically. Uncertain requests cannot repeat after restart. Evidence: `m2-triage-worker-postgres.xml`, **791 passed, zero skips**, 138.43 seconds, exit 0; Ruff lint/format and strict mypy passed. Inference uses synthetic HTTP in these tests. Default collection remains inference-off; remaining remote execution and full graph acceptance stay open. See `docs/triage-worker.md`.

Fixture-contingency gate observed on 2026-10-19: generated regression baseline
exit 1, inferred Git-applied candidate exit 0, independent clean replay exit 0.
All three use the same source commit and test digest; candidate/replay tree
hashes match. See `docs/m2-checkout-acceptance.md` and
`docs/evidence/m2-checkout-e2e/report.json`. Path/command denials prevent network
submission and emit sanitized audit records. This completes the standalone
fixed-fixture M2 exit demonstration, not general repository or durable worker
acceptance. Production capability/signing evidence and graph integration remain
open; no VERIFIED verdict or PR authorization is issued.
Final full local suite with disposable PostgreSQL: 718 passed, zero skips,
one upstream warning (`m2-checkout-postgres-tests.xml`); lint, format and strict
types passed. At that observation the new work was uncommitted; the closure
commits below now retain the fixture implementation and its artifacts.

Closure update (2026-10-19): `uv run python -m scripts.check_checkout` now
independently checks the saved real fixture artifacts and returns
`M2_FIXTURE_ACCEPTED`, exit 0, without cloud use. Digest/source/image/tree and
operation-ID tampering, absent tests, setup faults and terminal-state changes
are rejected. The CLI produces INCONCLUSIVE for invalid generated syntax before
sandbox dispatch. Transactional baseline acceptance and its continuation into
the one-shot patch controller are implemented; reserved, freshly authenticated
remote evidence is required, and invalid reproduction closes INCONCLUSIVE.
No synthetic contract signature is claimed as live production evidence.

**Current boundary:** the fixed-fixture M2 exit criteria pass. Full production
M2 remains open: actual capability/signing evidence, generic remote dispatch,
its polling-worker integration, and actual model usage/elapsed-time reconciliation
are not provided by the fixture contingency. Production-controller request and
declared-budget binding is evidenced below. Do not promote remaining items to complete
or manufacture a production VERIFIED verdict. The next deployable/demo work
is M3 evidence presentation; the next general-runner prerequisite is a trusted
assessed runner/collector configuration.

Closure validation: **746 passed, zero skips**, one upstream warning, 92.23s
(`m2-closure-exit-handling-postgres.xml`); Ruff lint/format and strict mypy passed.
Local commits: `15d131e` (durable baseline reduction/continuation and actual
process-exit classification), `7cf4349` (fixture admission/integrity checks and
captured live evidence). No push, merge, deployment or cloud call this attempt.

Subsequent M2 validation (2026-10-19): **765 passed, zero skips**, one upstream
warning, 100.07s (`m2-model-budget-final-postgres.xml`), Ruff lint/format and
strict mypy passed. Commit `3c8e2b3` closes the local model request/declared-cost/
configured-timeout reservation gap; migration 0013 is required for the new
intent metadata. No cloud calls or remote writes occurred. Actual elapsed-time
and usage reconciliation, live pricing, assessed runner capabilities/signing,
general remote dispatch and its polling-worker integration remain open.

Local M2 persistence evidence (2026-10-18): one-shot patch inference reservation
and admitted-candidate retention now pass real disposable PostgreSQL restart,
duplicate denial, ownership, rollback and migration checks within 708 passing
tests (`m2-patch-journal-final-tests.xml`). This does not complete the gate:
model request/spend/time binding, controller integration, admitted remote patch
application and the correlated baseline/candidate replay remain pending.

### Baseline timeout reservation evidence — 2026-10-19

- [x] Reserve the baseline command's full planned timeout atomically with its command count. Commit `6f18eb2`; migration 0014 records `reserved_seconds`, preserving historical unknown values as NULL. Insufficient time closes INCONCLUSIVE without a partial debit or dispatch intent; duplicate reconciliation does not debit twice, and audit failure rolls back.

Validation: `m2-sandbox-time-postgres.xml` records **769 passed, zero skips**,
one upstream warning, 105.71 seconds, exit 0. Focused checks: 29 passed;
pre-fix regression: 3 failed (`m2-sandbox-time-red.xml.gz`, lossless capture).
Ruff lint/format (146 files), strict mypy (77 files), diff checks and targeted
credential-value scanning passed. No cloud calls or remote writes occurred.
This closes requested-time reservation only; assessed runner/collector signing,
general dispatch, worker integration and measured usage reconciliation remain open.

## M3 — Oct 21–23: Verification and experience

- [x] Prepared-image Nebius REST backend, offline acceptance (2026-10-22):
  exact prepared image/OCI/plan/execution/tree bindings, capability checks,
  network-disabled one-use POST, owned status/cancellation, explicit live opt-in
  and TEST_TRANSPORT provenance. Real adapter/controller composition prevents
  duplicate HTTP on restart. Source was concurrently checkpointed in `d56714e`.
  Contract: **21 passed** (`m3-prepared-backend-contract.xml`); initial focused
  database composition: **1 passed** (`m3-prepared-dispatch-focused.xml`). Final
  full database regression: **1026 passed**, zero failures/errors/skips, 289.65s,
  one upstream warning, exit 0 (`m3-prepared-backend-postgres.xml`), including the
  successful and timed-out HTTP/restart paths. Global Ruff lint/format (186 files),
  strict mypy (93 files), diff and scoped credential-pattern checks passed.
  Formatted the now-committed smoke.py whitespace without behavior change.
  Initial full run: 1025 passed and one existing crash-test child-process timeout;
  unchanged isolated and final full runs passed. Failed report preserved in
  `m3-prepared-backend-first-run.xml.gz`; no deadline/assertion was weakened.
  The transient cause was not reproduced. No live API/cloud calls or remote
  writes; authentication unchanged. Materialization and JUnit export/retention
  remain open: the disposable command cannot expose its guest JUnit file after
  completion. No live VERIFIED/M3 closure claimed. See `docs/prepared-nebius-backend.md`.
- [x] One-shot admitted replay dispatch controller, contract acceptance
  (2026-10-22): migration 0020 retains per-phase submission claims before backend
  I/O and globally unique provider operation bindings afterward. Current scope,
  owner/lease/version/cancellation, exact reserved plans, signed capabilities and
  backend identity are checked; live ports additionally require explicit
  authorization. Concurrent/restarted calls cannot repeat submission; uncertain
  outcomes stay sticky. Added bounded audit event vocabulary after the initial
  focused tests exposed its missing database allowlist entries. Retained focused
  evidence: **21 passed**, zero skips (`m3-replay-dispatch-focused.xml`, completed
  before the interruption). Final current-tree regression: **1009 passed**, zero
  failures/errors/skips, 315.38s, one upstream warning, exit 0
  (`m3-replay-dispatch-postgres.xml`), base `399a424` plus this change. Ruff lint,
  strict mypy (92 files), changed-file formatting and scoped credential-pattern
  scans passed. The unrelated smoke.py whitespace edit is preserved. All backend
  calls used a labelled fake port and ephemeral assessment keys; no cloud request
  or remote write occurred. No production prepared-workspace backend is installed;
  real materialization, polling/cleanup, collector configuration and live M3 gates
  remain pending. See `docs/replay-dispatch.md`.
- [x] Immutable replay-pair intent and atomic accounting (2026-10-21): migration
  0019 and ReplayJournal reserve exact candidate/clean plans and distinct action
  identities against current checkpoint/baseline/consent/fence. Both commands and
  full 120-second requested time commit once with the intent and budget event;
  exhaustion closes INCONCLUSIVE without partial debit. Delivery now requires
  the exact retained reservation. Runtime update/delete are denied. Fixed an
  observed duplicate-delivery race without weakening transactional fencing; a
  deterministic interleaving test covers it. Focused PostgreSQL: **28 passed**,
  zero skips, exit 0 (`m3-replay-reservations-focused.xml`). Full regression:
  **988 passed**, zero failures/errors/skips, 243.39s, one upstream warning,
  exit 0 (`m3-replay-reservations-postgres.xml`), base `76840a2` plus this change.
  Ruff lint, strict mypy (91 files), changed-file format/diff and scoped
  credential-pattern checks passed. The unrelated smoke.py trailing-space edit
  remains untouched. No cloud calls or remote writes. This reserves intent only;
  assessed admission, actual submission/polling, collector and live seven-gate
  acceptance remain open. See `docs/replay-reservations.md`.
- [x] Durable candidate/replay receipt delivery (2026-10-21): internal worker
  receiver binds current source/repository/patch/test and accepted baseline,
  authenticates both reports using database time, and atomically retains exact
  plans/receipts/JUnit bytes in the private evidence bundle. Duplicate restart
  and concurrent delivery commit once; conflicting evidence, stale workers,
  cancellation, revoked consent and audit rollback are rejected. Authentic
  failing results remain evidence and never manufacture VERIFIED. Focused real
  PostgreSQL acceptance: **13 passed**, zero skips, exit 0
  (`m3-replay-delivery-focused.xml`). See `docs/replay-delivery.md`.
  Final full regression from base `3315bca` plus this increment: **973 passed**,
  zero failures/errors/skips, 217.31s, one upstream AnyIO warning, exit 0
  (`m3-delivery-m4-approval-postgres.xml`). Ruff lint, strict mypy (90 source
  files), changed-file formatting and credential-pattern checks passed. Global
  formatting still has the preserved unrelated trailing space in smoke.py:97.
  No dependencies/UI changed; no cloud requests or remote writes occurred.
- [x] Candidate/clean-replay report qualification core (2026-10-21): separate
  signature purpose, exact planned operation/tree/report binding, exit-zero
  regression presence and strict JUnit outcome checks. Pair validation requires
  identical immutable inputs and distinct baseline/candidate/replay operations.
  Tiny synthetic focused acceptance: **81 passed**, zero skips, exit 0
  (`m3-replay-receipts-focused.xml`). Full disposable-PostgreSQL regression:
  **940 passed**, zero skips, one upstream warning, 198.07s, exit 0
  (`m3-replay-receipts-postgres.xml`), tested from base `27c854e` plus this change.
  Ruff lint and strict mypy (87 files) pass; changed-file formatting/diff checks
  and credential-pattern scan pass. Repository-wide formatting/diff checks found
  a concurrent unrelated trailing-space edit in `services/runner/smoke.py:97`,
  left untouched. Initial negative-test data reused its original digest; corrected
  before this final full run. No dependency/UI changes, cloud calls or remote
  writes. This is authenticated protocol testing with ephemeral test keys,
  not deployed collector evidence. Durable candidate delivery, scheduling and
  live gate production remain pending; see `docs/replay-receipts.md`.
- [ ] Clean replay in independent fresh runner. Acceptance: image/source/test digests recorded.
- [~] Mandatory deterministic gate evaluator: authenticated core `f1b7acf` now requires seven architecture gates, signed run/source/patch/test/image/configuration context, intact manifest bytes and independent baseline/candidate/replay identities. Unsigned records return GATES_SATISFIED with no authority. Forgery/tamper/context/omission negatives passed within 830 tests (`m3-gates-postgres.xml`). Live producer deployment and live end-to-end acceptance remain pending; no live VERIFIED result is claimed. See `docs/verification-gates.md`.
- [~] Manifest hashing, artifact access control and retention: `d62d607` adds atomic private bundles, owner/lease/version/consent checks, integrity-checked restart reads, authenticated manifest/download endpoints and fixed 24-hour read expiry. Final 845 tests passed with zero skips (`m3-evidence-store-postgres.xml`); runtime mutation/deletion and unauthorized/expired/tampered downloads are denied. Physical purge, backup retention, encryption-at-rest deployment and full M3 integration remain pending. See `docs/evidence-storage.md`.
  Checkpoint-bound evaluation now reloads private artifact bytes under current
  owner, worker fence, version, stage and consent checks; expected context comes
  from the checkpoint plus trusted operator image/configuration. Thirteen small
  synthetic PostgreSQL cases passed (`m3-evidence-evaluation-focused.xml`), including
  forged signatures, changed patch/test identities and expired/tampered evidence.
  Standalone evaluation leaves checkpoint/events unchanged; durable acceptance is recorded below.
  Full regression: **858 passed, zero skips**, one upstream warning, 171.81s,
  exit 0 (`m3-evidence-evaluation-postgres.xml`); Ruff lint/format and strict mypy passed.
- [x] Durable authenticated verdict journal and private read API: migration 0017,
  signature/actual-byte revalidation inside the committing transaction, exact
  owner/lease/version/consent binding, hashed private verdict, atomic checkpoint/
  event/job completion and restart-safe exact duplicate reconciliation. Focused
  acceptance: **44 passed**, zero skips, exit 0 (m3-verdict-focused.xml), including
  31 journal/API scenarios and 13 existing evaluation cases. Runtime update/delete,
  forged/stale evidence, wrong owner and rollback/lease expiry are covered. No live
  producer or VERIFIED repair is claimed; see docs/verification-journal.md.
  Full disposable-PostgreSQL regression: **889 passed, zero skips**, one upstream
  warning, 192.93s, exit 0 (`m3-verdict-postgres.xml`); Ruff lint/format (161 files),
  strict mypy (82 files), scoped secret and diff checks passed. No cloud use.
- [x] On-demand research broker and citation timeline: migration 0018 persists
  sticky query intent, run-level search/time/declared-spend budgets, private
  hashed reports and RESEARCH_RETAINED events. Triage consumes citations only as
  untrusted context. One explicitly approved live lookup on 2026-10-21 returned
  two sources / one usage credit (m3-live-research.json). Archive hash and timeline
  rendering pass without another request. Provider ranking was not version-exact;
  the record is advisory and does not prove a diagnosis. See docs/m3-acceptance.md.
- [x] Local Next.js workbench: actual recent-run discovery, incident intake,
  persisted timeline, cancel/reload, candidate diff, gate matrix and SHA256-checked
  text artifact previews. Server-only API bearer and closed loopback BFF; no mock
  statuses ship in the app. The real API/database browser journey passed;
  rejected-candidate rendering uses explicitly synthetic contract evidence.
  Local-only scope; no public auth/deployment or live VERIFIED repair is claimed.
- [x] Browser finite-SSE replay reconnects with last validated ID, bounded backoff
  and deduplication; interrupted delivery preserves cursor. Error/missing/loading
  states, keyboard-native controls and mobile overflow were checked. Final browser
  harness: 7 passed, zero skips, 20.5s (m3-web-browser.xml); production build, UI
  lint/typecheck and npm audit (zero known vulnerabilities) passed.
**Gate:** judge can inspect a complete verified or rejected outcome in UI.

**M3 status (2026-10-21): NOT CLOSED.** Local UI/research/reconnect acceptance
passes, but required live seven-gate clean replay still lacks the trusted producer,
assessed runner configuration/image binding and correlated signed reports. The
existing fixed-fixture replay is not promoted to production VERIFIED. Physical
retention/deployment storage guarantees remain open. See docs/m3-acceptance.md.
Retained full backend evidence at 65bccad: 905 passed, zero skips, suite time
191.980s (m3-workbench-research-postgres.xml). It was not redundantly rerun for
this frontend-only/retained-evidence update; current Ruff/mypy and browser checks
passed. Exactly one approved Tavily lookup ran; no inference, sandbox execution,
remote repository write, merge or deployment occurred.

M3 local validation update (2026-10-20): Ruff lint/format (157 files), strict
mypy (81 files), targeted credential-value scans and Git diff checks passed.
The full disposable-PostgreSQL suite passed 845 tests in 164.43 seconds, exit 0,
with one upstream AnyIO warning. M2 fixture acceptance remains intact. No cloud
calls or remote writes occurred; production VERIFIED, UI and PR authority are
not implied by these primitives.

M3 implementation evidence (2026-10-22, base f5f1c54): explicit saved-image
JUnit export now passes owned-image/status/report-size/retention-policy negatives.
The default disposable template is preserved; saving filesystem state changes the
canonical plan hash. Full local PostgreSQL regression: **1041 passed**, zero skips,
300.91s, exit 0 (`m3-junit-export-postgres.xml`); focused contracts: 69 passed.
Ruff lint/format and strict mypy pass. No live execution or VERIFIED claim.
Trusted producer, materialization/orchestration and assessed live seven-gate
acceptance remain pending; M3 stays open. Whole-filesystem retention and lack of
physical deletion guarantees are documented in docs/prepared-nebius-backend.md.

- [x] Repository-scoped advisory outcome memory (2026-10-22, base f1a25d5):
  durable accepted records recall across restart with owner/repository/policy/
  consent/expiry/integrity bounds; triage includes cards inside the existing
  hashed request/context budget and completed recovery makes no duplicate call.
  Full disposable-PostgreSQL suite **1057 passed**, zero skips, 303.33s, exit 0
  (`m3-memory-postgres.xml`); Ruff lint/format and strict mypy pass. Existing
  per-run recovery is preserved. This is structured historical outcome recall,
  not semantic learning, longer retention, live accuracy or M3 completion.
  See docs/memory.md; the source-informed harness follow-up is recorded below.

- [x] Source-informed bounded collection/triage harness (2026-10-22, base
  d5cf18e): combined fair scheduling, cooperative shutdown, finite steps/waits,
  durable restart/uncertain-request handling and CLI inference/cost opt-in.
  Small real-PostgreSQL/mock-provider handoff and failure/restart cases pass;
  full regression **1074 passed**, zero skips, 333.06s, exit 0
  (`m3-harness-postgres.xml`). Ruff lint/format and strict mypy pass. The runnable
  portion reaches REPRODUCING; admitted execution, signed report production and
  live seven-gate acceptance remain pending. M3 remains open. Source rationale,
  commands and boundaries: docs/agent-harness.md.

- [x] Durable known-replay observation collection (`c949e1e`, 2026-10-22):
  bounded GET-only report/process collection, exact plan/operation correlation,
  live lease/version/consent fencing, private atomic retention/audit, checksum/
  expiry checks and restart without HTTP. Pending/terminal race and concurrent
  terminal delivery reconcile; audit rollback and immutable runtime role pass.
  Full local PostgreSQL regression **1104 passed**, zero skips, 373.37s, exit 0
  (`m3-replay-collection-postgres.xml`); Ruff lint/format and strict mypy pass.
  Observations remain unsigned and cannot authorize verification. M3 stays open
  for independent workspace/image assessment, trusted receipt production and
  live seven-gate acceptance. See docs/replay-collection.md.

## M4 — Oct 24–26: External write and benchmark

- [x] Exact human review is bound to the immutable source commit, patch SHA256,
  target branch, run/repository identity, reviewer authorization, expiry and
  one-use nonce through the session approval/journal flow. Disposable PostgreSQL
  acceptance: 9 passed (`docs/evidence/m4-final-approval-binding.xml`); exact and
  tampered-hash browser cases: 2 passed
  (`docs/evidence/m4-final-review-browser-20261028.xml`). This validates local
  synthetic review flow, not a real approved PR.
- [~] One-use GitHub PR publisher: actual REST adapter/controller and durable
  result recovery pass local contracts at 0042c9d/7c88d10 (1234 full backend cases).
  Live acceptance remains pending: retry creates exactly one real approved PR.
  See docs/github-publication.md. Mocked lost-response PR discovery passed
  (`docs/evidence/m4-final-mocked-github-idempotency.xml`); no external write
  was performed and the checkout POC excludes a real PR.
- [ ] Incident B aggregation fixture. Acceptance: hidden oracle identifies truth.
- [ ] Incident C concurrency fixture. Acceptance: repeated deterministic race reproduction.
- [~] Evaluation inventory/accounting and read-only `/evaluation` panel are
  implemented. Current denominator: 0 attempts (one fixture available but not
  run, three cases/holdout unavailable); rates null. Combined API/browser: 14
  passed. No benchmark outcomes or hidden-oracle results exist; report:
  `docs/evidence/m4-evaluation-status.md`.
- [ ] Security test suite: prompt injection, repo traversal, malicious patch, Tavily poison, SSRF, runner escape policy. Acceptance: zero accepted forbidden actions.
- [ ] Trace, token cost, error dashboards. Acceptance: single trace correlates incident to artifact.
**Gate:** one fully approved PR and evaluation report; at least one unsuccessful/inconclusive case shown honestly.

## M5 — Oct 27–30: Submission

- [ ] Deploy with public stable URL and demo-only safe accounts. Acceptance: independent browser can complete approved demo flow.
- [~] Public repository with license, reproducible setup, architecture and limitations. Owner-approved Apache-2.0 was published to `main` at `ce9f8cfa1ea2c8c04d460876ed923c9e95e24eed`; GitHub reports SPDX `Apache-2.0`. Clean-clone acceptance remains pending.
- [ ] Record sub-3-minute public YouTube demo with authentic evidence. Acceptance: playback and visibility verified in anonymous browser.
- [ ] Draft Devpost description: inspiration, what it does, how built, challenges, accomplishments, learned, future work, NVIDIA/Nebius/Tavily usage. Acceptance: all required fields complete.
- [ ] Verify track, working hosted URL, open-source repo, NVIDIA runtime call, feedback and YouTube URL. Acceptance: checklist screenshot or documented manual audit.
- [ ] Submit by Oct 30, 2026, 10:30 PM IST (confirm the displayed Devpost cutoff). Acceptance: Devpost submission shows completed status and public project.
- [ ] Establish health checks and budget to remain online through Dec 15 judging. Acceptance: uptime/credit watchdog configured.
**Gate:** publicly accessible, compliant, tested submission.

## Kill-switch and contingency decisions

If runner isolation is not ready by Oct 17, reduce scope to a *trusted synthetic benchmark-only* remote runner and explicitly constrain accepted repositories to fixed fixtures; never fall back to arbitrary local execution. If reproduction cannot be achieved by Oct 20, freeze UI work and concentrate on one verified checkout case. If GitHub write permission cannot be safely obtained by Oct 25, ship reviewable patch artifacts with a clearly marked PR integration limitation; do not claim full feature completion. If Nebius credits are low, disable speculative multi-agent calls, use one supported NVIDIA model and cached deterministic fixtures; live user actions must still call Token Factory. If B/C are unstable by Oct 26, demonstrate A thoroughly and publish truthful benchmark gaps.

## Final acceptance ledger template (not current status)

| Gate | Expected evidence | Observed result | Commit / artifact | Date |
| --- | --- | --- | --- | --- |
| Live NVIDIA on Nebius | request ID + model + timestamp | Pending | — | — |
| Sandbox isolated | policy negative test + runner log | Pending | — | — |
| Baseline reproduced | original failure signature | Pending | — | — |
| Patched clean replay | regression and existing suite | Pending | — | — |
| Approval-gated PR | exact digest + PR URL | Pending | — | — |
| Deployment accessible | public health/demo screenshot | Pending | — | — |
| Devpost submission | public submission URL | Pending | — | — |

## GitHub authentication workstream — planned 2026-10-23

User has reassigned authentication implementation to this workstream. The earlier
teammate ownership statements describe the prior arrangement; the new plan is
`tasks/plan.md` with proposed ADR `docs/adr/014-github-authentication.md`.
No authentication code or live login is claimed by this planning increment.

- [x] A: explicit auth settings and bounded mocked GitHub transport (51e4343,
  43 focused/auth and 1277 full backend cases; auth-foundation-checks.json).
- [x] B: browser-bound one-use OAuth/PKCE and durable opaque sessions
  (51e4343, same full local evidence; provider/human identities synthetic).
- [x] C: session principal/CSRF and owner-filtered private API/SSE/artifact
  composition, preserving local mode (638feb6). Full local backend: 1299 pass,
  zero skips, auth-session-final-postgres.xml; see auth-session-checks.json.
- [~] D: current user/installation repository discovery, exact-commit consent,
  UUID mapping and owner disconnect implemented; real GitHub acceptance pending.
- [ ] E: authenticated exact review and scoped installation write-token broker.
- [~] F: login/logout/session/repository UI implemented; auth browser3 pass,
  local browser6 pass/1 opt-in real-API skip. Lint/types/build pass. Actual human
  GitHub login and separated-role startup acceptance remain pending.
C/D local contracts are accepted within synthetic-provider scope. No real
credentials, paid calls or external writes were used. Next: session-derived exact
review and reduced installation-token brokerage, then configured human login.
Authentication completion is separate from seven-gate/M4 evaluation acceptance.

Latest local continuation (2026-10-23): 638feb6 adds session/repository API and
Next.js integration. Full backend1299 pass, zero skips,417.46s. Earlier current-
focus statements about pending session integration/teammate ownership are
superseded. M3/M4/M5 exits remain open; see auth-session-checks.json.

2026-10-23 local auth setup: independent keys and a new dedicated PostgreSQL
database/three restricted roles prepared in ignored .env. Migration0026 and actual
separated-role startup plus anonymous /auth/me and /runs401 passed with temporary
synthetic App configuration; no OAuth call. First disposable attempt used a wrong
migration URL format and was cleaned; corrected URL passed. Existing databases
untouched. See docs/evidence/auth-local-setup-checks.json and docs/github-app-setup.md.
Remaining external step: user registers/installs the App and privately configures
Client ID/secret, then completes browser consent. Actual login remains unverified.

2026-10-23 live GitHub login smoke: user supplied App client settings privately.
Validated configuration and restricted-role startup; enabled local GitHub mode.
Live callback initially rejected standard OAuth iss parameter. RED regression
proved valid exact issuer was rejected; allowlisted iss with exact provider check
before journal consume/code exchange. Wrong issuer/suffix remain denied; legacy
no-issuer callback remains supported. RFC9207 section2.4 consulted (rfc-editor.org).
Focused auth_app/session_access regression21pass,1281deselected,21.71s,exit0;
Ruff/format240files and strict mypy119sources pass. No full1299 rerun for narrow fix.
Fresh browser login visibly showed Idk507; user had already authorized the App.
Integrations read returned no visible installations. Signed out; browser login
screen and database revocation of all created user sessions confirmed. No repository
connected/executed, no PR/write, no inference/sandbox/research charge. Provider token
exchange/user/installations reads occurred. Callback queries/secrets not retained
in evidence. Sanitized screenshots/report in docs/evidence/auth-live-*. Live
repository acceptance remains blocked on App installation/current visible access.
User must install replayforge-ai on only maf_ds_agent, then retry login/discovery.
Windows uv npm launch requires cmd /c; corrected setup guide. Development Next
server generated transient rules/type paths; these are excluded from this change.

2026-10-24 onboarding acceptance: [x] bounded large-account page contract and
explicit refresh/error recovery; [x] automatic default source pin and prefilled
intake handoff, observed in synthetic browser tests. [ ] updated actual user-tab
selector acceptance (blocked browser automation); [ ] full M3/M4 exits.

2026-10-24 user feedback follow-up (a6250b2): repository selection now uses
searchable radio rows, page-specific retry, and fresh consent per source. Local
auth browser4 pass; workbench7 pass/1 opt-in skip; build/lint/types pass. See
auth-picker-checks.json. Actual workbench sample is CREATED/queued,zero worker
attempts. Next priority: authenticated source-broker-to-worker handoff, then full
M3 runner/verifier progression; reviewer/write brokerage follows verified evidence.
Page2 provider metadata returned50 valid entries; intermittent UI failure is not
claimed reproduced. Actual user picker confirmation remains pending. M3/M4 open.

### Verification binding improvement — 2026-10-28

- [x] GateEvidence now requires a fixed phase label, image/configuration IDs,
  source/patch/workspace binding and a content-addressed artifact. The four
  execution gates require unique operation UUIDs and execution IDs. Signed
  payload v2 supersedes v1; seven-gate policy is unchanged.
- [x] Focused verifier tests: 36 passed; evidence
  `docs/evidence/m3-phase-bound-gates-final.xml`. Ruff, format, and targeted
  mypy pass.
- [~] Fresh disposable-PostgreSQL verification-journal rerun stopped at the
  harness's secure administrator prompt in this noninteractive session. It was
  interrupted before role/database creation; no DB changed. Prior 31-pass
  journal evidence predates schema v2, so fresh PostgreSQL integration
  acceptance is still pending.
- [~] This does not add the production producer. Durable phase journal loading,
  exact external operation correlation, separate phase config/workspace refs,
  assessor/collector key custody, and actual signed phase receipts remain open.
  Synthetic signer tests are not live verification.

### Schema-v2 verification journal — 2026-10-28 correction

- [x] Re-ran the schema-v2 verification-journal integration suite on a separate disposable PostgreSQL 18.6 loopback cluster. Existing harness completed cleanup; cluster stopped. **31 passed, 0 failed, 0 skipped**, exit 0. JUnit: `docs/evidence/m3-phase-bound-verification-journal.xml`. Intended application DB was not used or modified.
- [~] Migration 0032/0033, the billable retained Nebius preparation, live runtime qualification, checkout repair replay, production gate producer, and genuine seven-gate acceptance remain open. See `docs/evidence/m3-checkout-end-to-end-acceptance.md`.

### M3 autonomous engineering continuation — 2026-10-28

- [x] Direct read-only checks: API role, image journal writer and migration owner connect to `rf_auth_local_d448de3d7a19` on PostgreSQL 18.6. Current revision `0031`; local head `0033`; one prior failed OCI attempt/three retained events; no pytest preparation attempt. Writer grants remain SELECT/INSERT plus the five scoped attempt UPDATE columns only. Evidence: `docs/evidence/m3-environment-db-preflight-20261028.json`.
- [x] Created a protected custom-format backup outside the repository; ownership and ACLs preserved, archive identified the intended DB, and a disposable restore passed with revision `0031` and valid journal hashes. Backup: `%LOCALAPPDATA%\ReplayForge\backups\replayforge-rf_auth_local_d448de3d7a19-owned-20261028T010717Z.dump`; SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. Evidence: `docs/evidence/m3-database-backup.json`.
- [x] Rehearsed migrations `0032`/`0033` as the migration owner on a disposable restored DB after mirroring only the actual schema grant there. Disposable revision `0033`; new baseline tables present; journal writer accepted `UPLOAD_INTENT` and rejected `UNSAFE_KIND`. This does not migrate the intended DB.
- [~] Intended DB migration remains at `0031` pending scoped authorization. No migration or role change was applied to it. Exact operation and rollback guards are in `docs/evidence/m3-checkout-end-to-end-acceptance.md`.
- [x] Implemented schema-v3 phase-specific verifier bindings. 39 focused unit tests pass; 91 related PostgreSQL integration tests pass; 31 verification-journal integration tests rerun after v3 purpose update. Ruff, format and targeted mypy pass. Evidence: `docs/evidence/m3-phase-bound-gates-v3.xml`, `docs/evidence/m3-phase-binding-persistence.xml`, `docs/evidence/m3-phase-binding-verification-journal-v3.xml`.
- [~] Production phase-journal loader/signer is still missing. The workflow has no independent durable EXISTING_SUITE execution; operation UUIDs are not bound to provider journals. No live signed gate exists; M3/M4 remain open.
- [x] Fresh workbench build, lint and typecheck pass. Fresh synthetic session-mode Playwright suite: 6 passed, 0 failed/skipped. Desktop/mobile screenshots, JUnit and loopback checks are in `docs/evidence/m3-environment-release-checks-20261028.json` and adjacent evidence files. Real OAuth/session and provider behavior remain unverified.
- [~] No paid Nebius operation was submitted. Approval is required for the five wheel uploads plus retained setup spawn; no derived image UUID, runtime qualification, real checkout replay, trusted receipts or seven live gates exist.

### M4 evaluation continuation — 2026-10-28

- [x] Added a declarative case inventory and bounded accounting utility. Command `uv run python scripts/report_m4_evaluation.py` -> exit 0; output `docs/evidence/m4-evaluation-status.json` is explicitly `UNAUTHENTICATED_AGGREGATE`: 1 available fixture, 3 unavailable, 0 attempts, 0 live attempts. Rates are null. No repository code was executed.
- [x] Focused tests: `uv run pytest -q tests/unit/test_benchmark_evaluation.py tests/unit/test_publication_patch.py -k "benchmark or publication_rejects_candidate_that_edits_regression_test" --junitxml=docs/evidence/m4-benchmark-evaluation-unit.xml` -> 8 passed, 16 deselected, exit 0. Ruff, formatting, and targeted mypy passed.
- [x] Added a negative publication-scope test proving local admission rejects a candidate that edits `checkout/tests/test_payments.py`; evidence `docs/evidence/m4-rejected-candidate-policy.xml`. This is synthetic policy evidence, not a live repair rejection.
- [x] Added truthful local demo narration at `docs/submission/demo-narration.md`.
- [~] M4 remains incomplete: no fixture execution/hidden-oracle results, and no real approved PR exists. The new read-only `/evaluation` page displays only the unauthenticated inventory snapshot. M3 remains blocked on operator trust provisioning, intended DB migration authorization, Nebius preparation/runtime qualification, and genuine trusted checkout phases.

### Final hackathon demo and submission acceptance — 2026-10-28

- [x] Controlled four-phase production-verifier acceptance rerun on disposable PostgreSQL 18.6: `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-final-demo-four-phase-20261028.xml --timeout-seconds 600` -> **27 passed**, exit 0. Positive test retained four synthetic phases, all seven PASS gates, signed envelope `sha256:e02873ad16d3056658df148e51c80ce95830ee281de6beccef217a77f90272b3`, independent signature validation, exactly-once VERIFIED transition, restart/concurrency acceptance. This is test-only, not live M3.
- [x] Combined actual local API + Next.js + Playwright path on disposable PostgreSQL: `uv run python -m scripts.test_postgres --web --timeout-seconds 600` -> **14 passed**, exit 0. Includes real local intake/status/cancel/reload plus synthetic evidence/review and read-only evaluation panel. JUnit and desktop/mobile screenshots retained under `docs/evidence/m4-final-api-browser-20261028.xml` and `m4-*.png`.
- [x] Corrected stale browser mocks to answer the now-required `/executions` endpoint. Initial browser run was 7 pass/6 fail due response-validation blocking; six targeted reruns passed, and the subsequent full combined run passed 14/14.
- [x] Exact human-review tests on the disposable DB: 9 passed (`m4-final-approval-binding.xml`). Authenticated review browser: 2 passed for exact binding and tampered patch digest (`m4-final-review-browser-20261028.xml`). Mocked GitHub lost-PR-response discovery: 1 passed (`m4-final-mocked-github-idempotency.xml`); no real PR/write.
- [x] Evaluation unit and rejected-regression-file test: 8 passed, 16 deselected (`m4-final-submission-policy-and-evaluation.xml`). Evaluation page validates the public snapshot as `UNAUTHENTICATED_AGGREGATE`; inventory: 1 available/unexecuted, 3 unavailable, 0 attempts, 0 live, null rates. No fixture code was run.
- [x] `npm run build` passed; `npm run lint` exit 0; `npm run typecheck` exit 0. Focused Ruff, format, mypy and `git diff --check` passed. Redacted source-tree scan examined 1,034 candidate source files: 0 high-confidence secret findings; root `.env` is ignored and not tracked. Marker-only fake PEM strings in test/evidence fixtures were excluded by the scanner's complete-key-block rule.
- [x] Added submission field draft/checklist, known limitations, current public-repository metadata, truthful narration and evaluation panel. GitHub read-only metadata says repository is public but license is null; no local LICENSE exists. No stable public demo URL or published YouTube video is available.
- [~] M3/M4 remain incomplete. No production trust, intended DB migration, derived image/runtime qualification, live current checkout phases, true seven live gates, benchmark attempts/holdout, hosted demo, license choice, video, or real PR. Owner must choose a license and provide/authorize a public demo endpoint; no legal license, deployment, provider operation, or GitHub write was created here.

### M3/M4 critical-path completion continuation — 2026-10-28

- [x] Closed the evaluation audit gap: benchmark report schema v2 now retains counted attempt trace IDs, origin/status, reproduction/oracle state, failure category, evidence refs, model/provider labels, provider-estimated cost when reported, and latency when measured. Attempt rows require trace IDs. The `/evaluation` panel displays those fields but keeps the `UNAUTHENTICATED_AGGREGATE` label. Current inventory remains 1 available, 3 unavailable, 0 attempts; no rates or costs are inferred. Synthetic browser row was only a display contract test.
- [x] Test-first change: first `uv run pytest -q tests/unit/test_benchmark_evaluation.py` -> 6 failed/3 passed because trace IDs were not accepted or retained. After implementation: `uv run pytest -q tests/unit/test_benchmark_evaluation.py --junitxml=docs/evidence/m4-evaluation-trace-accounting-20261028.xml` -> 9 passed, exit 0. One initial Playwright attempt failed on an exact-text locator across a `<br>`; DOM evidence showed trace in the row. Changed the assertion to a row-level locator; `npm test -- tests/evaluation.spec.ts` -> 2 passed. Full disposable API/browser rerun: `uv run python -m scripts.test_postgres --web --timeout-seconds 900` -> 15 passed, exit 0; JUnit `docs/evidence/m4-critical-path-web-20261028.xml`.
- [x] Focused requested M4 security matrix: `uv run pytest -q tests/contract/test_tavily.py tests/unit/test_research_policy.py tests/unit/test_patch_admission.py tests/unit/test_publication_patch.py tests/unit/test_confinement.py tests/unit/test_runner_admission.py tests/unit/test_repository_scope.py tests/contract/test_workspace_measurement.py --junitxml=docs/evidence/m4-security-matrix-20261028.xml` -> 280 passed, exit 0. Coverage includes poisoned/prompt-like research remaining inert, SSRF/disallowed URLs, path traversal and symlink policy, malicious/protected-test patch denial, and runner confinement filters. Disposable DB integration for approvals/publication/research: `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_approval_journal.py --pytest-target tests/integration/test_publication.py --pytest-target tests/integration/test_research_broker.py --evidence-name m4-critical-security-integration-20261028.xml --timeout-seconds 900` -> 45 passed, exit 0. This is local/fake transport acceptance only; no actual PR or external write.
- [x] Web `npm run lint`, `npm run typecheck`, and `npm run build` passed; Next output includes `/evaluation`. Ruff check/format and targeted mypy passed for the Python accounting code. Latest run JUnit and code evidence are retained under `docs/evidence/m4-*-20261028.xml`.
- [x] Fresh read-only M3 prerequisite check: backup hash still matches `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`; Alembic head is 0035; `SET TRANSACTION READ ONLY` verified intended DB `rf_auth_local_d448de3d7a19`, role `rf_migrate_d448de3d7a19`, revision 0031. Updated `docs/evidence/m3-trust-provisioning-and-live-readiness.md`; no DB writes.
- [~] M4 still lacks eligible measured fixture executions, ETL/concurrency fixture sources, approved holdout/oracle, and actual publication acceptance; no actual PR was created. M3 still requires operator-managed KMS/HSM signer and distinct collector/assessor/verifier anchors, a dedicated least-privilege worker DB role, separate authorization for intended DB upgrade 0031->0035, separate authorization for five wheel uploads plus retained spawn, then qualified runtime and genuine checkout phases. No cloud operation, inference charge, database migration, or checkout execution occurred.
- [x] Safe fixture check: `uv run python -m scripts.check_checkout` validated retained M2 observations as `M2_FIXTURE_ACCEPTED` with no failed evidence checks; output explicitly denies execution and verification authority. It executed no fixture and does not increase M4's zero-attempt denominator. Output: `docs/evidence/m4-checkout-fixture-static-check-20261028.json`. Focused evaluation panel rerun preserved attempt trace/category, `TEST_TRANSPORT`, synthetic cost `$0.1700`, and latency `1.25 s`; 2 passed at `docs/evidence/m4-evaluation-trace-panel-20261028.xml`.

### October 29 submission and operational readiness

- [x] Revalidated the protected backup: 127,279 bytes, SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. Confirmed intended database `rf_auth_local_d448de3d7a19` remains `0031`, local Alembic head `0036`, migration owner `rf_migrate_d448de3d7a19` is non-superuser and owns 48 public tables. No intended DB writes.
- [x] Rehearsed complete `0031` to `0036` upgrade on a disposable restore with the actual migration-owner effective identity. Retained 1 image-import attempt and 3 events; both v5 envelope columns present; disposable DB dropped. Evidence details and safe migration command: `docs/evidence/azure-v5-production-operator-configuration.md` and `docs/evidence/m3-database-backup.json`.
- [x] Rechecked Azure resources read-only. No ReplayForge Key Vault, Container Apps host, managed identity, or DB endpoint. Prepared a Premium HSM P-256 v5 trust template, managed-identity host proposal, key-version/JWK inspection command, sign/read custom role, and worker settings. Production trust loader remains v4-only; actual DB is Windows loopback and blocks Azure worker connectivity. No resource creation, signing operation or charge.
- [x] Reconciled the existing Nebius journal read-only: one terminal failed historical OCI import, 3 hash-valid events, and no pytest preparation attempt. Existing request digests and five wheel hashes remain; no upload or setup spawn submitted.
- [x] Fresh presentation checks: `uv run python -m scripts.check_checkout` -> `M2_FIXTURE_ACCEPTED` (retained observations only); `uv run python scripts/report_m4_evaluation.py` -> 1 available, 3 unavailable, 0 attempts, 0 live attempts, unauthenticated aggregate, null rates. `apps/web`: `npm run lint`, `npm run typecheck`, `npm run build` all exit 0; `/evaluation` is built. PNG screenshot dimensions validated.
- [~] M3/M4 and submission remain incomplete. No production trust/worker, intended DB migration, Nebius image preparation, qualified runtime, current checkout execution, trusted live gates, eligible benchmark attempts, hosted demo, owner-selected license, or published video. Exact blockers are in `docs/evidence/m3-checkout-end-to-end-acceptance.md` and `docs/submission/known-limitations.md`.
