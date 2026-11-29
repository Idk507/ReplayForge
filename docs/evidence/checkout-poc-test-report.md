# Checkout POC test report

**Later follow-up:** Authenticated fixture run
`816556c3-4ed0-4c28-aa1b-2a00e4dd6031` reached TRIAGING after a consented
GitHub source read. A sentence-ending period prevented the test file from
being selected in that original manifest; the selector was corrected and
tested, but the historical manifest was not changed. See
[`checkout-poc-recovery.md`](checkout-poc-recovery.md) for commands, hashes,
and remaining runtime and trusted-evidence blockers. This supersedes older
statements below that no fixture run was submitted.

**Observed:** 2026-10-27  
**Purpose:** Check the supplied synthetic checkout fixture against its published GitHub source, record its intended baseline, and determine whether a ReplayForge run can be submitted locally.  
**Scope:** Read-only GitHub inspection and a local pytest run in the fixture repository. No fixture files were changed. No ReplayForge worker, model, sandbox, or PR operation was started.

## Fixture identity and source integrity

- GitHub repository: [`Idk507/replayforge_checkout_poc`](https://github.com/Idk507/replayforge_checkout_poc)
- GitHub repository metadata reports visibility `public` and default branch `main`.
- Read-only `git ls-remote origin HEAD refs/heads/main` returned the same SHA for both refs: `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`.
- The local fixture checkout is on `main` at that same SHA and was clean before and after the test (`git diff --quiet` succeeded).
- Independently fetched GitHub file contents match the Git blob IDs in that commit:

| File | Git blob SHA |
| --- | --- |
| `README.md` | `f3cd2be0fc58337fcdf2e903ffbc6244b3d2f217` |
| `checkout/payments.py` | `bda44d6d38f24469e508bef39921816b6884ae9d` |
| `tests/test_payments.py` | `efbfb597e9816b031a549dac4a2f90294094837a` |

The README identifies this as a deliberately faulty in-memory synthetic payment fixture. It uses no payment gateway, network, database, credentials, or real money. The regression contract requires a repeated nonempty idempotency key and unchanged amount to return the original payment without adding a ledger entry.

## Baseline execution

Command, from `C:\Users\dhanu\Downloads\replayforge_checkout_poc`:

```powershell
py -3.11 -m pytest -q
```

**Exit code:** 1 (expected for the intentionally red baseline).  
**Result:** 1 failed, 5 passed in 0.15s.

The only failing test is `test_retry_does_not_create_duplicate_charge`. The second call returns `pay_0002` while the first returned `pay_0001`; the ledger therefore records a second synthetic payment for the same key. The other five test cases pass. This confirms the advertised defect on the published source commit.

## ReplayForge application submission

**Status: BLOCKED — no application run submitted.** At observation time, TCP checks to `127.0.0.1:3000` (workbench) and `127.0.0.1:8000` (API) both failed. The checked-in `SHIP_STATUS.md` also records both services unavailable and states that required PostgreSQL role/grant setup, migrations, and process startup have not been validated as a fresh deployment.

### Follow-up diagnosis, 2026-10-27

PostgreSQL 18 is running on port 5432. Two configured `REPLAYFORGE_DATABASE_URL` entries use different roles for the same database: the first can read `repository_grants`, while the second cannot. The restricted runtime role cannot read `alembic_version`; the actual revision remains unknown. Migration head is `0032`, but its `baseline_preparations` and `baseline_produced_receipts` tables were not present. A temporary loopback API started using the first role and ephemeral local settings, returned HTTP 200 with `LOCAL_DEVELOPMENT`, and was then stopped. This smoke test did not prove authorized intake or a workbench journey. A separate local contract probe rejected a fixture grant for `checkout/` with `REPOSITORY_PATH_POLICY_DENIED`; several later patch boundaries also restrict source roots to `src/` and `app/`. See [the Luna recovery plan](../checkout-poc-luna-unblock-plan.md) for the ordered fixes.

No baseline job, candidate job, clean replay, receipt, seven-gate result, or run ID was produced by ReplayForge in this test. The fixture's local pytest output is **not** ReplayForge evidence and must not be presented as a verified repair. No Nemotron inference, Tavily lookup, Nebius sandbox request, credential use, database mutation, or GitHub write was needed or made.

## Next steps to unblock the application journey

1. Prepare the selected ReplayForge release checkout and provision the local PostgreSQL database with the documented migration and restricted runtime roles. Keep credentials out of history and tracked files.
2. Apply migrations and verify the database revision and grants on the disposable or intended demo database.
3. Start the API and workbench using the private loopback rehearsal commands in the root `SHIP_STATUS.md`; verify `/health/live` and the UI are reachable before submitting a run.
4. Connect the fixture's exact repository and commit `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1` with explicit execution consent. Confirm the application resolves that exact source SHA.
5. Before attempting a paid or remote execution, confirm the configured runner image is qualified and the execution is isolated. The current ship status documents an unresolved pinned-image registry 404 and unverified trusted receipts/gates. If those preconditions remain unmet, stop and record the concrete rejection; do not treat local pytest or synthetic gates as a substitute.
6. If the admitted workflow becomes available, run one small fixture journey and retain inspectable baseline, patch, candidate, clean replay, receipt, and gate evidence. Do not create a PR for this POC.

## Conclusion

The fixture itself is valid and reproduces its intended baseline defect at the exact public `main` commit. The blocker is now specifically the ReplayForge application path and its runner/evidence qualification, not a mismatch between local and GitHub fixture source. M3 remains unproven by this POC until an actual ReplayForge run and its trusted evidence are persisted and inspectable.

## Follow-up — 27 October 2026

This section supersedes the earlier statement that no path-policy fix exists.
The earlier fixture identity and baseline observation remain unchanged.

### Task 1: PostgreSQL and application rehearsal

Observed without printing URLs or credentials:

- Windows service `postgresql-x64-18` is `Running`; TCP `127.0.0.1:5432` accepts connections.
- `.env` contains two `REPLAYFORGE_DATABASE_URL` entries and no
  `REPLAYFORGE_MIGRATION_DATABASE_URL`; neither setting is present in the
  process environment. The entries target database `rf_auth_local_d448de3d7a19`
  on loopback, through roles `rf_api_d448de3d7a19` and
  `rf_collect_f5138c9bd328`.
- Both roles report `NOSUPERUSER/NOCREATEDB/NOCREATEROLE`. API role:
  `repository_grants SELECT=true`, `INSERT=false`, `alembic_version SELECT=false`.
  Collection role: all three privileges are false.
- The runtime-visible `baseline_preparations` and
  `baseline_produced_receipts` relations are absent. `uv run --no-env-file
  alembic heads` reports code head `0032`; the actual DB revision is unknown.
- No disposable database could be created or migrated because the configured
  runtime roles lack `CREATEDB` and no migration-owner connection is available.
  The intended DB was not changed. Ports 8000 and 3000 were not listening at
  final check. No fresh API start, owner-authorized repository access or intake
  was attempted against the intended DB.
- Independently, `npm run build` exited 0, `npm run lint` exited 0,
  `npm run typecheck` exited 0, and
  `npm run test -- --config=playwright.auth.config.ts session.spec.ts` exited 0
  with 4 passed. These browser tests use synthetic intercepted responses; they
  do not establish live API/database access; JUnit output is
  `apps/web/test-results/auth-results.xml`. The pre-existing modified
  `apps/web/next-env.d.ts` was restored byte-for-byte after the build.

### Task 2: consistent, explicit `checkout/` admission

The fixed path vocabulary now recognizes `checkout/`; an authenticated
connection receives it only when `include_checkout=true` is explicitly
selected in the repository form. It defaults off and is a strict boolean; the
server accepts no model-provided prefix. Shared patch policy now governs source
context selection, generated patch admission, candidate materialization and
publication. Test-named paths, traversal, sibling roots, secrets, workflows and
non-regular Git modes remain denied. Candidate checks also confirm the retained
test file is copied unchanged.

The required red reproduction was observed before implementation:

```text
uv run --no-env-file pytest -q tests/unit/test_repository_scope.py
exit 1; 1 failed, 32 passed; checkout/ rejected with REPOSITORY_PATH_POLICY_DENIED
```

Final focused command:

```text
uv run --no-env-file pytest -q tests/unit/test_repository_scope.py tests/unit/test_source_loader.py tests/unit/test_patch_admission.py tests/unit/test_patch_gateway.py tests/unit/test_candidate_workspace.py tests/unit/test_publication_patch.py tests/unit/test_patch_controller.py tests/unit/test_confined_baseline_driver.py tests/unit/test_baseline_provider.py tests/unit/test_baseline_journal.py tests/unit/test_baseline_inspection.py tests/unit/test_baseline_continuation.py tests/unit/test_runner_receipts.py tests/unit/test_replay_receipts.py tests/unit/test_verifier_gates.py tests/unit/test_evidence_manifest.py tests/unit/test_source_broker.py tests/unit/test_github_snapshot.py tests/unit/test_snapshot.py --junitxml=docs/evidence/checkout-poc-final-tests.xml
```

**Exit 0; 304 passed in 2.55s.** This includes synthetic exact-path source-loader
selection for `checkout/payments.py` and `tests/test_payments.py`, patch prompt
path checks, exact patch application, candidate archive construction, current
commit/revocation/no-grant denials and publication scope. Evidence:
`docs/evidence/checkout-poc-final-tests.xml`.
`uv run --no-env-file ruff check` on the edited Python files exited 0;
`ruff format --check` exited 0 (15 files already formatted); targeted `mypy`
exited 0 (8 source files). Workbench build/lint/typecheck and the four synthetic
session browser checks passed as listed above. No remote source was acquired by
this ReplayForge run; mock-backed local path traversal is not trusted evidence.

### Tasks 3–5: retained state and remaining work

- Task 3 is not admitted: the authenticated app/API and an owner-bound explicit
  grant for the exact fixture SHA have not been established in this turn. No
  repository UUID, run ID or consent was invented; no fixture files were sent
  to a worker.
- Task 4 remains blocked by the retained Nebius import 404 for operation
  `01a17900-0b82-7006-9584-77d718afd5fa`. No retry or support contact was made;
  the original journal and support packet remain intact. Runtime/collector
  provenance is still unqualified.
- Task 5's bounded unit checks for baseline drivers, journals/receipts, replay
  receipts, verifier gates and evidence manifests are included in the 301-pass
  result. PostgreSQL integration tests, trusted baseline/candidate/clean
  execution, persisted seven-gate evidence and a real workbench evidence view
  were not run. Unit fixtures cannot establish M3 verification.
- No PR, migration, cloud model call, sandbox operation or GitHub write was
  made. Checkout HEAD remains `977197bdef3f896a5f53295e8fc6b9a09db97cf5` with
  the pre-existing dirty tree plus this turn's uncommitted changes. M3/M4 stay
  open.

**Next concrete task:** make an operator-controlled migration-owner connection
available, run migration `0032` and the table-specific role/grant checks on a
disposable database, retain the result, then prepare the intended application
database and loopback services only after that validation succeeds.

### Follow-up: disposable PostgreSQL attempt

After the user authorized administrative actions, a separate disposable
PostgreSQL 18 cluster was initialized on loopback. It was migrated to Alembic
head `0032`; the cluster and its temporary roles were removed after the run.
No intended database was touched. The PostgreSQL integration suite command
included `tests/integration/test_session_access.py` and
`tests/integration/test_baseline_producer_schema.py`; it exited 1 with
`test_checkout_path_is_added_only_by_explicit_connection_choice` failing as
`AUTH_CONNECTION_CONFLICT` (11 passed, 1 failed). This exposed that test cases
sharing the synthetic provider repository and fixed commit were colliding on
the intentionally immutable consent record. The integration case now uses a
distinct synthetic pinned commit (`b` repeated 40 times). The focused local
unit command was rerun after that correction and exited 0, 304 passed in
2.43s, with refreshed JUnit at `docs/evidence/checkout-poc-final-tests.xml`.
The disposable PostgreSQL integration command has **not** yet been rerun after
the test isolation correction; migration/role grant acceptance remains
unconfirmed from this follow-up. API/workbench live process and incident
intake acceptance also remain unperformed. The actual configured application
database remains untouched and its revision unknown.

### Follow-up: corrected PostgreSQL and loopback workbench acceptance

The integration collision was fixed by giving the checkout consent test a
distinct synthetic GitHub owner while retaining the provider fixture's pinned
commit. This avoids changing immutable source/grant semantics or teaching the
mock provider to accept an arbitrary commit. This supersedes the immediately
preceding note that described a distinct commit as the fix.

On a fresh temporary PostgreSQL 18 cluster, `python -m alembic upgrade head`
(under `uv run --no-env-file python -`) exited 0 and `alembic_version` reported
`0032`. The selected integration command
`pytest -q tests/integration/test_session_access.py tests/integration/test_baseline_producer_schema.py --junitxml=docs/evidence/checkout-poc-postgres-rerun.xml`
exited 0: **12 passed**, one upstream Starlette/AnyIO deprecation warning.
Coverage includes explicit checkout selection, session/owner access,
baseline-producer tables, runtime SELECT/INSERT without UPDATE/DELETE, and
refusal to downgrade a nonempty ledger. The cluster and temporary roles were
stopped and removed.

The real loopback application command `python -m scripts.test_web_acceptance`
(under `uv run --no-env-file python -`) exited 0. It migrated a second
temporary DB, installed its test-role grants, seeded a synthetic owner and
repository grant, started the API on loopback, then ran Playwright against the
workbench. **12 browser tests passed**, including real local API incident
intake, persisted run/event inspection, cancellation and reload. Other cases
exercised synthetic UI contracts and visibly missing verification gates. No
worker or provider ran, and no fixture source was acquired or executed.
Evidence: `docs/evidence/checkout-poc-workbench-disposable.xml`, with
screenshots at `docs/evidence/checkout-poc-workbench-disposable-desktop.png`
and `docs/evidence/checkout-poc-workbench-disposable-mobile.png`. Structured
results and trust limits are in
`docs/evidence/checkout-poc-disposable-acceptance.json`.

The configured application DB was rechecked read-only. `.env` has two
`REPLAYFORGE_DATABASE_URL` entries and no migration URL. Entry 1 (`rf_api_…`)
can SELECT but cannot INSERT `repository_grants`; entry 2 (`rf_collect_…`)
cannot SELECT or INSERT it. Both are non-superuser and lack CREATEDB/CREATEROLE;
neither can read `alembic_version`, and the 0032 relations are absent through
the effective runtime entry. The effective dotenv value is the collector role,
so it cannot be used as the API role. The intended DB remains unchanged and its
actual revision remains unknown. No real owner-bound grant or authenticated
GitHub source acquisition was available. Temporary API/workbench processes
were stopped. M3/M4 remain open.

**Next concrete task:** arrange the migration-owner connection and resolve the
duplicate `.env` API/collector setting with the operator; inspect the intended
DB revision and prepare it only after the disposable checks. In parallel,
establish real GitHub App/session access and explicit consent for the pinned
fixture so source acquisition can proceed independently of the Nebius issue.

A final local regression check,
`uv run --no-env-file pytest -q tests/unit/test_source_broker.py::test_patch_launcher_passes_explicit_mode_and_only_worker_model_credentials`,
exited 0 with 1 passed; this supersedes the historical red artifact
`docs/evidence/patch-launcher-red.xml` for that case. `uv run --no-env-file
ruff check tests/integration/test_session_access.py` exited 0. Read-only
configuration presence checks found `GITHUB_APP_ID` and OAuth client settings,
but no `GITHUB_APP_PRIVATE_KEY`, `REPLAYFORGE_OWNER_ID`, or
`REPLAYFORGE_APPROVED_REPOSITORIES`. An unauthenticated PostgreSQL `postgres`
login attempt failed with a sanitized `OperationalError`; no role escalation
or application DB mutation occurred.

To continue independent local qualification, a third fresh disposable cluster
ran these suites:

```text
pytest -q tests/integration/test_session_access.py tests/integration/test_baseline_producer_schema.py tests/integration/test_confined_baseline_worker.py tests/integration/test_baseline_preparation.py tests/integration/test_baseline_delivery.py tests/integration/test_patched_materialization.py tests/integration/test_verification_journal.py tests/integration/test_evidence_store.py tests/integration/test_evidence_evaluation.py --junitxml=docs/evidence/checkout-poc-independent-integration.xml
```

The harness first ran `python -m alembic upgrade head` successfully, then the
suite exited 0 with **111 passed** in 104.96s and one upstream
Starlette/AnyIO deprecation warning. The isolated database and roles were
removed. This exercises synthetic baseline worker/preparation/delivery,
patched materialization, source/session access, and evidence/verification
journals; it does not establish trusted live execution or actual fixture-source
acquisition.

### Patch/publication compatibility slice

The Stage 5 review identified that `services/publication/patch.py` rejected an
unterminated original file even though patch admission and candidate
materialization accept the valid Git no-final-newline marker. RED:
`uv run --no-env-file pytest -q tests/unit/test_publication_patch.py` exited 1
with 2 failed and 14 passed. The pure publication applier now recognizes the
marker on an original/context line, preserves unchanged unterminated lines, and
produces LF-terminated replacement lines. CRLF and NUL source bytes remain
rejected. GREEN: the same command exited 0 with **16 passed**; Ruff check and
format check passed, and targeted mypy on `services/publication/patch.py`
passed. This closes that local compatibility gap only; it does not establish a
real approval, publication, repair, or M3/M4 completion.

The combined compatibility rerun
`uv run --no-env-file pytest -q tests/unit/test_patch_gateway.py tests/unit/test_candidate_workspace.py tests/unit/test_publication_patch.py --junitxml=docs/evidence/checkout-poc-publication-compat.xml`
exited 0 with **42 passed**. Ruff check, Ruff format check, targeted mypy and
`git diff --check` also passed after the change.
