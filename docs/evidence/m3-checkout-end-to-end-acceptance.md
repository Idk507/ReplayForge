# M3 checkout end-to-end acceptance

Observed 2026-10-27. Status: **BLOCKED before paid preparation**. The M3
execution prompt's safe local preflight is complete. No wheel upload, retained
image preparation, fixture execution, inference, or publication was submitted.
The prompt explicitly excludes paid authorization; this report does not treat it
as approval.

## Stage 0 — safe preflight

### Workspace and journals

- `git status --short` showed extensive existing modified and untracked work.
  All of it was preserved; no reset, checkout, or cleanup was performed.
- The previously accepted journal test evidence remains
  `docs/evidence/nebius-pytest-preparation-postgres.xml` (10 passed, zero
  skipped). The requested focused disposable rerun also completed:
  `uv run --no-env-file python -m scripts.test_postgres --pytest-target
  tests/integration/test_image_import_journal.py --evidence-name
  m3-journal-contract-recheck.xml --timeout-seconds 180` → **10 passed, 0
  skipped**, exit 0 (one existing Starlette/AnyIO deprecation warning). JUnit:
  `docs/evidence/m3-journal-contract-recheck.xml`. It covers scoped journal
  mutation, append-only events, operation binding, restart recovery and
  uncertain-submission duplicate-POST protection. The disposable harness was
  used; the intended application database was not mutated.
- The operation listing below contains the previous base-image diagnostic and
  prior image import only. No Python preparation operation exists. The earlier
  failed OCI import journal/evidence was not altered or retried.
- `.env` and the process contain the Nebius configuration names. The operator
  reported revoking the prior key and configuring a replacement. The current
  value from `.env` was accepted for the read-only operation listing; its value
  was never emitted. The inherited shell value did not match `.env`; a fresh
  process after clearing that inherited variable loaded the `.env` value. The
  old key's revocation cannot be independently proven from this client.
- The user restored `SELECT` and `INSERT` on `public.image_import_attempts` for
  `rf_collect_f5138c9bd328` in `rf_auth_local_d448de3d7a19`. Read-only checks
  confirmed those grants and also confirmed `SELECT` and `INSERT` on
  `public.image_import_events`; UPDATE and DELETE remain false on both tables.
  The attempts role also lacks UPDATE on each required mutable column:
  `state`, `operation_id`, `result_status`, `result_image_uuid`, and
  `updated_at`. Do not broaden the collection role. `scripts/import_runner_image.py`
  explicitly reads its journal Store from
  `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`; that variable is absent from `.env`
  and the process. `ImageImportJournal` itself is Store-agnostic, so this URL
  must be configured to the intended journal identity. The tested collection
  identity is only suitable as a read-only history reader under its current
  grants, not as the preparation journal writer.
- The journal schema uses UUID IDs and integer event sequence allocation via
  table reads/inserts; inspection found no owned sequences or user triggers.
  `clock_timestamp()` execution is allowed. No separate sequence or custom
  function grant is required by the inspected implementation. The required
  writer contract is `SELECT, INSERT` plus column-scoped UPDATE on the five
  attempt columns above, and `SELECT, INSERT` on events; no DELETE and no
  unrestricted table UPDATE. Access review is retained at
  `docs/evidence/m3-image-journal-access-review.json`.
- With `rf_collect_f5138c9bd328`, a read-only project-history query returned
  one existing terminal attempt `dfef78f7-c4a6-420f-b279-85e7853f4e49`, bound
  to operation `01a17900-0b82-7006-9584-77d718afd5fa`. It is the historical
  failed OCI import, not this pytest preparation. Reconciliation by the exact
  source and request digests found no matching preparation intent. No row was
  inserted or updated. The dedicated journal URL remains unconfigured, so
  writer recovery is not yet proven.

### Read-only Nebius operation discovery

Using the replacement value from `.env`, the client made only
`GET /sandboxes/v1/operations` with `limit=100`, `offset=0`,
`since=2026-10-27T00:00:00Z`, separately for `kind=instance` and
`kind=image_import`. Both returned HTTP 200. The results are retained in
`docs/evidence/m3-nebius-operation-preflight.json`:

- `01a17e22-7b6b-715e-937b-f2dba9355cf9`: prior Python smoke, `SUCCESS`, source
  image `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`; its retained report says pytest
  was unavailable. No derived image was returned by this disposable diagnostic.
- `01a17e0e-7fa0-7777-af77-92d9b67544a9`: prior image import, `SUCCESS`,
  result image UUID `f994f1db-d95f-3d3c-b1cd-046cd3d42087`. This is not the
  Python pytest preparation and was not reused or repeated.
- No preparation operation was found. No POST or DELETE was sent.

The current [Nebius spawn reference](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/instances/spawn-a-new-container-instance)
documents the `shell`, `env`, `preserve_env`, `networking`, `disposable`, `files`,
timeout and output fields. It states that with `shell=false` image environment
variables are not inherited, and that the 201 response contains the operation
UUID. The [operation listing reference](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/operations/list-operations)
confirms a project-scoped GET listing with kind/status filters. Documentation
does not quote account-specific cost or prove enforcement of every requested
limit.

### Fixed request and wheelhouse

The exact serializer was exercised locally with five synthetic uploaded-file
UUIDs; no HTTP transport was attached. `ImagePreparationPlan.from_wheelhouse`
and `verify_files()` checked the manifest, exact allowlist, filenames, sizes,
versions and SHA256 values. The base image remains
`4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`.

| Artifact | SHA256 | Bytes |
| --- | --- | ---: |
| `iniconfig-2.3.1-py3-none-any.whl` | `9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7` | 7,552 |
| `packaging-26.3-py3-none-any.whl` | `d7193f7c8e4e93f444fde0262bf90af30e16fa0ad0ad44cb553c87339b23cd1c` | 129,956 |
| `pluggy-1.6.0-py3-none-any.whl` | `e920276dd6813095e9377c0bc5566d94c932c33b27a3e3945d8389c374dd4746` | 20,538 |
| `pygments-2.21.0-py3-none-any.whl` | `2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9` | 1,250,147 |
| `pytest-9.0.3-py3-none-any.whl` | `2c5efc453d45394fdd706ade797c0a81091eccd1d6e4bccfcd476e2b8e0ab5d9` | 375,249 |

Serialized request SHA256: `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`.
Journal source digest:
`5afa068f938625fde9e38cdb32747b79c105986bf4866e8828886d106adf2126`.
Installer SHA256:
`f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`.
Sanitized structured result:
`docs/evidence/m3-checkout-offline-preflight.json`.

The fixed spawn body is produced by
`ImagePreparationPlan.spawn_body(uploaded_file_uuids)`, bound to the above
request digest and five exact uploaded wheel UUIDs. Its effective controls are:
`command=/usr/local/bin/python`; `args=["-I", "-c", INSTALL_PROGRAM]`;
`shell=false`; `env={}`; `preserve_env=false`; `networking.enabled=false`;
`disposable=false`; UID/GID 0 for this fixed package installation; `cwd=/tmp`;
300-second command timeout; 4096-byte output cap; 64 MiB maximum layer; and five
absolute wheel paths with root ownership and mode `0644`. The complete fixed
installer source and redacted JSON template are in
`docs/evidence/nebius-pytest-preparation.md`. Returned file UUIDs cannot be
known until uploads are approved and accepted. No journal ID exists because no
intent was persisted.

### Offline pip target / isolated-mode compatibility

Command: an inline `uv run --no-env-file python -` preflight constructed the
fixed plan, verified all wheel bytes, created a temporary Python 3.12.12 venv,
copied only the five verified wheels into a temporary wheelhouse, and ran the
exact `INSTALL_PROGRAM` with only the hard-coded Linux wheelhouse path mapped to
the Windows temporary directory. The program installed with `pip --target`
into that venv's `sysconfig` `purelib`; follow-up commands used the venv Python
with `-I` to import pytest, run `-m pytest --version`, and execute a fixed
assertion.

Result: `OFFLINE_INSTALL_OK`; `pytest` import version `9.0.3`; isolated CLI
`pytest 9.0.3`; fixed assertion `FIXED_ASSERTION_OK`; exit 0. Interpreter was
Python `3.12.12`. An initial unmodified-path attempt exited 1 because Windows
does not provide the guest's `/tmp/replayforge-wheelhouse`; this is a host path
difference, not a pip failure. Direct pip execution against the temporary
wheelhouse exited 0. No repository code ran and no network/package index was
used. This validates pip target and isolated imports locally, not on the actual
Nebius-derived image.

## Stage 1 — retained image preparation: BLOCKED before authorization

The exact proposed remote work is **five file uploads plus one retained setup
spawn**, all in project `aiproject-e00bzf586kz2r694kr`, using base UUID
`4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae` and the five wheel hashes above. Each
upload is one `POST https://api.tokenfactory.nebius.com/sandboxes/v1/files`,
`Content-Type: application/octet-stream`, containing exactly one wheel. After
all returned UUIDs and digests match, one
`POST https://api.tokenfactory.nebius.com/sandboxes/v1/instances` submits the
fixed offline installer payload described above. It receives no checkout
source. Network is explicitly disabled; guest environment is empty; credential
inheritance is disabled; `disposable=false` retains the derived image.

The client commits intent before the first POST, records the operation UUID
immediately after spawn acceptance, then polls only that owned operation with
bounded GETs (up to 20 polls / 300 seconds). An uncertain upload or spawn is
sticky and is never automatically resubmitted. It validates terminal state,
parent image UUID, success marker and returned derived UUID. No cleanup/deletion
is automatic; the derived image remains retained. Account-specific charges are
unknown. The request can therefore incur charges for five uploads and up to
300 seconds of setup execution, and it creates retained provider data.

**Stop condition:** the exact request digest is known, but the required durable
journal ID cannot safely be prepared yet: `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`
is not configured, and the available `rf_collect` identity lacks the journal's
column-scoped UPDATE privileges. No fresh human approval has been given for
this paid operation. Both healthy writer access/history reconciliation and
fresh approval are required before any POST. This prompt explicitly is not
that approval. Do not create a standalone intent row now: the current adapter's
`prepare()` claims the sticky intent and then proceeds into uploads in the same
call, so preclaiming it would cause the later authorized call to be treated as
an already-submitted/uncertain operation.

## Stages 2–5 — not run / blocked

- **Stage 2, derived-image diagnostic: NOT_RUN.** No derived pytest image exists.
  It also needs separate approval for a disposable smoke operation. Required
  checks include Python/pytest versions, fixed assertion, UID/GID 1000, no
  inherited credentials or Docker socket, restricted networking, resource
  limits, output bounds and terminality.
- **Stage 3, provenance/confinement: BLOCKED.** Local contract inspection found
  that `PreparedNebiusBackend` requires a source/image/config-bound
  `PreparedImageBinding` and signed capability attestation. `CapabilityVerifier`
  requires an operator-provisioned independent assessor key and rejects
  `TEST_TRANSPORT`; its signature authenticates the assessor, not the facts.
  `ConfinedMeasuredBackend` validates the fixed child report and confinement
  profile, but the local docs state no real profile was generated for this
  workload. `ReceiptVerifier` and `GateVerifier` require explicit trusted keys;
  no live collector receipt or independent runtime attestation exists. The
  pytest image UUID alone cannot establish OCI lineage, kernel controls or trust.
- **Stage 4, checkout baseline/candidate/clean replay: BLOCKED.** A previous
  consented source run at commit
  `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1` retained both checkout source and
  `tests/test_payments.py` with verified Git blob/SHA bindings (see
  `docs/evidence/checkout-poc-recovery.md`). No fixture code has run. Fresh
  membership/consent, trusted runtime, separate live execution authorization,
  actual original failure, model patch, patched execution and independent clean
  replay remain required. No GitHub PR is in scope.
- **Stage 5, seven-gate acceptance: NOT_RUN.** There are no live phase receipts
  or immutable baseline/candidate/clean artifacts to evaluate. The deterministic
  gate preview cannot substitute for authenticated signed evidence. Do not emit
  `VERIFIED` until all seven gates pass against actual durable artifacts.

## Next smallest action

An operator must configure `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` with the
intended durable journal identity on `rf_auth_local_d448de3d7a19`. Grant only
`SELECT, INSERT` and the five column-scoped UPDATE permissions on
`image_import_attempts`, plus `SELECT, INSERT` on `image_import_events`; do not
grant DELETE or unrestricted UPDATE. Then verify those effective grants and
reconcile project/plan history read-only through that same identity, without
printing its DSN. No application DB privileges were changed by this run.
After that, obtain fresh explicit approval for the five wheel uploads and one
retained setup spawn. The current `prepare()` call persists the intent before
the first upload, then runs the whole preparation; it does not expose a safe
preclaim-only phase. Stage 2's disposable diagnostic remains a separate
approval boundary.

M3 is not complete. This report records local readiness evidence and the exact
blocker; it contains no live preparation or checkout repair result.

## Autonomous M3 closeout update — 2026-10-27

This section supersedes older statements where noted; historical records and
operation journals remain unchanged. Structured read-only observations are in
`docs/evidence/m3-closeout-readonly-preflight.json`.

### Phase status

| Phase | Status | Observed result |
| --- | --- | --- |
| 1. Dedicated journal identity | `BLOCKED_EXTERNAL` | No dedicated writer role/DSN exists. `rf_collect` has SELECT/INSERT on both journal tables but lacks the five scoped UPDATE columns. Actual database revision is 0031; local head is 0033. Admin grant template is prepared, unapplied. |
| 2. Offline preparation | `PASS` locally; live `BLOCKED_EXTERNAL` | Request digest, base UUID and five wheel hashes revalidated. Offline-default operator CLI and per-upload/spawn journal events implemented. No provider request. |
| 3. Runtime qualification | `BLOCKED_EXTERNAL` | No derived pytest image, independently provisioned assessor/capability signer, qualified confinement profile, or trusted receipts. |
| 4. Source/repair | Source/consent `PASS`; execution `BLOCKED_EXTERNAL` | Current local consent and pinned source checked; authenticated GitHub connector reports admin permission for the matching login. Retained run has source and test paths. No baseline executed because runtime is unqualified. |
| 5. Seven gates | Local verifier tests `PASS`; live `NOT_RUN` | 25 verifier unit tests and 31 verification-journal integration tests pass. No live gate envelope or phase receipts exist. A production gate producer and per-phase configuration binding remain unimplemented. |
| 6. Workbench/release | Local checks partial `PASS`; release `BLOCKED_EXTERNAL` | Existing disposable browser acceptance is 12/12. Current loopback GETs return workbench 200 and API `live`; web lint/typecheck pass. Build and standard browser run were not repeated because an existing Next dev server owns port 3000 and the configured runner refuses server reuse. The intended DB is still at revision 0031. |

### Phase 1 and 2 details

The read-only role inventory found no journal-specific identity. `.env` maps
`REPLAYFORGE_DATABASE_URL` to the API role,
`REPLAYFORGE_AUTH_DATABASE_URL` to the identity role, and
`REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL` to the migration role;
`.env.worker` maps its execution URL to the collection role. No process
database URL was inherited by these checks, and dotenv is not automatically
loaded by the application. No connection string or password was emitted.

The migration owner `rf_migrate_d448de3d7a19` owns both journal tables. The
collection role has `public` USAGE and no CREATE; journal tables have no RLS,
policies or triggers. There are no sequence grants to add, and
`clock_timestamp()` execution is already allowed. The least-privilege template
`docs/evidence/m3-image-journal-admin-grants.sql` creates a dedicated
`NOINHERIT`, non-superuser role without a password (when absent), then grants
CONNECT to this database, schema USAGE, SELECT/INSERT on both journal tables
and UPDATE only on
`state`, `operation_id`, `result_status`, `result_image_uuid`, and `updated_at`
for attempts. It does not grant DELETE or broad UPDATE. The template was not
executed and no role or grant was changed.

Read-only migration inspection through the configured migration identity
returned database revision `0031`; local `alembic heads` returned `0033`. No
backup or schema mutation was needed because no migration was applied. The
`0032` baseline-producer migration and `0033` preparation-event migration remain
unapplied to the intended database.

The exact wheel hashes, base image and request digest still match the fixed
plan. `scripts.prepare_nebius_pytest_image` now defaults to local verification;
the recorded `NOT_RUN` result is
`docs/evidence/m3-image-preparation-cli-preflight.json`. `--submit` is pinned to
the reviewed Nebius project and refuses any matching prior journal entry.
`--recover` accepts only an already journaled known operation and uses GET.
Neither remote mode was invoked. The event journal now records each upload
intent before its POST, each validated file UUID/hash after its response, a
spawn intent before the retained spawn POST, the known operation before GET,
and its terminal result. Migration 0033 adds those bounded event kinds. Local
tests do not establish that the live identity can persist them.

### Phase 4, 5 and workbench evidence

The current auth row for repository `6245e919-f084-4a83-8360-81a61305880d`
matches login `Idk507`, exact commit
`0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`, active connection, true execution
consent, and explicit `checkout/` approval. The GitHub connector's read-only
permission result for authenticated user `Idk507` is `admin`. Source manifest
`b5161c5d7e2de503ec5d12f6274bba9339e9504205e963cd45797e73ce2bcd59` in run
`711722c0-26b3-4684-b276-4a35325cc777` binds both fixture source and
`tests/test_payments.py`; details and blob/hash are in
`docs/evidence/checkout-poc-recovery.md`. This is source provenance, not an
execution result.

The actual mandatory gate names remain `BASELINE_REPRODUCED`,
`PATCHED_REGRESSION_PASS`, `EXISTING_SUITE_PASS`, `CLEAN_REPLAY_PASS`,
`PATCH_SCOPE_PASS`, `ARTIFACT_INTEGRITY_PASS`, and `SECURITY_GATE_PASS`.
Focused unit tests passed 25 cases; focused PostgreSQL verification journal
tests passed 31. These exercise local synthetic signed records and persistence,
not trusted live receipts. No production `SignedGates` producer currently
constructs the attestation, and per-phase configuration references are not
carried by individual `GateEvidence` records. Do not mark any gate PASS for the
checkout run or report `VERIFIED`.

Existing disposable browser evidence remains 12 passed with desktop/mobile
screenshots. Fresh loopback GETs returned `http://127.0.0.1:3000/` HTTP 200 and
`http://127.0.0.1:8000/health/live` status `live`; these processes were already
running and this closeout did not create a run or mutate their DB. `npm run
lint` and `npm run typecheck` passed. `npm run build` and `npm test` were not run:
the Next dev process already owns port 3000 and the standard Playwright config
sets `reuseExistingServer=false`; no running process was stopped. The existing
synthetic browser evidence is retained at
`docs/evidence/checkout-poc-workbench-disposable.xml`.

### Latest focused local evidence

- Preparation/CLI: `docs/evidence/m3-image-preparation-cli-checkpoint.xml`,
  **30 passed**. Failure output now includes only the sanitized durable journal
  checkpoint needed for exact recovery.
- Preparation journal: `docs/evidence/m3-image-preparation-upload-journal-final.xml`,
  **13 passed** on disposable PostgreSQL 18.
- Gate verifier: `docs/evidence/m3-final-gate-verifier-unit.xml`, **25 passed**.
- Verification journal: `docs/evidence/m3-final-verification-journal.xml`,
  **31 passed** on disposable PostgreSQL 18.
- Ruff check and format passed on the changed preparation/journal modules;
  targeted mypy passed on four typed modules. Web lint and typecheck passed.
- No full regression run, intended-database migration, role/grant mutation,
  Nebius request, checkout execution, inference, or GitHub write was performed.

## Consolidated remaining actions

1. An authorized administrator must provision/configure the dedicated
   least-privilege journal writer and `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`,
   apply the reviewed grant template, then verify effective privileges and
   read-only history through that identity. The application DB is at 0031; a
   separately authorized migration/release decision is required before applying
   0032/0033.
2. After journal health, explicitly approve one preparation attempt: five wheel
   file-upload POSTs and one retained spawn, base image
   `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, request digest
   `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`, up to
   300 seconds setup runtime, network disabled, guest env empty, credential
   inheritance disabled. Charges and provider retention/cleanup cost are not
   known. Do not retry uncertainty; use the journal and GET-only recovery.
3. Separately approve the diagnostic operation. Independently establish image
   provenance, isolation controls, trusted collector and capability/receipt
   keys before any checkout code executes.
4. Implement and independently validate the production seven-gate producer,
   including phase-specific configuration/execution binding, then collect real
   baseline failure, candidate pass and clean replay receipts.
5. Stop/reassign the existing loopback servers before a fresh isolated web
   build/browser acceptance. Select a clean immutable release revision from the
   large dirty tree; no commit, PR or deployment was created.

M3/M4 remain open. No synthetic or local fixture output is represented as live
repair evidence.

## Dedicated writer recovery checkpoint — 2026-10-28

This checkpoint supersedes the earlier statement that the writer role had not
been provisioned. The administrator's supplied role/grant commands are now
visible in the intended database. No privileged command, grant, migration, or
data mutation was executed by this check.

### Read-only database verification

Executed a read-only SQLAlchemy/psycopg 3 probe through the existing
`REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL` loaded from `.env`. The URL was
normalized in memory to `postgresql+psycopg`; neither the URL nor password was
printed. Actual SQL checks were:

```sql
SELECT current_database(), current_user;
SELECT version_num FROM public.alembic_version;
SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolinherit,
       rolreplication FROM pg_roles WHERE rolname='rf_image_journal_writer';
SELECT has_database_privilege('rf_image_journal_writer',
       'rf_auth_local_d448de3d7a19','CONNECT'),
       has_schema_privilege('rf_image_journal_writer','public','USAGE'),
       has_schema_privilege('rf_image_journal_writer','public','CREATE');
-- For each journal table: effective SELECT, INSERT, DELETE, TRUNCATE, UPDATE.
-- For attempts: effective UPDATE on every live column.
SELECT pg_get_userbyid(member), pg_get_userbyid(roleid)
  FROM pg_auth_members
 WHERE member=(SELECT oid FROM pg_roles WHERE rolname='rf_image_journal_writer')
    OR roleid=(SELECT oid FROM pg_roles WHERE rolname='rf_image_journal_writer');
SELECT kind, count(*) FROM public.image_import_events GROUP BY kind ORDER BY kind;
SELECT state, result_status, count(*) FROM public.image_import_attempts
 GROUP BY state, result_status;
```

Observed database/user: `rf_auth_local_d448de3d7a19` /
`rf_migrate_d448de3d7a19`. The active revision is `0031`; local Alembic head is
`0033`. The writer role exists, can log in, and has `NOSUPERUSER NOCREATEDB
NOCREATEROLE NOINHERIT NOREPLICATION`. Its effective privileges are:

| Object | SELECT | INSERT | UPDATE | DELETE | TRUNCATE |
| --- | --- | --- | --- | --- | --- |
| `image_import_attempts` | yes | yes | no table-wide | no | no |
| `image_import_events` | yes | yes | no | no | no |

The only attempt columns with UPDATE are `state`, `operation_id`,
`result_status`, `result_image_uuid`, and `updated_at`. Database CONNECT and
schema USAGE are true; schema CREATE is false. The writer has no role
memberships. `rf_collect_f5138c9bd328` remains SELECT/INSERT on both tables and
has no UPDATE on either. The journal schema has no owned sequence, so sequence
grants are unnecessary.

Read-only history contains one attempt:
`dfef78f7-c4a6-420f-b279-85e7853f4e49`, state `TERMINAL`, result `FAILED`,
operation `01a17900-0b82-7006-9584-77d718afd5fa`. Its events are one `INTENT`,
one `OPERATION_KNOWN`, and one `TERMINAL`. This is the previous OCI import;
there is no pytest preparation intent and no upload/spawn event. No row was
inserted or updated.

The writer identity's direct login and history read are **not yet verified**:
`REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` is absent from both `.env` and the
current process. The password shared in chat must be rotated before persisting
configuration. No password has been copied to a file or printed by the
read-only probe. `.env` is gitignored and its current ACL includes the user,
SYSTEM, and Administrators, but it remains unconfigured for this journal.

### Migration review and boundaries

`0032` follows `0031`, expands `baseline_action_events` kinds, and creates
`baseline_preparations` and `baseline_produced_receipts`; its downgrade refuses
to remove retained preparation/receipt events or rows. `0033` follows `0032`
and expands the image-import event check constraint for wheel and spawn intents.
The intended DB remains at `0031`; neither migration has run. They are not
required to reconcile the existing terminal import, but `0033` is required
before the new wheel/spawn event kinds can be journaled. Migration execution
requires the database-owner checkpoint, verified backup, and scoped approval.

The journal-writer role/ACL verification and history observation are recorded
in `docs/evidence/m3-image-journal-access-review.json`. Disposable PostgreSQL
acceptance remains the existing 13 passing cases at
`docs/evidence/m3-image-preparation-upload-journal-final.xml`; no repeat was
needed. Unit, migration, or provider tests were not rerun because no source or
schema changed during this read-only step.

### Next concrete actions

1. Rotate the exposed journal-writer password to a strong unique value using
the local administrator's protected prompt; configure the URL in the protected
local mechanism without putting the secret in shell history, source control, or
evidence. Then authenticate directly as `rf_image_journal_writer` and repeat
read-only effective-privilege and history checks. Existing ACLs must remain
unchanged.
2. Obtain explicit database migration approval with a verified backup, then
migrate `0031` through reviewed local head `0033` and confirm resulting
revision. No schema mutation is authorized by this checkpoint.
3. Only after writer login and schema readiness, present the exact five upload
plus one retained spawn request for separate billable-operation approval. No
POST has been sent; no operation UUID exists for this preparation.
4. Continue deterministic gate-producer/workbench engineering independently;
no real trusted phase receipts or seven-gate verdict exist, so M3/M4 remain
incomplete.

### Workbench/API read-only recheck — 2026-10-28

Commands: PowerShell `Invoke-WebRequest -Method Get -TimeoutSec 5` against
`http://127.0.0.1:3000/` and `http://127.0.0.1:8000/health/live`.
Results: workbench HTTP 200; API health HTTP 200 with
`{"status":"live","mode":"LOCAL_DEVELOPMENT"}`. Response body for the
workbench was omitted. These were existing loopback services; no process was
started/stopped and no run was created. Existing disposable browser acceptance
remains 12 passed, with retained evidence at
`docs/evidence/checkout-poc-workbench-disposable.xml` and desktop/mobile
screenshots. This GET check is not fresh browser acceptance or live M3 evidence.

## 2026-10-28 continuation — writer, migration preflight, and browser findings

### Direct journal-writer acceptance

The configured `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` was loaded from `.env`
with `uv run --env-file .env` and connected directly with psycopg as
`rf_image_journal_writer` to `rf_auth_local_d448de3d7a19`. The transaction was
set READ ONLY. The writer role flags and effective grants matched the exact
contract: SELECT/INSERT on both tables; only the five approved attempt-column
UPDATE privileges; no table UPDATE, DELETE, TRUNCATE, schema CREATE, or role
membership. No privilege was added. `rf_collect` remains unchanged.

Read-only project history returned one preserved terminal failed OCI import
(`dfef78f7-c4a6-420f-b279-85e7853f4e49`, operation
`01a17900-0b82-7006-9584-77d718afd5fa`). All three retained event payload
checksums validated. The fixed pytest preparation source/request digest pair had
zero matching attempts. No intent was claimed or changed. Sanitized executable
results are retained in `docs/evidence/m3-journal-writer-live-check.json`.

### Migration preflight

The migration-owner URL also connected to the intended database as
`rf_migrate_d448de3d7a19`. It owns `baseline_action_events`,
`baseline_submissions`, `image_import_attempts`, and `image_import_events`, and
has CREATE on `public`; it is not a superuser or role administrator. A read-only
online Alembic check was run by mapping the already-configured
`REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL` to the migration environment's
expected `REPLAYFORGE_MIGRATION_DATABASE_URL` in the child process only:
`alembic current` exited 0 and reported `0031`. `uv run --no-env-file alembic
heads` reports `0033 (head)`.

`migrations/env.py` deliberately raises `DB_OFFLINE_MIGRATION_UNSUPPORTED` for
`alembic upgrade 0033 --sql`; that path was attempted and exited 1 before SQL
was emitted. No workaround or online upgrade was run. The migrations were
reviewed: `0032` extends baseline action kinds and creates two retained receipt
carrier tables with a guarded downgrade; `0033` expands the image-import event
constraint for upload/spawn events. Targeted searches of the project backup
locations and project files found no dump/backup candidate. This is not a
verified database backup, so the migration checkpoint remains closed. Neither
migration was applied; actual revision remains `0031`.

### Browser/workbench qualification

The first fresh Playwright run used a temporary no-server config against the
already-running loopback server:
`npm test -- --config playwright.codex-m3-20261028.config.ts tests/workbench.spec.ts`.
It completed **3 passed, 8 failed, 1 skipped** (3.8 minutes). The captured page
context shows the GitHub-session sign-in page. These tests expect the local
bearer run-list page, so the run is a harness/auth-mode mismatch, not accepted
browser evidence. Retained JUnit:
`apps/web/test-results/m3-workbench-recheck-20261028.xml`; a captured failure
context is under `apps/web/test-results/workbench-synthetic-contra-3ae9c-sing-mobile-has-no-overflow/`.
The temporary config was removed and the existing server was not stopped.

The matching session-mode browser suite was then run against the same current
loopback app without a webServer launcher:
`npm test -- --config playwright.codex-m3-auth-20261028.config.ts` → **6 passed**
in 9.6 seconds. Evidence:
`apps/web/test-results/m3-auth-workbench-recheck-20261028.xml`. This suite uses
synthetic intercepted session/provider responses, including a mock review and
publication path; no GitHub write or real login occurred. It is UI contract
evidence only, not real installation access or M3 gate evidence. Its temporary
config was removed.

### Remaining authorized work

- Migrations `0032`/`0033`: require a verified database backup and explicit
  scoped authorization; upgrade must use the migration-owner identity, never the
  journal writer. `migrations/env.py` expects `REPLAYFORGE_MIGRATION_DATABASE_URL`;
  set it only in the migration command's child environment from the verified
  migration URL. Confirm revision `0033` afterward.
- Retained pytest image: no preparation attempt or operation UUID exists. The
  five uploads plus retained spawn remain a separate potentially billable
  operation and require explicit approval after migration and history checks.
- Runtime and repair: no derived image, independent capability assessment,
  trusted collector receipt, baseline/candidate/clean replay, or live seven-gate
  result exists. The production gate producer and phase-specific durable
  operation/configuration binding remain incomplete. Do not report VERIFIED.
- Workbench: current loopback GET checks still return HTTP 200; the session-mode
  synthetic browser suite passed 6. The local-bearer suite did not qualify the
  session-mode deployment. Fresh isolated production build/browser acceptance
  remains outstanding.

M3/M4 remain open. No cloud operation, checkout execution, migration, or GitHub
write occurred in this continuation.

### Verification gate schema v2 implementation — 2026-10-28

A focused verifier slice now requires every signed gate record to carry its
fixed phase, image digest, configuration reference, content-addressed artifact,
source commit, patch reference, and workspace digest. The four execution gates
also require distinct provider operation UUIDs and distinct execution IDs and
report artifacts. The authenticated wire contract is bumped to schema `2.0` and
purpose `replayforge.verification-gates.v2`; v1 payloads without these bindings
are not accepted as v2. The seven required gates and their PASS/FAIL/MISSING
policy are unchanged.

Command:
`uv run --no-env-file pytest tests/unit/test_authenticated_gates.py tests/unit/test_verifier_gates.py --junitxml=docs/evidence/m3-phase-bound-gates-final.xml`
Result: **36 passed**, 0 failed, exit 0. Ruff check/format and mypy passed for
`services/verifier/gates.py` and `services/verifier/authenticated.py`; evidence
is retained in the command output and the XML report. Tests use generated test
keys and synthetic artifacts only.

The durable phase-journal-to-binding producer and production signing-key
provisioning remain incomplete. The current trusted context still carries a
single run-wide image/configuration/workspace expectation. Live phase-specific
configuration/workspace values must be loaded from durable phase records; a
unique signed operation UUID alone does not prove it matches an external
provider journal. The new contract therefore does not produce or authorize
VERIFIED. Contract details were appended to `specs/contracts.md`.

### Current writer/migration/browser status

The direct writer check and existing history are retained at
`docs/evidence/m3-journal-writer-live-check.json`. `rf_image_journal_writer`
login, exact least-privilege grants, and event checksums pass; no matching pytest
attempt exists. The intended DB remains at `0031` and local head is `0033`. No
verified backup has been found in the checked locations, and no migration
authorization was supplied, so no migration ran.

Current loopback web app check against the wrong local-bearer test suite recorded
3 passed, 8 failed, 1 skipped because the existing app presents the GitHub
session sign-in screen. The matching session-mode browser suite passed 6 with
synthetic intercepted provider responses; it did not perform real login or a
GitHub write. Evidence is `apps/web/test-results/m3-workbench-recheck-20261028.xml`
and `apps/web/test-results/m3-auth-workbench-recheck-20261028.xml` respectively.

M3/M4 remain open. No Nebius submission, checkout execution, migration, or
external write occurred.

The focused PostgreSQL verification-journal rerun was attempted after the schema-v2
change with:
`uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_verification_journal.py --evidence-name m3-phase-bound-verification-journal.xml --timeout-seconds 240`.
The harness stopped at its secure local PostgreSQL administrator password prompt
in the noninteractive Codex command session. I interrupted it before the harness
created its random role or database; no database was changed and no integration
result was produced. The prior disposable PostgreSQL verification-journal result
(31 passed) predates the schema-v2 binding change, so fresh disposable
integration acceptance remains pending. Unit acceptance for the new schema is
36 passed in `docs/evidence/m3-phase-bound-gates-final.xml`.

### Browser evidence retention correction — 2026-10-28

The earlier reference to
`apps/web/test-results/m3-workbench-recheck-20261028.xml` is superseded: that
file was removed when the subsequent Playwright invocation cleaned its standard
`test-results` output directory. The 3/8/1 local-bearer test outcome was observed
in the Playwright console, but its JUnit was not retained. The transparent
console-result record is now
`docs/evidence/m3-workbench-auth-mode-mismatch.json`. The session-mode run's
JUnit remains at `apps/web/test-results/m3-auth-workbench-recheck-20261028.xml`.

### Schema-v2 verification journal disposable PostgreSQL rerun — 2026-10-28

The earlier noninteractive-password-prompt blocker is resolved without using the intended application database. A separate PostgreSQL 18.6 cluster was initialized under the Windows temporary directory, bound only to loopback on port `55600`, and used by the existing disposable test harness. Port `55439` was rejected by Windows because it falls in an excluded TCP range; the cluster started successfully on `55600`. The harness's generated test role and database ran on that isolated cluster. The harness completed cleanup, then the temporary cluster was stopped.

The harness was invoked through `scripts.test_postgres.main()` with its normal arguments and an in-process adapter that redirected only harness administrator/test DSNs to port `55600` and supplied an empty password only to this freshly initialized local trust-auth cluster. No application DB URL or password was used. Target: `tests/integration/test_verification_journal.py`; evidence: `docs/evidence/m3-phase-bound-verification-journal.xml`. Result: **31 passed, 0 failed, 0 skipped**, exit 0, 26.81 seconds. This rerun validates the schema-v2 phase/image/config bindings through the existing PostgreSQL journal tests, including persistence, restart/recovery, and duplicate/idempotency protections. One Starlette/AnyIO deprecation warning was reported.

The temporary cluster was stopped cleanly. No migration, intended DB mutation, Nebius operation, checkout execution, external write, or PR occurred. This closes the local PostgreSQL acceptance gap for the verifier journal, but does not implement the production phase-journal gate producer or establish live receipts, provider runtime trust, a real repair replay, or seven live gates. M3/M4 remain open.

### Safe migration preparation and independent local work — 2026-10-28

#### Intended database: read-only access and history

Fresh direct connections were made using the configured application, image-journal-writer, and migration-owner identities from protected local `.env` configuration. Each probe selected `rf_auth_local_d448de3d7a19` on PostgreSQL 18.6. The API role completed a read-only select probe. The journal writer has `public` USAGE and no CREATE; SELECT/INSERT on both journal tables; no table UPDATE/DELETE/TRUNCATE; and only column UPDATE on `state`, `operation_id`, `result_image_uuid`, `result_status`, and `updated_at` of attempts. Event payload SHA256 checks passed. One historical failed OCI attempt remains with its three events; no attempt matches the retained pytest-preparation plan. The migration owner is `rf_migrate_d448de3d7a19`, owns the Alembic version plus the four migration-relevant baseline/image journal tables, and has `public` USAGE/CREATE. The actual revision remains **0031**. No intended-database mutation occurred. Details: `docs/evidence/m3-environment-db-preflight-20261028.json` and `docs/evidence/m3-journal-writer-live-check.json`.

#### Protected backup and disposable migration rehearsal

PostgreSQL 18.6 `pg_dump` created a custom-format archive with ownership and ACLs preserved. The archive is 127,279 bytes, SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`, and resides outside the workspace at `%LOCALAPPDATA%\ReplayForge\backups\replayforge-rf_auth_local_d448de3d7a19-owned-20261028T010717Z.dump`. The dedicated directory ACL was restricted to the current Windows user and SYSTEM. `pg_restore --list` identified the intended source database. A restore to a uniquely named disposable database passed, returned revision `0031`, preserved the existing failed-import history and valid event hashes, and was dropped after the check. The sanitized backup manifest is `docs/evidence/m3-database-backup.json`.

Migrations `0032` then `0033` were rehearsed on another fresh restore using the configured migration-owner identity. The test mirrored the actual verified `public` schema USAGE/CREATE grant on that disposable database only; the first rehearsal attempt correctly failed because the restore did not carry that explicit schema grant. After mirroring the real grant, `alembic upgrade 0033` passed and the disposable DB reported revision `0033`. Both new baseline receipt tables appeared. The configured journal writer inserted/committed `UPLOAD_INTENT`, and the CHECK constraint rejected `UNSAFE_KIND`. The disposable DB was removed. This is migration rehearsal, not evidence the intended application database is migrated.

**The intended application database remains at `0031`; no migration was applied.** A scoped authorization is still required before its schema is changed. After authorization, the exact target is the forward `alembic upgrade 0033` using `REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL` as `REPLAYFORGE_MIGRATION_DATABASE_URL`; first confirm current revision `0031`, target DB identity and backup hash above. `migrations/env.py` rejects offline SQL mode. Do not use the image-journal writer for Alembic. Do not downgrade after preparation events or baseline preparation/receipt rows exist; both migrations intentionally refuse destructive rollback when such rows are present. Recovery should retain this backup and restore to a new database for reconciliation, never reset or overwrite the intended DB.

#### Phase-specific verifier binding implementation

Implemented explicit `GatePhaseBinding` records for the seven mandatory phases. The signed contract is now schema `3.0`, purpose `replayforge.verification-gates.v3`; old v2 payloads cannot express the new required mapping and are rejected. `GateContext` requires unique bindings for baseline, candidate, existing suite, clean replay, patch scope, artifact integrity, and security; the baseline binding must match the retained run-level image/configuration fields. `GateVerifier` checks every gate record against its exact phase image/configuration/workspace, while source commit, patch, artifact and manifest bindings remain required. The seven gate names and policy are unchanged. Preview verdicts allow phase-specific workspaces and do not authorize verification by themselves. `EvidenceStore.evaluate` and `VerificationJournal.accept` now take the explicit binding tuple; duplicate journal delivery compares it too.

Focused command:
`uv run --no-env-file pytest tests/unit/test_authenticated_gates.py tests/unit/test_verifier_gates.py --junitxml=docs/evidence/m3-phase-bound-gates-v3.xml` → **39 passed**, exit 0. Related persistence command ran the verification journal, evidence evaluation, approval journal, publication and memory integration targets through `scripts.test_postgres` against a disposable PostgreSQL 18 cluster → **91 passed**, exit 0; JUnit `docs/evidence/m3-phase-binding-persistence.xml`. After changing the signed purpose to v3, the verification-journal integration target was rerun on a second disposable PostgreSQL 18 cluster → **31 passed**, exit 0; JUnit `docs/evidence/m3-phase-binding-verification-journal-v3.xml`. Ruff check, Ruff format check and targeted mypy passed for the changed verifier/persistence modules.

This is a stricter consumer contract, not the production gate producer. Phase bindings are still not loaded from durable execution records; record operation UUIDs are not yet correlated to the external provider journals. The current replay workflow has only baseline, candidate and clean replay durable dispatches, with no independent `EXISTING_SUITE` dispatch/receipt. Production signer key custody and independently trusted report/collector production are also missing. No live seven-gate envelope or VERIFIED result exists. See `docs/verification-gate-v3.md`.

#### Fresh workbench and API checks

`npm run build` passed, including TypeScript and page generation. `npm run lint` and `npm run typecheck` passed. The fresh session-mode Playwright command `npm test -- --config playwright.auth.config.ts` passed **6 tests**, zero failures/skips. Tests exercised exact review/tamper rejection, session-only BFF forwarding, consented repository selection and responsive mobile layout. They intercepted synthetic provider responses; no real OAuth session, live repository write or PR was made. Retained artifacts: `docs/evidence/m3-workbench-auth-fresh-20261028.xml`, desktop login screenshot `m3-workbench-login-desktop-20261028.png`, mobile connected-workbench screenshot `m3-workbench-connected-mobile-20261028.png`, mobile review screenshot `m3-workbench-review-mobile-20261028.png`, and `m3-environment-release-checks-20261028.json`.

After build/test, the workbench was restored at `http://127.0.0.1:3000/`; GET `/` returned HTTP 200 and rendered the session-check screen. API GET `http://127.0.0.1:8000/health/live` returned HTTP 200 with `LOCAL_DEVELOPMENT`. Configured API, journal writer and migration-owner DSNs were separately tested read-only against the intended database. This does not establish real GitHub login/session, incident lifecycle, or API-to-workbench end-to-end evidence.

#### Exact pending authorization checkpoint

Before applying the intended-database migration, authorize this one operation: **use the configured migration-owner identity `rf_migrate_d448de3d7a19` to run Alembic forward from revision `0031` to `0033` on `rf_auth_local_d448de3d7a19`, after rechecking that it is still at `0031` and that the protected backup SHA256 above still matches.** No other migration, role grant, database recreation, reset or downgrade is included. The backup and disposable migration rehearsal are complete; this authorization is the next required action.

The separate paid Nebius action remains unauthorized: five pinned wheel uploads followed by one retained setup spawn against base image `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, plan digest `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`, installer digest `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`, networking disabled, empty guest environment, no credential inheritance, and `disposable=false` only for the retained setup spawn. No upload or spawn POST was sent, and no derived image UUID exists.

M3/M4 remain open. No fixture code ran on Windows, no cloud operation or external write occurred, and no PR was created.

Reviewed PowerShell invocation for the authorized window (not run in this session):

```powershell
$backup = Join-Path $env:LOCALAPPDATA 'ReplayForge\backups\replayforge-rf_auth_local_d448de3d7a19-owned-20261028T010717Z.dump'
$expectedBackupSha256 = 'd7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434'
if ((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expectedBackupSha256) { throw 'BACKUP_HASH_MISMATCH' }
$entry = Get-Content -LiteralPath '.env' | Where-Object { $_.StartsWith('REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL=') } | Select-Object -First 1
if (-not $entry) { throw 'MIGRATION_URL_MISSING' }
$urlText = $entry.Substring('REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL='.Length).Trim().Trim('"').Trim("'")
$uri = [Uri]$urlText
$dbName = [Uri]::UnescapeDataString($uri.AbsolutePath.TrimStart('/'))
$dbRole = [Uri]::UnescapeDataString($uri.UserInfo.Split(':')[0])
if ($uri.Host -ne '127.0.0.1' -or $dbName -ne 'rf_auth_local_d448de3d7a19' -or $dbRole -ne 'rf_migrate_d448de3d7a19') { throw 'MIGRATION_TARGET_MISMATCH' }
$previous = [Environment]::GetEnvironmentVariable('REPLAYFORGE_MIGRATION_DATABASE_URL', 'Process')
$env:REPLAYFORGE_MIGRATION_DATABASE_URL = $urlText
try {
    $before = (uv run --no-env-file alembic current 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0 -or $before -notmatch '\b0031\b') { throw 'EXPECTED_REVISION_0031_NOT_CONFIRMED' }
    uv run --no-env-file alembic upgrade 0033
    if ($LASTEXITCODE -ne 0) { throw 'ALEMBIC_UPGRADE_FAILED' }
    $after = (uv run --no-env-file alembic current 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0 -or $after -notmatch '\b0033\b') { throw 'REVISION_0033_NOT_CONFIRMED' }
} finally {
    if ($null -eq $previous) { Remove-Item Env:REPLAYFORGE_MIGRATION_DATABASE_URL -ErrorAction SilentlyContinue }
    else { $env:REPLAYFORGE_MIGRATION_DATABASE_URL = $previous }
}
```

This command performs only the forward `0031`→`0033` upgrade after the backup
hash and local target/role checks. It must be run only after the scoped migration
authorization above. The recovery plan is to stop writers on any error, preserve
all original journal rows, inspect actual revision/history read-only, and restore
the verified archive to a *new* database for reconciliation. Do not run either
downgrade after retained baseline preparation/receipt or image preparation
upload/spawn events exist.

## M3 one-run continuation — 2026-10-28

### Workbench gate evidence details

Updated the workbench verification contract and evidence panel to display each
available gate's phase, execution UUID/reference, provider operation UUID,
immutable image and configuration references, and workspace digest. Missing
and failed gate names from the authenticated verdict are shown when supplied.
Legacy/synthetic summaries without the additional optional fields remain
renderable and show `Unavailable`; display does not promote evidence or alter
gate policy. The standard Playwright configuration now accepts an isolated
`PLAYWRIGHT_WEB_PORT` and `PLAYWRIGHT_API_URL` so focused acceptance does not
need to stop existing local services.

Actual commands and results:

```powershell
cd apps/web
npm run build                                      # exit 0
npm run lint                                       # exit 0
npm run typecheck                                  # exit 0
$env:PLAYWRIGHT_WEB_PORT='3117'
npm test -- --config playwright.config.ts tests/workbench.spec.ts -g 'synthetic contract: rejected gate' # exit 0; 1 passed
```

The focused Playwright response was provider-intercepted synthetic contract
data. It validated rendering of a failed gate plus durable operation metadata;
it is not live execution evidence. JUnit and its recorded SHA256 are in
`docs/evidence/m3-workbench-gate-details.xml` and
`docs/evidence/m3-workbench-gate-details.json`. During test iteration, the
session-only Playwright config selected the wrong test directory, the standard
port was already occupied, and the first isolated run found an ambiguous test
locator. The standard config was made port-configurable, the locator was
narrowed, and the isolated rerun passed. Existing app processes were left
running.

### Production producer and suite-dispatch boundary

Added a narrow `ReceiptVerifier.inspect_existing_suite` path and a corresponding
`SignedSuiteInspection` result. It authenticates the exact replay receipt
signature against the durable plan reference, source tree, execution ID, and
JUnit byte digest; it requires the expected suite path tuple to equal the
plan's paths, each declared path's module class to appear in the report, and
every observed testcase to pass without skips. It returns only a correlated
receipt inspection and cannot authorize verification. Test-origin evidence
remains `TEST_TRANSPORT` and is rejected by the production gate verifier.
`TestCommandRequest` now admits the `EXISTING_SUITE` plan phase, but existing
dispatch/replay reservation journals do not yet persist or consume such a plan.

Actual focused validation:

```powershell
uv run --no-env-file pytest tests/unit/test_replay_receipts.py --junitxml=docs/evidence/m3-existing-suite-receipt-unit.xml -q
# exit 0; 31 passed
uv run --no-env-file ruff check packages/contracts/execution.py services/runner/receipts.py tests/unit/test_replay_receipts.py
# exit 0
uv run --no-env-file ruff format --check packages/contracts/execution.py services/runner/receipts.py tests/unit/test_replay_receipts.py
# exit 0
uv run --no-env-file mypy packages/contracts/execution.py services/runner/receipts.py
# exit 0
```

JUnit SHA256: `2f1fdcf6bf25e28e5ecef9c509b385ef76afae4debe4544ba2c36765c8df3498`.
All receipts in these tests use ephemeral test keys; this is contract logic,
not a real provider execution or trusted runtime receipt.

The repository still does not contain a production gate producer that loads
every phase binding from durable operation journals and signs only after
independent receipt verification. The existing durable replay submission,
preparation, and produced-receipt tables support `CANDIDATE` and `CLEAN_REPLAY`
only, and the phase is not yet part of replay reservation, submission, and
receipt persistence. The seven-gate consumer's `EXISTING_SUITE` binding is
therefore not backed by a separate, independently dispatched existing-suite
run. No synthetic candidate/clean result is substituted for it.

The next local engineering slice is to add an immutable existing-suite plan and
execution identity, a distinct durable dispatch/operation/preparation/receipt
record with the same lease/version/consent/budget fences and sticky uncertain
submission behavior, and an explicit suite-report verifier. This requires a
forward schema migration from the existing local head `0033`; it must be
rehearsed on disposable PostgreSQL and separately authorized before touching
the intended application DB (currently observed at `0031`). Until these
contracts exist, wiring a producer or marking the suite gate from the candidate
receipt would be unsound.

Runtime execution and trusted gate signing also remain unavailable as live
proof: there is no derived pytest image UUID, no independently trusted
capability assessor/collector receipt chain, and no separately authorized
diagnostic or checkout execution. The user-facing UI now exposes the durable
fields when a real authenticated verdict eventually contains them, but current

## 2026-10-28 continuation — existing-suite lifecycle and execution status

The updates below supersede the preceding statement that the durable replay
journal lacked an `EXISTING_SUITE` phase. No live cloud or checkout execution
occurred in this continuation.

### Existing-suite operation lifecycle

- Added forward migration `0034_existing_suite_replay.py` after `0033`. It
  expands replay submission and patched-materialization phase constraints and
  refuses downgrade if suite rows exist. It was applied only by the isolated
  disposable PostgreSQL test harness. The intended database remains at
  revision `0031`; no intended-database migration was attempted.
- The immutable replay reservation now includes a distinct suite plan and
  execution ID, validates exact run/source/patch/command bindings and admitted
  test paths, reserves the suite command budget, and rejects phase collisions.
  Dispatch uses the existing lease, consent, capability and version fences.
  A committed submission claim precedes provider POST; a known operation is
  durably bound and restart recovery returns it without a second POST. Unknown
  submissions remain sticky. Suite reports must match their own persisted
  operation ID, plan, execution ID, complete declared test-path manifest and
  signed JUnit report. Remote origin is required for gate evidence.
- Disposable PostgreSQL command:
  `uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_replay_dispatch.py --pytest-target tests/integration/test_replay_delivery.py --evidence-name m3-existing-suite-lifecycle-final.xml --timeout-seconds 300`
  Result: **37 passed, 0 failed, 0 skipped**, exit 0; one existing
  Starlette/AnyIO deprecation warning. It exercised the migration from the
  harness base through `0034`, duplicate-submit/restart recovery, operation
  correlation and suite evidence delivery. JUnit:
  `docs/evidence/m3-existing-suite-lifecycle-final.xml`.
- Additional focused unit command:
  `uv run pytest -q tests/unit/test_replay_pair.py tests/unit/test_replay_receipts.py`
  Result: **43 passed**, exit 0. This includes old reservation serialization
  compatibility and positive/negative suite report inspection. JUnit for the
  receipt-only 31-case suite is retained at
  `docs/evidence/m3-existing-suite-receipt-unit.xml`.
- An earlier combined API/lifecycle run reported **38 passed, 1 failed** due
  to an incorrect new test expectation (the local API returns 403 for a
  rejected bearer, not 401). The test now matches the established contract. The
  corrected focused disposable API command:
  `uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_workbench_api.py --evidence-name m3-execution-status-api-final.xml --timeout-seconds 180`
  returned **2 passed, 0 failed**, exit 0, with one existing deprecation
  warning. Evidence: `docs/evidence/m3-execution-status-api-final.xml`.

### Read-only execution status in API and workbench

Added owner-authenticated `GET /api/v1/runs/{run_id}/executions`, exposed by
both local and session BFF read allowlists. It reads persisted baseline/replay
submission, operation, observation, preparation and receipt state only. It
does not poll or mutate provider operations, execute, retry, or grant authority.
Observation bytes are rehashed and their operation binding is checked before
status is returned. The workbench displays phase-level planned, unknown,
known/pending, terminal-unverified, expired and receipt-retained-unverified
states separately from the seven-gate verification matrix. It explicitly says
those states cannot authorize verification.

Focused browser command:
`$env:PLAYWRIGHT_WEB_PORT='3020'; npm run test -- --grep 'execution lifecycle labels known operations'`
from `apps/web` returned **1 passed**, exit 0, using intercepted synthetic
responses only. JUnit: `docs/evidence/m3-execution-status-workbench.xml`.
`npm run build`, `npm run lint`, and `npm run typecheck` from `apps/web` all
returned exit 0 after the UI/API schema change. Targeted Python checks:
`uv run ruff check services/persistence/execution_status.py services/api/app.py services/persistence/replay.py services/orchestrator/replay_dispatch.py services/orchestrator/replay_collection.py services/orchestrator/replay_delivery.py services/orchestrator/produced_delivery.py tests/integration/test_replay_dispatch.py tests/integration/test_workbench_api.py`
and corresponding targeted `uv run mypy ...` both returned exit 0.

### Capability evidence retention — local implementation accepted

- Added `0035_capability_attestation_payload.py` after `0034`. It retains a
  bounded canonical signed assessor payload on new baseline and replay
  submissions. Legacy rows stay NULL and cannot be used for independent
  capability revalidation. Downgrade refuses while retained payloads exist.
- Baseline/replay dispatch now stores canonical signed bytes with the existing
  capability reference and checks the exact stored bytes when reconciling a
  baseline claim. Added `recheck_retained_capability()` to verify byte length,
  canonical serialization, SHA256 reference, assessor signature, freshness,
  exact command/image/config binding and required controls using injected
  independent assessor trust. This recheck grants no execution authority.
- Disposable PostgreSQL tests exercised the full migration chain through
  `0035`, including payload digest retention and size constraints:
  `uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_baseline_dispatch.py --evidence-name m3-capability-payload-retention-baseline.xml --timeout-seconds 240`
  → **14 passed**; and
  `uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_replay_dispatch.py --evidence-name m3-capability-payload-retention-replay.xml --timeout-seconds 240`
  → **22 passed**. Both used disposable PostgreSQL and exited 0; each reported
  one existing Starlette/AnyIO warning. Evidence paths are under
  `docs/evidence/` with those filenames. The first combined run had one
  expected archival-guard test mismatch; the migration's correct data-loss
  refusal was preserved, its error was aligned to the established
  `ARCHIVE_BASELINE_*` contract, and the baseline file passed on rerun.
- Focused unit command `uv run pytest -q tests/unit/test_runner_admission.py
  --junitxml=docs/evidence/m3-retained-capability-unit.xml` → **101 passed**,
  exit 0. It covers exact payload/reference validation and rejects altered
  signatures, wrong digest and test-origin assessments. Ruff and targeted mypy
  passed for admission, dispatch and migration code.

Historical status at the time of that entry (superseded by the 2026-10-28
durable gate producer continuation below): the production loader and derivation
were not yet implemented. No synthetic gate claims or live signature were
created by that earlier continuation.

### Unchanged external checkpoints

- Intended application DB: `rf_auth_local_d448de3d7a19`, still revision
  `0031`; verified backup and disposable migration rehearsal remain as recorded
  above. No migration authorization was supplied or used.
- Nebius image preparation: not submitted. There is no retained pytest-enabled
  derived image UUID. The five uploads and retained setup spawn remain a
  separately billable operation requiring explicit approval.
- Runtime qualification, live baseline/candidate/existing-suite/clean replay,
  independently trusted receipts and all seven live gate results: unavailable.
  No checkout fixture code, paid inference, PR or external write was performed.
  M3 and M4 remain open.

## 2026-10-28 — trusted gate envelope continuation

- Authenticated gate schema/purpose advanced to v4. The context now binds the
  four durable execution phases to image UUID, image digest, runtime
  configuration, and phase workspace digest. The three non-execution gates use
  the candidate runtime identity. Seven gate names and policy are unchanged.
- Added `ProductionGateSigner`, which accepts an externally provisioned signing
  callback and explicit key ID. It stores or generates no key, refuses
  TEST_TRANSPORT payloads, and sanitizes signer failures. `GateVerifier` remains
  separately injected with the trusted public key.
- Added `VerificationJournal.get_verified()` to independently validate the
  persisted envelope signature and actual retained artifact manifest after
  persistence. A disposable PostgreSQL tamper test recomputed the row digest and
  run reference after changing the signature; independent revalidation still
  denied it.
- Added image UUID to the workbench verification detail and enabled durable
  produced-replay delivery to include the separately planned existing-suite
  producer journal. No automatic gate finalization was enabled.

Focused results:

- `uv run pytest tests/unit/test_gate_signing.py tests/unit/test_authenticated_gates.py tests/unit/test_verifier_gates.py -q` — **45 passed**, exit 0. Synthetic signing fixtures only.
- `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_verification_journal.py --evidence-name m3-gate-persistence-revalidation.xml --timeout-seconds 300` — **33 passed, 0 failed, 0 skipped**, exit 0 on disposable PostgreSQL 18.6. Includes external signer-to-journal acceptance and persisted tamper rejection. Evidence: `docs/evidence/m3-gate-persistence-revalidation.xml`.
- `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_produced_delivery.py --evidence-name m3-produced-suite-delivery.xml --timeout-seconds 300` — **5 passed, 0 failed, 0 skipped**, exit 0 on disposable PostgreSQL 18.6. This includes a synthetic handoff with a separately journaled EXISTING_SUITE producer and retained suite receipt/report. Evidence: `docs/evidence/m3-produced-suite-delivery.xml`.
- Targeted `ruff check`, `ruff format --check`, and `mypy` for verifier/evidence/journal modules — exit 0.
- `npm run build`, `npm run lint`, and `npm run typecheck` in `apps/web` — exit 0. `PLAYWRIGHT_WEB_PORT=3123 npm run test -- --grep 'rejected gate, inert diff and hash-checked artifact preview'` — **1 passed**, exit 0; the fixture checks image UUID rendering and mocks the read-only executions response. Evidence: `docs/evidence/m3-gate-image-uuid-workbench.xml`.

Historical status at that point (superseded by the 2026-10-28 durable gate
producer continuation below): the durable loader and deterministic derivation
were not implemented. No signed envelope or VERIFIED transition was created in
that earlier continuation.

Unchanged external state: intended DB remains `0031` (local head `0035`); no
Nebius operation, checkout execution, paid inference, PR, or external write was
performed. Runtime qualification and genuine live acceptance remain blocked.

## 2026-10-28 — durable gate producer continuation

Implemented `services/orchestrator/production_verification.py` as an internal
producer that accepts an owner/run plus the current worker lease and operator
injected phase trust. It resolves the source manifest, consent, replay
reservation, baseline action/receipt/submission/preparation, retained assessor
bytes, baseline operation history, replay plans/operation IDs/preparations/
receipts, source and patched materializations, reproduction, and admitted patch
from PostgreSQL. It rejects missing/expired records, TEST_TRANSPORT trust,
stale leases, revoked consent, operation/receipt disagreement, and source,
patch, image, configuration, workspace, artifact or capability binding
mismatches. The producer rechecks retained receipt/capability signatures,
derives seven fixed gate entries, signs only through the injected external
`ProductionGateSigner`, calls the existing transactional verification journal,
and independently revalidates already persisted envelopes on reconciliation.
Produced replay delivery can pass the producer into the retained evidence
handoff; without injected production trust the handoff remains VERIFYING and
does not claim a verdict. Consent revocation and final verification acceptance
now serialize using a transaction advisory lock, avoiding extra UPDATE rights
on `repository_grants`.

Focused checks:

- `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --pytest-target tests/integration/test_verification_journal.py --evidence-name m3-production-gate-acceptance-final.xml --timeout-seconds 300`
  → **40 passed, 0 failed, 0 skipped**, exit 0 on the disposable PostgreSQL
  harness. One existing Starlette/AnyIO deprecation warning. Evidence:
  `docs/evidence/m3-production-gate-acceptance-final.xml`. This covers
  owner/lease/consent denials, missing baseline records, TEST_TRANSPORT trust,
  signing/persistence, persisted signature tampering, and consent-revocation
  races. It does not cover later-phase mismatch cases or a valid four-phase
  producer acceptance.
- `uv run pytest -q tests/unit/test_authenticated_gates.py tests/unit/test_gate_signing.py tests/unit/test_verifier_gates.py --junitxml=docs/evidence/m3-production-gate-signing-final.xml`
  → **45 passed**, exit 0. These are deterministic/synthetic contract tests.
- Targeted `uv run ruff check` and `uv run ruff format --check` for producer,
  delivery, journal, consent and tests passed. Targeted `uv run mypy` on the five
  production modules passed. No new migration was needed; the disposable
  harness applied the existing migration chain through local head `0035`.

This is an implementation continuation, **not producer acceptance or M3
completion**. The current shared integration fixture has no valid retained
baseline preparation/submission/operation chain, source materialization and
four complete phase assessor/receipt bindings. Consequently, no positive
synthetic four-phase finalization test was possible with it, and no run advanced
to VERIFIED. The production producer is not configured in application startup
because external signer, receipt collector and capability-assessor trust
identities are not provisioned there; the optional production handoff must not
be treated as live orchestration wiring. The next local task is to build a
disposable-PostgreSQL full four-phase fixture and exercise successful signing,
idempotent finalization and adversarial evidence rejection, then register the
producer only through explicit trusted configuration.

The final test run supersedes earlier failed attempts. The first added tests
tried to mutate consent and replay result rows through the least-privilege
runtime role; PostgreSQL correctly denied the writes. Subsequent tests use the
disposable harness migration identity for consent mutation, and invalid later
phase tests were removed because the shared fixture fails earlier on missing
baseline evidence. No intended application database was modified.

Unchanged external state: intended DB remains revision `0031` (local head
`0035`); no Nebius preparation or diagnostic was submitted; no derived image
UUID, live runtime qualification, checkout execution, trusted live receipts,
seven live gate result, PR or external write exists. M3/M4 remain open. The
minimal future authorization checkpoints are intended-DB migration approval,
one billable retained image-preparation operation, separately approved runtime
diagnostic/live inference where charged, and authenticated live source consent.

### Four-phase producer acceptance continuation — 2026-10-28

The loader's replay-plan path check was tightened to require the authorized source test paths plus the separately retained reproduction test path in the EXISTING_SUITE plan, with CANDIDATE and CLEAN_REPLAY bound to exactly the generated reproduction path. The path rule was reviewed against the existing `TestCommandRequest` constraint that the reproduction path must appear in test paths.

Actual checks:

- `uv run pytest -q tests/unit/test_authenticated_gates.py tests/unit/test_gate_signing.py tests/unit/test_verifier_gates.py tests/integration/test_production_verification_loader.py --junitxml=docs/evidence/m3-four-phase-current-check.xml` -> **45 passed, 5 skipped** because the direct invocation did not configure PostgreSQL; exit 0. This is a unit/preflight result only.
- `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --pytest-target tests/integration/test_verification_journal.py --evidence-name m3-four-phase-producer-recheck.xml --timeout-seconds 300` -> **40 passed, 0 failed, 0 skipped**, exit 0 on the disposable PostgreSQL cluster; one existing Starlette/AnyIO deprecation warning. Migration rehearsal used the harness disposable database, not the intended application database.
- `uv run ruff check services/orchestrator/production_verification.py tests/integration/test_production_verification_loader.py`, `uv run ruff format --check ...`, `uv run mypy services/orchestrator/production_verification.py`, and `git diff --check` -> exit 0. Git reported only existing line-ending normalization warnings.

Evidence: `docs/evidence/m3-four-phase-current-check.xml` and `docs/evidence/m3-four-phase-producer-recheck.xml`.

This does **not** meet the requested acceptance criteria. No complete positive four-phase PostgreSQL fixture has invoked `ProductionGateProducer.finalize`; no seven-PASS v4 envelope was persisted from phase-complete fixture evidence; no run has been shown to advance to VERIFIED exactly once. The test run covers existing denial, signing journal and consent race cases, not all newly listed adversarial mutations. Production signer, receipt verifier and assessor trust are still not configured at worker/application startup; produced-delivery supports explicit injection but the actual four-phase workflow completion is not registered with a trust-configured worker. Workbench remains a read-only consumer of persisted verification status and has no new live state to show.

Current boundaries remain unchanged: intended DB revision 0031; no intended DB migration; no Nebius operation, live checkout execution, paid inference or PR. Synthetic test records are not live evidence. The fixture and positive finalization described below supersede the earlier “no positive four-phase test” status. Remaining engineering includes the broader mutation/race matrix, production worker trust composition, and actual workflow completion registration. Do not mark M3 complete until live checkout execution and all seven trusted live gates pass.

### 2026-10-28 — Positive durable four-phase producer acceptance

Added and executed `test_production_verification_finalizes_complete_four_phase_run` on the disposable PostgreSQL harness. The test persists a synthetic source manifest, source materialization, reproduction, baseline plan/operation/receipt, patch lineage, all three replay phase plans and operation results, retained capability-assessor payloads, signed receipts and artifacts. It invokes the actual `ProductionGateProducer` through `deliver_produced_replays`; checkout/repository code is not executed. Test-only Ed25519 identities are injected explicitly and the test is labeled synthetic.

Exact command:

```text
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-four-phase-positive-acceptance-final.xml --timeout-seconds 300
```

Result: **8 passed, 0 failed**, exit 0 on disposable PostgreSQL. The harness rehearsed the existing migration chain through local head 0035 in its disposable database. Warnings: existing Starlette/AnyIO deprecation and pytest `record_property`/xunit2 compatibility warning; the emitted JUnit contains the recorded acceptance properties. Evidence: `docs/evidence/m3-four-phase-positive-acceptance-final.xml`.

The passing testcase records synthetic run `0de4b1ac-f061-44f1-98a4-f72f4883d9c5`, envelope ref `sha256:c74f71883ff8699466945f607adf2ea58cf0b3d3c5397221022bf302c47eb991`, and the following phase execution/operation bindings: BASELINE `ee2fbf12-586b-4af7-ad0d-3151c6d78f42` / `52360e3a-de89-48b9-9256-b54792425f95`; CANDIDATE `0516eb71-6ac1-471e-bec5-d816c8b77ce0` / `0081a40e-1ffd-49c7-9be5-fb97c36593fc`; EXISTING_SUITE `467d8ad2-1155-4179-bc55-7f60c2ce586c` / `66440015-3c5f-4dcf-83d4-6d62ac01a4a9`; CLEAN_REPLAY `3be5aaac-3dd0-46b2-9f1a-ef8150d2d260` / `e194f051-c417-4bf6-8f28-e77a77df8c7f`. The same JUnit records each gate status, independent signature/artifact revalidation, the VERIFIED transition, and duplicate finalization returning the same reference/version while retaining one `verification_results` row. The seven derived gates were all PASS: `BASELINE_REPRODUCED`, `PATCHED_REGRESSION_PASS`, `EXISTING_SUITE_PASS`, `CLEAN_REPLAY_PASS`, `PATCH_SCOPE_PASS`, `ARTIFACT_INTEGRITY_PASS`, `SECURITY_GATE_PASS`.

The test-first attempts are retained as `m3-four-phase-positive-red.xml`, `m3-four-phase-positive-baseline-red.xml`, `m3-four-phase-positive-baseline-red2.xml`, and `m3-four-phase-positive-acceptance-attempt*.xml`. They exposed and led to fixes for an incomplete baseline fixture, incorrect Git blob IDs in fixture records, reproduction evidence being unreadable in later/terminal stages, a query against nonexistent `replay_submissions.expires_at`, mutable run-version data in retained security evidence, and fixture collector-key mismatch. The production loader now treats an existing replay submission row as active only after its persisted plan, origin, reservation, preparation, receipt and capability checks; it no longer references the absent expiry column. The security artifact omits mutable run version, which is already fenced by the signed envelope and transactional acceptance. Retained reproduction evidence is readable through terminal reconciliation, while write APIs continue to enforce lifecycle admission.

Additional focused checks: `uv run pytest -q tests/unit/test_reproduction_handoff.py tests/unit/test_gate_signing.py` -> **16 passed**; targeted Ruff check, `ruff format --check`, `mypy services/orchestrator/production_verification.py services/orchestrator/reproduction.py`, and `git diff --check` -> exit 0 (Git emitted existing LF/CRLF normalization warnings). The constructor rejects TEST_TRANSPORT origin and incomplete phase trust; added integration coverage also rejects a missing signer and signer ID absent from the verifier's trusted key set. These checks do not establish production signer/assessor provisioning or a worker startup composition.

Remaining: the repository has no production replay-worker bootstrap/startup entry point that composes externally provisioned gate signer, receipt collector and capability-assessor trust, and current `deliver_produced_replays` only invokes finalization when a trusted producer is explicitly supplied. I did not put signing keys in the API process or invent production trust configuration. The full requested finalization mutation/race matrix is not yet covered by the positive fixture; existing denial/journal tests cover owner, lease, consent, test-origin, signing and persistence checks but not every phase-level mutation. The intended database remains at 0031; no Nebius operation, checkout execution, paid inference, intended DB migration or external write occurred. M3/M4 remain open.

### 2026-10-28 — Worker startup and finalization acceptance update

This addendum supersedes the earlier statements immediately above that no
positive durable four-phase finalization test existed or that no worker
composition was available. It does not convert synthetic evidence into live
M3 acceptance.

Implemented `services/orchestrator/verification_worker.py` as the trusted host
composition and restart-safe finalizer. Configuration is read explicitly from
the worker database environment, requires exact database/schema/role binding,
bounded connection/query timeouts and TLS `verify-full` for non-loopback DBs.
Phase receipt/assessor trust, external gate signer and gate verifier are injected
objects; production construction rejects test-named identities, missing trust,
privileged roles, and missing schema/table privileges. No key generation,
provider transport, or provider retry is present. `tick` claims only retained
VERIFYING evidence bundles through fenced leases; `serve` is bounded and
cooperatively stoppable. `deliver_produced_replays(..., defer_finalization=True)`
retains the complete authenticated evidence bundle before the worker finalizes,
so restart after that durable checkpoint recovers through journal reads only.
`scripts/run_verification_worker.py` is the bounded process entry point. It
requires explicit `--run`, a deployment-owned
`REPLAYFORGE_VERIFICATION_TRUST_PROVIDER` module exporting
`provide_verification_trust()`, database configuration, and a worker UUID. It
does no work without `--run` and exits safely when trust cannot be imported;
it also rejects inherited GitHub, Nebius, Tavily, auth-database and operator
bearer credentials. The repository intentionally does not supply a production
trust module.

The extended `test_production_verification_finalizes_complete_four_phase_run`
fixture uses disposable PostgreSQL, fake provider evidence and explicitly
injected test-only cryptographic identities. It is synthetic by design and
executes no checkout code. Its positive case records run
`722f9d2d-dcfe-42b2-a1ba-8bbbd49a18aa`, envelope
`sha256:e4dc81933114b377393642f6a46a36ace8ccb6692c73a169f96d4193d27f77e6`,
all four phase/execution/operation bindings, seven PASS gates, independent
persisted signature verification, one VERIFIED transition, stable duplicate
finalization, restart recovery, one winner under two concurrent workers, and
cooperative shutdown. Exact values are retained in
`docs/evidence/m3-production-worker-final-acceptance.xml`.

Disposable acceptance command:

```text
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-production-worker-final-acceptance.xml --timeout-seconds 900
```

Result: **22 passed, 0 failed**, exit 0 on the isolated PostgreSQL 18.6 harness.
Fourteen negative cases reject missing phase, swapped operation, wrong source
commit, changed source manifest, patch lineage mutation, missing suite receipt,
altered retained bundle, runtime binding mutation, consent revocation, expired
assessor, untrusted collector signature, modified regression artifact, lease
conflict, and budget violation. Each leaves the run VERIFYING with zero
verification rows. The positive test includes restart, idempotency, concurrency
and shutdown checks. Test-only trust is refused in production mode. Two warnings
remain: upstream Starlette/AnyIO deprecation and pytest `record_property`
compatibility with xunit2. Earlier failed attempts are preserved at
`m3-production-worker-adversarial.xml`,
`m3-production-worker-adversarial-rerun.xml`, and
`m3-production-worker-source-mismatch.xml`; they exposed test construction
issues, including a first “wrong commit” value that accidentally equaled the
fixture commit. The final corrected run is the accepted evidence.

Additional focused checks:

- `uv run pytest -q tests/unit/test_verification_worker.py tests/unit/test_reproduction_handoff.py tests/unit/test_gate_signing.py` -> **22 passed** after adding CLI startup-denial and inherited-credential checks.
- Targeted Ruff check and format check for worker, delivery code and tests -> exit 0.
- `uv run mypy services/orchestrator/verification_worker.py services/orchestrator/produced_delivery.py` -> exit 0.
- CLI checks: no `--run` -> exit 2 without startup; `--run` with missing external trust provider -> exit 2 without DB access.
- `uv run python -m scripts.test_postgres --pytest-target tests/integration/test_workbench_api.py --pytest-target tests/integration/test_produced_delivery.py --evidence-name m3-worker-status-workbench-api.xml --timeout-seconds 600` -> **7 passed**, exit 0; one existing Starlette/AnyIO deprecation. This confirms retained-status/API delivery compatibility; no UI source changed.

Live readiness remains incomplete: this provides a programmatic worker host
composition, but production signer, collector verifier and capability-assessor
identities are not provisioned into an operational host. The intended database
remains revision `0031`, local Alembic head is `0035`; the protected backup has
SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`,
and restore rehearsal succeeded only on disposable PostgreSQL. Intended-DB
migration approval and least-privilege worker grants remain pending. The
retained image-preparation plan has not been submitted; no derived image,
runtime qualification, live checkout phase, paid inference or live seven-gate
envelope exists. No intended DB mutation, Nebius call, repository write or PR
occurred. M3/M4 remain open.

### 2026-10-28 — Expanded worker security matrix

This result supersedes the earlier worker addendum's 22-test/14-case matrix.
Extended the same positive four-phase fixture with distinct persisted mutations
for an altered EXISTING_SUITE receipt signature, image UUID, runtime
configuration reference, and workspace digest. No separate fixture or shortcut
producer was added.

Command:

```text
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-production-worker-security-matrix.xml --timeout-seconds 900
```

Result: **26 passed, 0 failed**, exit 0 on disposable PostgreSQL 18.6. The
positive synthetic run was `1be3c4e1-95e1-4007-9c7b-42b1010e4afe`; signed
envelope `sha256:2a8b14fd46c23b0e8fc1ddc81994b6aab1b9f59fb94b661c9b1f92cb81b80173`.
The four phase execution/operation pairs, seven PASS gate names, independent
signature verification, VERIFIED transition, idempotent re-finalization,
restart recovery, concurrent finalizers and shutdown are recorded in
`docs/evidence/m3-production-worker-security-matrix.xml`. Eighteen adversarial
variants remained VERIFYING with zero verification rows, including the newly
added suite-signature/image/configuration/workspace cases. Existing
`test_verification_journal.py` consent-serialization tests cover the
revocation-versus-acceptance lock boundary; they do not simulate a remote
provider operation.

M3 is still not live-accepted: production trust-provider deployment and actual
trusted runtime evidence remain outstanding. The intended database remains
0031, no Nebius operation was submitted, and the fixture did not execute
checkout code.

### 2026-10-28 — Deployment trust composition and readiness recheck

Added `services/orchestrator/deployment_trust.py`. The worker trust provider
loads a strict public Ed25519 trust document with exactly four phase bindings,
distinct gate/collector/assessor key identities, validity windows, image and
runtime references, and runner identities. It obtains signing only through an
operator-supplied module implementing `provide_signing_backend()`; the returned
key ID and public key must match the configured gate signer. The module neither
generates keys nor reads private signing bytes. `.env.example` now shows empty
trust-provider settings. Exact config schema, deployment guardrails, and
operator steps are in
`docs/evidence/m3-trust-provisioning-and-live-readiness.md`.

Focused unit command:

```text
uv run pytest -q tests/unit/test_deployment_trust.py tests/unit/test_verification_worker.py
```

Result: **24 passed**, exit 0. The trust tests cover composition, missing or
invalid role keys, signer mismatch, invalid validity windows, unsupported
algorithm, test identity rejection, cross-role identity reuse, malformed PEM,
duplicate JSON key, config-file/provider loading, missing config, and symlink
rejection.

Disposable PostgreSQL command:

```text
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-deployment-trust-worker-startup.xml --timeout-seconds 900
```

Result: **27 passed, 0 failed in 180.15 seconds**, exit 0 on isolated
PostgreSQL 18.6 (20 warnings: existing Starlette/AnyIO deprecation and pytest
`record_property`/xunit2 compatibility warnings). This is
synthetic worker startup and security-matrix evidence only. Ruff check, Ruff
format check, and targeted mypy passed. Evidence:
`docs/evidence/m3-deployment-trust-worker-startup-key-isolation.xml` (prior
runs: `docs/evidence/m3-deployment-trust-worker-startup-final.xml` and
`docs/evidence/m3-deployment-trust-worker-startup.xml`). The trust-role parser
rejects role overlap by key ID and by public-key material, even when the same
Ed25519 key is relabeled under another ID.

Readiness recheck: `uv run --no-env-file alembic heads` reports `0035 (head)`.
The protected backup recorded in `m3-database-backup.json` has SHA256
`d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`; the
archive restore check previously passed against a disposable database. The
intended database remains at `0031`; migration files form
`0031 -> 0032 -> 0033 -> 0034 -> 0035`. No intended DB write occurred. The
authenticated local image-preparation dry-run returned
`DENY_REMOTE_ACTION_NOT_SELECTED` / `NOT_RUN`, confirmed the fixed base image,
plan and installer digests and five local wheel hashes, and sent no requests.
Read-only journal reconciliation found one historical failed OCI import and
zero matching pytest-preparation attempts; no new attempt was created.

Remaining blockers are operator provisioning of real signer/KMS and
collector/assessor trust, scoped authorization for applying 0032–0035 to the
intended DB, and separate approval for the five uploads plus one retained
Nebius preparation spawn. After that, runtime confinement qualification and
all four real checkout executions with independently trusted receipts remain
necessary. There is no derived image UUID or genuine live gate result. M3/M4
remain incomplete; no live operation, checkout execution, paid inference,
repository write, or PR occurred.

### 2026-10-28 — Trust provisioning and live-operation preflight

The worker trust contract was rechecked in
`services/orchestrator/deployment_trust.py`,
`services/orchestrator/verification_worker.py`,
`services/verifier/signing.py`, `services/runner/receipts.py`, and
`services/runner/admission.py`. Production envelopes and receipts use Ed25519.
The gate signer must be externally provisioned and its key ID/public key must
match the configured gate verifier. Each phase requires a distinct, explicitly
trusted receipt collector and independent capability assessor key bound to the
phase runner/image/configuration. The accepted signing contract specifies an
operator-provisioned KMS/HSM signer. A local adapter endpoint is acceptable
only if it delegates to that approved external signing authority; a local
software key file or app-generated key is not compliant. Trust loading also
rejects cross-role public-key material reuse even when different key IDs are
configured; the 24 focused tests include verifier/collector and
collector/assessor alias cases.

Environment inspection found no configured worker trust provider, trust
document, signer provider, worker identity, or verification database role. The
real CLI was invoked with the deployment-trust provider selected and exited 2
before attempting database startup, confirming fail-closed handling. No actual
production worker start, signing operation, or independent production
signature verification is possible until the operator provisions these
identities. Test-only startup/signing acceptance remains the 24 unit and 27
disposable PostgreSQL test results above.

Fresh read-only evidence: `docs/evidence/m3-trust-live-preflight-20261028.json`.
The protected backup hash was rechecked and matches
`d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. A
read-only transaction using `rf_migrate_d448de3d7a19` confirmed intended DB
`rf_auth_local_d448de3d7a19` remains at `0031`; local head remains `0035`.
The same read-only catalog review found no dedicated verification-worker login
role, so its least-privilege DB identity and grants still require operator
provisioning after the migration.
Migrations form `0031 -> 0032 -> 0033 -> 0034 -> 0035`; disposable harness
acceptance on PostgreSQL 18.6 passed at head. The worker integration run itself
used a fresh disposable database. A separate restored-backup rehearsal then
validated the actual 0031 data snapshot through 0035, described below; no
intended DB mutation occurred.

**Restored backup migration rehearsal:** the protected custom-format backup was
restored as migration owner into uniquely named disposable database
`rf_rehearse_m3_7363a511cf3c456b921c5313d5c69218`. The source and restored clone
both reported 0031, with image-import attempt/event/baseline-action counts
`1/3/0` and valid image-event hashes. `uv run --no-env-file alembic upgrade
0035` exited 0 on the disposable clone. Post-migration revision was 0035;
counts and event hashes remained unchanged; the clone was dropped. Backup
SHA256 rechecked as
`d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. Evidence:
`docs/evidence/m3-disposable-0031-to-0035-migration-rehearsal-attempt2.json`.
The first harness attempt is preserved at
`docs/evidence/m3-disposable-0031-to-0035-migration-rehearsal-attempt1.json`;
it restored successfully but used libpq conninfo where Alembic requires a
SQLAlchemy URL. The wrapper was corrected and rerun successfully.

The image journal was read in a read-only transaction. It contains only the
old failed OCI import (`dfef78f7-c4a6-420f-b279-85e7853f4e49`, terminal failed
operation `01a17900-0b82-7006-9584-77d718afd5fa`) with valid event hashes; no
matching pytest preparation attempt exists. All five wheel sizes and SHA256
values, base image UUID `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, request digest
`15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`, and
installer digest `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`
were revalidated. The planned spawn has networking disabled, empty guest
environment, environment inheritance disabled, 300-second timeout, 64 MiB
layer cap, and retained image (`disposable=false`). Dry-run status remained
`NOT_RUN`; no provider POST was submitted.

Two separate authorizations remain before those operations: (1) one migration
from 0031 to 0035 on the intended DB using the migration-owner identity, after
immediate backup hash verification; command `uv run --no-env-file alembic
upgrade 0035`; and (2) five wheel uploads plus one retained Nebius setup spawn
bound to the exact image/request/installer digests above. The second operation
may incur charges; no local estimate is available. Both checkpoints and
post-operation checks are specified in
`docs/evidence/m3-trust-provisioning-and-live-readiness.md`. Neither operation
was performed or authorized here. Runtime qualification and genuine checkout
execution remain required; M3/M4 stay incomplete.

## M4 local evaluation and submission preflight — 2026-10-28

Added a bounded, non-executing evaluation inventory/accounting path in `services/runner/benchmark_evaluation.py` and `scripts/report_m4_evaluation.py`. It reports exact case availability and denominators and labels output `UNAUTHENTICATED_AGGREGATE`; it cannot execute fixtures or establish trusted gates. `benchmarks/m4-evaluation-input.json` records one available but unexecuted `checkout_retry` case, absent ETL and concurrency cases, and no approved hidden variation. Generated evidence at `docs/evidence/m4-evaluation-status.json` reports 1 available, 3 unavailable, 0 attempts, 0 live attempts; rates are null. The explanation and rerun command are in `docs/evidence/m4-evaluation-status.md` and `docs/evaluation.md`.

Added `test_publication_rejects_candidate_that_edits_regression_test`; the existing patch admission policy rejected a proposed change to `checkout/tests/test_payments.py`. Result: `uv run pytest -q tests/unit/test_benchmark_evaluation.py tests/unit/test_publication_patch.py -k "benchmark or publication_rejects_candidate_that_edits_regression_test" --junitxml=docs/evidence/m4-benchmark-evaluation-unit.xml` -> 8 passed, 16 deselected, exit 0. Ruff, Ruff format check and targeted mypy passed for these files. This rejection is synthetic local policy evidence, not a live candidate execution.

Created `docs/submission/demo-narration.md` for a truthful local walkthrough. The workbench displays persisted execution phases, verification gates, artifact previews and review/publication controls. It now includes a read-only evaluation panel backed by the explicitly unauthenticated inventory snapshot. No qualified fixture runtime, production trust, live checkout verification, actual PR, or benchmark attempts exist. M3/M4 remain open, and no external operation was submitted.

## M4 critical-path work after the local demo checkpoint — 2026-10-28

Evaluation report v2 preserves per-attempt trace, outcome, failure category,
evidence references, model/provider, cost estimate and latency fields. The
current report still has 0 attempts, so no measured results or rates are
claimed. The focused M4 security matrix passed 280 local tests; disposable
approval/publication/research integration passed 45; the combined API/browser
suite passed 15. Evidence: `m4-security-matrix-20261028.xml`,
`m4-critical-security-integration-20261028.xml`, and
`m4-critical-path-web-20261028.xml`. These are local/fake-transport tests and do
not satisfy live M3/M4 acceptance.

Read-only prerequisite recheck: backup SHA256 still matches the retained record;
intended DB remains at 0031 as queried by `rf_migrate_d448de3d7a19`, while local
Alembic head remains 0035. No migration or cloud operation was performed. The
worker trust document, KMS/HSM signer adapter, independent production verifier,
collector/assessor identities and least-privilege worker DB role remain missing.

## M3 operator readiness and least-privilege correction — 2026-10-28

The worker trust contract was reviewed directly in
`services/orchestrator/deployment_trust.py` and
`services/orchestrator/verification_worker.py`. It requires a strict
operator-owned public trust document, an externally injected `sign_bytes(bytes)`
adapter whose key ID and Ed25519 public key exactly match the configured gate
signer, separate collector and assessor anchors for each of four phases, and
qualified phase image/configuration/runner bindings. No production trust values
or worker workload identity are configured. A non-deployable field template is
available at `docs/evidence/m3-verification-trust.production.template.json`.

KMS compatibility review found Google Cloud KMS software protection with
`ASYMMETRIC_SIGN` / `EC_SIGN_ED25519` to be the smallest documented fit for the
current pure-Ed25519 contract: the public algorithm table documents raw
PureEdDSA input, and the KMS key hierarchy docs say raw key material cannot be
viewed/exported by cloud principals. A representative synthetic v4 envelope is
7,648 bytes. Google documentation gives a 64 KiB software KMS request limit,
but Ed25519 is not in the reviewed Cloud HSM algorithm table; AWS KMS limits
direct message signing to 4,096 bytes. This remains an option for the operator
to select, not a provisioned signer or successful KMS test. If HSM is mandatory,
the existing Ed25519 contract needs a separately reviewed compatible provider
or algorithm change. References and exact rationale are recorded in
`docs/evidence/m3-trust-provisioning-and-live-readiness.md`.

Read-only intended database verification: database
`rf_auth_local_d448de3d7a19`, connected as migration owner
`rf_migrate_d448de3d7a19`, remained at revision `0031`; local Alembic head is
`0035`. Protected backup SHA256 remains
`d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. The
dedicated verification-worker role does not yet exist. Prepared
`docs/evidence/m3-verification-worker-grants.sql` for post-migration operator
provisioning; it includes exact read tables, two inserts, only required
column-scoped updates, and assertions against privileged role attributes,
memberships and auth-credential reads. It was not applied.

One focused local code correction addressed the least-privilege mismatch:
worker startup previously demanded table-wide UPDATE on `runs` and
`job_leases`, while the worker changes only `runs.checkpoint/version` and five
lease columns. Startup now checks those exact column privileges. The disposable
startup acceptance test revokes table-wide UPDATE, grants only those columns,
proves the real worker starts, then restores harness defaults. First red
acceptance exposed `VERIFICATION_WORKER_DATABASE_ROLE_DENIED`; after the
correction, `uv run python -m scripts.test_postgres --pytest-target
tests/integration/test_production_verification_loader.py --evidence-name
m3-worker-column-grants-green.xml --timeout-seconds 900` passed **27 tests** on
disposable PostgreSQL 18.6 (0 failed, 201.58 seconds). Ruff, format check, and
targeted mypy passed. Evidence: `docs/evidence/m3-worker-column-grants-green.xml`.

Fresh read-only image-journal reconciliation as `rf_image_journal_writer`
confirmed one historical failed OCI import, attempt
`dfef78f7-c4a6-420f-b279-85e7853f4e49` / operation
`01a17900-0b82-7006-9584-77d718afd5fa`, with valid event hashes, and zero
matching pytest-preparation intents. All five wheel sizes and SHA256 hashes
match the fixed manifest. The base image, request digest, and installer digest
remain unchanged. No Nebius operation was sent.

No intended database migration, worker-role creation/grant, cloud KMS resource,
Nebius request, checkout execution, or paid inference occurred. Operator
authorization/provisioning is still required for: selecting and provisioning
production trust, creating/granting the dedicated worker role, upgrading the
intended database 0031 to 0035, and separately submitting the billable five
wheel uploads plus retained setup spawn. Runtime qualification and all genuine
checkout phases remain blocked behind those prerequisites. M3 and M4 remain
incomplete.

## Azure-first ES256 profile assessment — 2026-10-28

Official Microsoft algorithm tables document P-256/ES256 for Key Vault and
Managed HSM but do not list Ed25519/EdDSA. To retain historical v4 unchanged, a
separate v5 envelope, strict Azure key-version-pinned signer/verifier and
Azure SDK pins were added. The Azure signature is over SHA-256 of canonical
unsigned envelope bytes and requires an HSM-backed P-256 key. The local adapter
suite passed **43 tests** (including existing Ed25519 v4 verifier/signing
tests); Ruff, formatting, targeted mypy and `git diff --check` passed. JUnit
evidence is `docs/evidence/azure-es256-trust-focused.xml` and details are in
`docs/evidence/azure-es256-trust-assessment.md`.

## Azure ES256 v5 durable verification acceptance — 2026-10-28

Added a separately versioned v5 ES256 path through the real
`ProductionGateProducer`, verification journal, retained-record decoder,
evidence verifier, and worker. Ed25519 v4 remains the historical profile; new
records identify version 4 or 5 and retain exact canonical envelope bytes in
the additive migration 0036 columns. Old v4 records with no versioned-envelope
columns remain readable by the original v4 verifier. The finalization boundary
rejects mismatched signer/verifier profiles and wrong ES256 key-version trust.

Synthetic disposable PostgreSQL acceptance evidence:

- `test_production_verification_finalizes_complete_four_phase_run[positive_v5]`
  persisted four phases and operation bindings, derived the seven required
  PASS gates, persisted a v5 envelope, independently verified its signature,
  advanced the run to VERIFIED once, survived worker restart/concurrent
  finalization, and returned the same reference/version on repeat.
- The v5 case confirmed stored `envelope_bytes == canonical(signed)` and
  rejected a mutated retained envelope column.
- `test_production_gate_rejects_v4_v5_profile_confusion` rejects crossed
  profiles. All fixture identities and signatures are synthetic and are not
  production trust or live execution evidence.
- Final disposable run: **64 passed, 0 failed, 0 errors, 0 skipped** in
  222.54 seconds; `docs/evidence/m3-azure-es256-v5-durable-acceptance-final.xml`.
  The `positive_v5` synthetic run ID is
  `9d7ad77d-1d7f-44aa-ad01-83824c1d9b2f`; its retained envelope reference is
  `sha256:da39950e8eb83ee0842798a335352f57d34b2c725a555746333031d9233ec1b2`.
  Persisted phase execution/operation IDs:
  `BASELINE 0e75e9a2-20be-47b6-8fbe-ae6d1e2c37ca / c0ddcb07-83bd-4c29-b8bb-39e300e04cae`;
  `CANDIDATE 385b044e-725f-4d53-92b6-be8d01c6e816 / 75289818-1d9f-4889-b219-7ef744cf00aa`;
  `EXISTING_SUITE 8f830775-8b72-45fe-9cb3-6df5ab5d395e / e99e89fe-c490-488c-aecd-e32db398d730`;
  `CLEAN_REPLAY 812a9da9-7800-4c5a-94a7-9c92be2a6aba / eea58437-339d-4e98-b176-88278a0866ea`.
  All seven gates passed: `BASELINE_REPRODUCED`, `PATCHED_REGRESSION_PASS`,
  `EXISTING_SUITE_PASS`, `CLEAN_REPLAY_PASS`, `PATCH_SCOPE_PASS`,
  `ARTIFACT_INTEGRITY_PASS`, and `SECURITY_GATE_PASS`.
- Focused checks: 49 unit tests passed; Ruff and targeted mypy passed;
  `git diff --check` passed with only existing line-ending normalization
  warnings. Exact commands and Azure public-price evidence are recorded in
  `docs/evidence/azure-es256-trust-assessment.md`.

The actual worker host is not configured: the present runnable entry point is
the local `scripts/run_verification_worker.py`; no ReplayForge worker host or
managed identity was found in the Azure subscription inventory. Azure CLI login
is not treated as a production identity. South India lists `vaults` and
`managedHSMs` as provider locations. Public list pricing lookup returned
Key Vault Premium HSM advanced key USD 5 per active key-month at the first tier
and USD 0.15/10,000 advanced key operations; no resource or signing call was
made. See the Azure trust assessment for exact scope, provenance, and the
operator provisioning configuration. The production deployment trust loader
still accepts the existing Ed25519 trust document; a production ES256 v5 trust
document/profile, host identity, vault/key, and least-privilege assignment remain
operational prerequisites. The intended application DB was not migrated
(revision 0031); no Nebius operation or checkout execution occurred. M3 remains
incomplete.

This adapter is not yet supported by the durable producer, v4-only journal,
worker startup, or production trust-document loader, so it is not production
operational. Azure Cloud Intelligence subscription inventory was attempted
twice and both attempts failed before reaching Azure (`MCP SSE probe returned
404 from ngrok-free.dev`). The connector yielded no subscription data; the
separate subsequent browser-Portal observations are recorded below. No Azure
resource or charge, Azure signing request, Nebius operation, or checkout
execution occurred. M3 remains incomplete.

### Azure Portal readiness check — 2026-10-28

The Azure Cloud Intelligence read-only subscription-list call still fails
before contacting Azure with connector SSE HTTP 404. The already-open Portal
was inspected read-only instead. It shows an active Visual Studio Enterprise
subscription, the signed-in principal assigned Owner at subscription scope,
and `Microsoft.KeyVault` registered. The subscription inventory shows 10
resources and no existing Key Vault or Managed HSM; `placement-readiness` is
empty in South India. The portal account's displayed name differs from the
local ReplayForge owner name, so operator identity correspondence is not
confirmed. A subsequent Azure CLI read-only check confirmed the same active
subscription/tenant, Owner assignment and registered provider; a scoped ARM
inventory returned no Key Vault/Managed HSM resources. A saved CLI default
resource group `rg-frontier-embedder-dev` caused a plain `az resource list`
failure; the global CLI setting was left unchanged and explicit-scope `az rest`
worked. No resource, role assignment, signing key, Azure write, or charge was
created. The ES256 adapter now rejects implicit/Azure CLI credential use, but
remains unwired to worker/persistence. Readiness details and required next
steps: `docs/evidence/azure-es256-trust-assessment.md`.
`docs/evidence/azure-es256-trust-assessment.md`.

## October 29 submission and migration readiness update

Read-only backup verification found the protected backup at 127,279 bytes with
SHA256 `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`;
`pg_restore --list` identifies the intended database. Local Alembic head is
`0036`. The intended database was queried read-only and remains revision
`0031`; the non-superuser migration owner `rf_migrate_d448de3d7a19` exists and
owns 48 public tables. The verification worker role does not yet exist.

Exact disposable migration rehearsal: restored the protected `0031` backup to a
uniquely named local disposable PostgreSQL database, restored the public
objects as `rf_migrate_d448de3d7a19`, verified that role as the Alembic effective
user, and ran `uv run --no-env-file alembic upgrade 0036`. It reached `0036`,
retained 1 `image_import_attempts` row and 3 `image_import_events` rows, and
exposed both `verification_results.envelope_version` and
`verification_results.envelope_bytes`. The clone was dropped after verification.
This does not change or prove migration of the intended DB. Exact commands,
approval scope, and safety conditions are in
`docs/evidence/azure-v5-production-operator-configuration.md`.

The first disposable clone was upgraded as PostgreSQL admin but its cleanup
failed because `PGPASSWORD` was cleared before the drop command. That uniquely
named clone was then identified and dropped successfully. A second rehearsal
using the actual migration-owner effective role passed and was cleaned up. No
residual `rf_m3r36_*` database remains.

Fresh static/demo checks on 2026-10-29:

- `uv run python -m scripts.check_checkout` -> `M2_FIXTURE_ACCEPTED`, no failed
  evidence checks; this validates retained fixture records only.
- `uv run python scripts/report_m4_evaluation.py` -> 1 available fixture, 3
  unavailable fixtures, 0 attempts, 0 live attempts, and
  `UNAUTHENTICATED_AGGREGATE`; rates remain null.
- `npm run lint`, `npm run typecheck`, and `npm run build` in `apps/web` all
  exited 0. The build includes `/evaluation`.
- Screenshot headers validate as PNG: desktop workbench 1280x1628, mobile
  workbench 390x1977, desktop evaluation 1280x988, refreshed mobile evaluation
  390x1548 (responsive cards), and mobile review 390x1907. Focused responsive
  Playwright command `npm test -- tests/evaluation.spec.ts` passed **2/2** after
  a fresh build; JUnit `docs/evidence/m4-evaluation-responsive-20261029.xml`.

Azure ARM read-only inventory found no ReplayForge Key Vault, Container Apps
managed environment/job, managed identity, or database endpoint. The present
target DB is Windows loopback; an Azure worker cannot reach it without an
approved private DB-hosting/network design. One Azure PostgreSQL server in the
inventory belongs to another project and is excluded. Proposed operator
configuration, exact worker environment and migration action, HSM key profile,
JWK inspection, custom sign/read role, and remaining approvals are documented
in `docs/evidence/azure-v5-production-operator-configuration.md`. No Azure write,
intended DB migration, Nebius request, checkout execution, or paid inference
occurred. M3 and M4 remain incomplete.
