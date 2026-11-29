# M3 production trust provisioning and live readiness

Observed 2026-10-28. This document records the deployment trust contract and
the exact remaining operational checkpoints. It does not assert live M3
acceptance. Test identities, disposable databases, mocked transports, and local
preflight output are not production evidence.

## Current state

- `services/orchestrator/deployment_trust.py` composes the existing worker trust
  interfaces from an operator-owned public trust document and an external
  signing adapter. It creates no keys and does not load private signing bytes.
- The trust provider passed focused unit tests and disposable worker-startup
  acceptance. The startup test uses only test-generated identities and a
  disposable PostgreSQL database.
- The deployment does not yet have a real trust document or secret-manager/KMS
  adapter. Consequently, the verification worker is intentionally not ready to
  start in production.
- The intended database `rf_auth_local_d448de3d7a19` reports revision `0031`;
  repository Alembic head is `0035`. No intended-database migration was run.
- The protected PostgreSQL custom-format backup is
  `C:\Users\dhanu\AppData\Local\ReplayForge\backups\replayforge-rf_auth_local_d448de3d7a19-owned-20261028T010717Z.dump`.
  Its recorded size is 127279 bytes and SHA256 is
  `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`.
  Archive inspection and restore to a disposable database passed; see
  `m3-database-backup.json`.
- Migration graph: `0031 -> 0032 -> 0033 -> 0034 -> 0035`. The disposable
  PostgreSQL harness has exercised the local chain through head. The intended
  database is unchanged.
- The image-preparation dry-run is `NOT_RUN` and made no provider requests. It
  validated the five wheelhouse entries against the fixed manifest. Base image
  is `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`; plan digest is
  `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`; source
  digest is `5afa068f938625fde9e38cdb32747b79c105986bf4866e8828886d106adf2126`;
  installer digest is
  `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`.
- Read-only image-journal reconciliation found one historical failed OCI import
  attempt and no attempt for the pytest image-preparation plan. No preparation
  POST or operation ID exists. The earlier failed operation must not be retried.

## Trust provider contract

The worker CLI calls the module named by
`REPLAYFORGE_VERIFICATION_TRUST_PROVIDER`; it must export
`provide_verification_trust()` and return the existing
`VerificationTrust(phase_trust, signer, gate_verifier)` type. The example
deployment module is `services.orchestrator.deployment_trust`. It reads the
absolute path in `REPLAYFORGE_VERIFICATION_TRUST_CONFIG` and loads the signer
adapter named by `REPLAYFORGE_VERIFICATION_SIGNER_PROVIDER`.

The trust JSON schema is `replayforge-verification-trust-v1`. It contains:

- `gate_signer`: key ID, `Ed25519`, PEM public key, `not_before`, and `not_after`.
- `gate_keys`: the accepted gate-envelope verification keys; one entry must
  match the signer ID and public key.
- `phases`: exactly `BASELINE`, `CANDIDATE`, `EXISTING_SUITE`, and
  `CLEAN_REPLAY`. Each entry binds image UUID, image digest, immutable runtime
  configuration reference, runner UUID, backend (`NEBIUS_CONTREE` or
  `REMOTE_LINUX`), and separate receipt-collector and capability-assessor
  verification key lists.

The document rejects unknown fields, duplicate JSON keys, missing phases,
unsupported algorithms, malformed/non-Ed25519 public keys, duplicate or
cross-role key IDs, test/synthetic/fixture/development identity labels, keys
not yet valid, expired keys, lifetimes over 366 days, and keys with less than
seven days remaining. The signer adapter must return `key_id`, an Ed25519
`public_key`, and `sign_bytes(bytes)`. Its public identity is compared against
the configured gate signer before worker services are constructed. Provider
key discovery is not trusted.

Only public anchors belong in the JSON file. The config file and containing
directory must be deployment-owned and integrity-protected by OS ACLs; the
current loader checks absolute path, regular file, no symlink, and a 64 KiB
size limit, but does not itself inspect Windows ACLs. The signing adapter must
fetch signing capability from an approved external KMS/HSM/secret manager using
its host identity and must never return private key bytes to this process.
Provision distinct identities for gate signing, receipt collection, and
capability assessment. For each phase, image/config/runner bindings must match
the qualified runtime; do not copy placeholder values from tests.

The worker process must receive only its least-privilege verification database
connection, worker UUID, trust config path, provider module names, and necessary
KMS workload identity. It must not inherit GitHub, Nebius, Tavily, auth database,
or operator bearer credentials. Example empty settings were added to
`.env.example`; they are not usable credentials or production trust.

### Is a local signer sufficient?

The accepted production signer contract in `services/verifier/signing.py`
specifically expects an operator-provisioned KMS/HSM signer. A local service
could be used as the adapter endpoint only if it is separately administered,
holds no exportable key in the ReplayForge worker, and delegates signing to an
approved KMS/HSM identity. A software key file or a key generated by a local
ReplayForge helper does not satisfy this contract. No KMS/HSM adapter, trust
document, or non-test identity is currently configured in this workspace, so
real production worker startup cannot be validated yet.

## Validation actually performed

Focused trust and worker unit command:

```powershell
uv run pytest -q tests/unit/test_deployment_trust.py tests/unit/test_verification_worker.py
```

Result: **24 passed**, exit 0. Coverage includes valid composition, missing
phase keys, signer ID/public-key mismatch, expiry and lifetime constraints,
unsupported algorithms, test-labeled IDs, cross-role key-ID and public-key
material reuse, invalid PEM,
duplicate JSON members, actual file/provider wiring, absent config, and
symlinked config.

Disposable PostgreSQL 18.6 worker-startup acceptance:

```powershell
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-deployment-trust-worker-startup.xml --timeout-seconds 900
```

Result: **27 passed, 0 failed**, exit 0 in 180.15 seconds on the isolated
harness (20 warnings: existing Starlette/AnyIO deprecation and pytest
`record_property`/xunit2 compatibility warnings). The existing 26-case worker
matrix plus `test_deployment_trust_starts_worker_with_disposable_database` ran
in the isolated harness. It proves test trust can be composed through the
worker's real startup path; it does not prove production keys, KMS access, or
live execution. Final evidence after public-key-material role-separation
hardening: `m3-deployment-trust-worker-startup-key-isolation.xml`; prior runs:
`m3-deployment-trust-worker-startup-final.xml` and
`m3-deployment-trust-worker-startup.xml`.

Other checks:

```powershell
uv run ruff check services/orchestrator/deployment_trust.py tests/unit/test_deployment_trust.py tests/integration/test_production_verification_loader.py
uv run ruff format --check services/orchestrator/deployment_trust.py tests/unit/test_deployment_trust.py tests/integration/test_production_verification_loader.py
uv run mypy services/orchestrator/deployment_trust.py
uv run --no-env-file alembic heads
```

Ruff, formatting, and mypy passed; Alembic reported `0035 (head)`. A direct
read-only database check (transactions explicitly read-only) confirmed image
journal role `rf_image_journal_writer`, intended database, valid historical
event hashes, one old failed OCI import, zero matching pytest preparation
attempts, migration revision `0031`, and no dedicated verification-worker
login role. No intended-database rows or grants were changed. The authenticated
CLI dry-run returned `NOT_RUN` with
`DENY_REMOTE_ACTION_NOT_SELECTED` and performed no POST.

Fresh evidence is in `m3-trust-live-preflight-20261028.json`. The real worker
was invoked with the deployment-trust provider selected but no trust document
or signer provider configured; it exited 2 before database startup, as
required. The intended database was queried in a read-only transaction and
still reports revision `0031`. The backup file's current SHA256 matches the
recorded digest. A separate read-only journal query confirmed exactly one old
terminal failed OCI import, with valid event hashes, and no matching pytest
preparation attempt. Recomputed wheel hashes, fixed request digest, base UUID,
empty guest environment, disabled networking, `preserve_env=false`, and retained
`disposable=false` all match the planned operation. A read-only catalog query
found no ReplayForge verification-worker database login role; only PostgreSQL's
internal `pg_signal_autovacuum_worker` matched the broad role-name filter. No
remote request was sent.

## Separate scoped authorization checkpoints

No approval is granted by this report.

1. **Intended database write:** one migration of
   `rf_auth_local_d448de3d7a19` from revision `0031` to `0035`, using
   `rf_migrate_d448de3d7a19` and the protected local migration connection.
   Recheck backup SHA256
   `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434` just
   before execution. Command: `uv run --no-env-file alembic upgrade 0035`.
   Expected changes: baseline preparation/receipt tables and lifecycle kinds,
   image upload/spawn lifecycle kinds, `EXISTING_SUITE` phase constraints, and
   retained signed capability payload columns. Post-check revision, preserved
   journal hashes, and unchanged collection-role privileges.
2. **Potentially billable Nebius operation:** exactly five wheel uploads and
   one retained setup spawn in the configured project, pinned to base image
   `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, request digest
   `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`, and
   installer digest
   `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`.
   Networking disabled; guest environment empty; inherited environment
   disabled; 300-second timeout; 64 MiB layer cap; retained (`disposable=false`)
   setup image. Cost is not established locally. Intent precedes uploads; an
   uncertain POST is never resubmitted and can only be reconciled by GET.

## Remaining exact checkpoints

### 1. Operator-owned production trust

Provision the real Ed25519 trust anchors, per-phase image/configuration/runner
bindings, and KMS/HSM-backed signer adapter. Protect the public trust document
with operator ACLs. Run worker startup checks in a production-mode environment,
prove missing/wrong trust fails closed, and verify the signer identity through
the configured gate verifier. No key is to be generated by ReplayForge.

### 2. Intended database migration

After the operator authorizes the schema write, use the migration-owner
connection for the reviewed forward command:

Run it with `REPLAYFORGE_MIGRATION_DATABASE_URL` set only in the protected
process environment to the intended database. The local `.env` currently has
the owner-bound value under `REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL`,
while `migrations/env.py` reads `REPLAYFORGE_MIGRATION_DATABASE_URL` and falls
back to `DATABASE_URL`. The approved operator command must explicitly map the
owner DSN to `REPLAYFORGE_MIGRATION_DATABASE_URL` and remove `DATABASE_URL`
from that child process so the application role cannot be selected by fallback.
After authorization, run from the repository root in a fresh PowerShell
process; this reads the protected setting but never echoes it:

```powershell
$line = Get-Content -LiteralPath .env | Where-Object { $_ -match '^REPLAYFORGE_AUTH_SETUP_MIGRATION_DATABASE_URL=' } | Select-Object -First 1
if (-not $line) { throw 'Migration owner DSN is missing' }
$env:REPLAYFORGE_MIGRATION_DATABASE_URL = ($line -split '=', 2)[1].Trim().Trim('"')
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
try {
  uv run --no-env-file alembic upgrade 0035
  if ($LASTEXITCODE -ne 0) { throw "Alembic failed with exit $LASTEXITCODE" }
} finally {
  Remove-Item Env:REPLAYFORGE_MIGRATION_DATABASE_URL -ErrorAction SilentlyContinue
}
```

Then verify the reported
revision is `0035`, existing journal rows and hashes are unchanged, new journal
event types can be appended by their designated writer, the collection role
remains unchanged, and the verification worker's table privileges are least
privilege. Recovery is forward repair from the verified backup; do not stamp,
reset, drop, or recreate the database. The backup hash above must be rechecked
immediately before the operation. The intended database was not migrated here;
the restored backup was rehearsed only in a disposable clone as recorded in
`m3-disposable-0031-to-0035-migration-rehearsal-attempt2.json`.

### 3. One bounded Nebius retained image-preparation operation

After journal readiness and separate explicit approval, execute exactly the
existing adapter plan: upload the five wheel artifacts listed in
`nebius-pytest-wheelhouse.json` and then send one retained setup spawn against
base UUID `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`. Bind plan digest
`15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f` and
installer digest `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`.
The request uses `networking.enabled=false`, an empty guest environment,
`preserve_env=false`, and `disposable=false` only for the retained preparation
spawn. The adapter must write durable intent before uploads, persist the spawn
operation ID before polling, and recover a known or uncertain submission with
GET only. No request acceptance or local dry-run qualifies the derived image.
Validate its terminal result and returned immutable image UUID before any
separately authorized diagnostic. No operation was submitted here.

### 4. Qualification and real checkout execution

Independently qualify confinement, identity, network, filesystem, process and
resource limits, collector and assessor trust, provenance, receipts, and
retention. Only after that acceptance may the pinned fixture be run remotely.
Capture genuine baseline failure, model repair, candidate regression, existing
suite, clean replay, artifact integrity, patch scope, and security evidence.
The local synthetic seven-PASS fixtures are test acceptance only; M3/M4 remain
open and the run must not be called VERIFIED.

### Final critical-path recheck — 2026-10-28

Before preparing the requested M3 checkpoint, the protected backup was rehashed
with `Get-FileHash -LiteralPath <protected-backup> -Algorithm SHA256`; it still
matches `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`.
`uv run --no-env-file alembic heads` reports `0035 (head)`. A fresh PostgreSQL
transaction using `rf_migrate_d448de3d7a19` executed `SET TRANSACTION READ ONLY`
and confirmed database `rf_auth_local_d448de3d7a19` remains at `0031`. No
migration was applied. The exact, separate migration authorization and
KMS/HSM trust provisioning requirements above are unchanged; the production
trust document, signer adapter, and least-privilege verification-worker role
are still absent.

## Operator readiness recheck — 2026-10-28

### KMS compatibility decision

The existing signer contract is pure Ed25519 over the canonical signed v4
envelope. A representative synthetic envelope serialized to 7,648 bytes using
`uv run --no-env-file python -c "from tests.unit.test_authenticated_gates import prepared; from services.runner.receipts import canonical; _, signed, *_ = prepared(); print(len(canonical(signed, unsigned=True)))"`.

The smallest documented managed-KMS fit found is Google Cloud KMS with an
operator-created `ASYMMETRIC_SIGN` key using `EC_SIGN_ED25519` and
`SOFTWARE` protection. The official algorithm table identifies Ed25519 as
PureEdDSA over raw input and lists it under software protection; the Cloud HSM
table does not list Ed25519. Google Cloud documentation describes the software
KMS signing request size as 64 KiB and the Cloud HSM limit as 8 KiB. Therefore
the existing 7,648-byte v4 envelope fits the software-KMS raw-data bound; an
HSM-backed Ed25519 key is not supported by the reviewed Cloud KMS algorithm
matrix. Cloud KMS also documents that raw key material cannot be viewed or
exported by a cloud principal. This is a provider-compatible option, not a
provisioned identity or accepted production deployment. It requires the
operator to choose Google Cloud KMS software protection and approve that
protection level. If hardware protection is mandatory, the current Ed25519-only
trust contract has no demonstrated compatible signer; changing algorithms
would require a separate reviewed change to the signed-envelope contract and
verifiers.

Official references reviewed:

- [Cloud KMS key purposes and algorithms](https://cloud.google.com/kms/docs/algorithms)
- [Cloud KMS signing and validation](https://cloud.google.com/kms/docs/create-validate-signatures)
- [Cloud HSM limits](https://cloud.google.com/kms/docs/hsm)
- [Cloud KMS key hierarchy and key material](https://cloud.google.com/kms/docs/resource-hierarchy)
- [AWS KMS Sign API](https://docs.aws.amazon.com/kms/latest/APIReference/API_Sign.html)

AWS KMS is not the direct fit for the current envelope: its `Sign` API caps
the submitted message at 4,096 bytes, below the observed 7,648-byte envelope.
Its Ed25519 prehash mode is not interchangeable with the current pure-Ed25519
verifier. No AWS or Google cloud identity/key was provisioned or contacted.

The current deployment interface already supports the required signing seam:
`SigningBackend.sign_bytes(bytes)` plus explicit `key_id` and public-key
identity comparison. The separate gate-verifier role is an operator-controlled
public trust anchor in `gate_keys`; the private gate signer remains in KMS.
Collector and assessor public anchors remain separate per phase, with private
signing controlled by their independently administered services. The exact
field-only configuration scaffold is
`docs/evidence/m3-verification-trust.production.template.json`. It contains
deliberately invalid placeholders and MUST NOT be installed as deployment
trust. The actual key IDs/public PEMs, four runtime image/configuration/runner
bindings, and workload identity are still missing. Consequently, production
worker startup has not been tested with real trust.

### Worker database role

Read-only role inspection confirmed `rf_verification_worker_d448de3d7a19`
does not exist. Added the operator-reviewed, non-secret grant script
`docs/evidence/m3-verification-worker-grants.sql`. It requires the exact
database, a nonprivileged noninheriting dedicated login, no memberships, all
tables introduced by revision 0035, and asserts no `auth_credentials` read.
It grants only SELECT on worker evidence tables, INSERT on `verification_results`
and `run_events`, and column-scoped UPDATE for `runs.checkpoint/version` and
the lease fields the existing worker mutates. It does not grant DELETE,
TRUNCATE, sequences, schema CREATE, broad table UPDATE, or collection/auth
table write access. The script is prepared only; no role or grant was applied.

Code inspection found worker startup had required table-wide UPDATE although
the worker updates only the above columns. Changed
`ProductionVerificationWorker._validate_database` to check the precise column
privileges. The existing disposable integration startup test now proves startup
with column-only grants and explicitly restores the harness role's previous
permissions before other cases run. First red acceptance exposed the old
table-wide check (`VERIFICATION_WORKER_DATABASE_ROLE_DENIED`); after the
focused fix, the existing disposable worker/producer matrix passed 27 tests.
The earlier red run also showed the un-restored temporary grants contaminated
the following cases; the test now restores those permissions in `finally`, and
the green full harness confirmed the cleanup. Evidence:
`docs/evidence/m3-worker-column-grants-red.xml` (failed diagnostic, 20 failed
after the startup rejection and leaked temporary grants) and
`docs/evidence/m3-worker-column-grants-green.xml` (accepted rerun).

### Fresh read-only database, backup, wheel and journal checks

- `Get-FileHash -LiteralPath <protected-backup> -Algorithm SHA256` matched
  `d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`.
- Read-only PostgreSQL connection as `rf_migrate_d448de3d7a19` confirmed
  `rf_auth_local_d448de3d7a19`, revision `0031`; `uv run --no-env-file alembic
  heads` reported `0035 (head)`. No migration was applied.
- Read-only connection as `rf_image_journal_writer` reconfirmed only the prior
  terminal failed OCI import (attempt
  `dfef78f7-c4a6-420f-b279-85e7853f4e49`, operation
  `01a17900-0b82-7006-9584-77d718afd5fa`), all three event hashes valid, and
  no pytest image-preparation attempt. The old import remains unretried.
- All five local wheelhouse files matched the fixed manifest size and SHA256.
  This validates local artifacts only; it does not upload them or create an
  image.
- Image preparation still has no durable intent. The exact fixed request remains
  at base image `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, plan digest
  `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`, and
  installer digest
  `f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`.
  No Nebius request was made.

Targeted checks after the least-privilege startup fix:

```powershell
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --evidence-name m3-worker-column-grants-green.xml --timeout-seconds 900
uv run ruff check services/orchestrator/verification_worker.py tests/integration/test_production_verification_loader.py
uv run ruff format --check services/orchestrator/verification_worker.py tests/integration/test_production_verification_loader.py
uv run mypy services/orchestrator/verification_worker.py
```

Results: disposable PostgreSQL 18.6 **27 passed, 0 failed** in 201.58 seconds;
Ruff and format passed; mypy passed. Existing Starlette/AnyIO deprecation and
pytest `record_property`/xunit2 warnings remain. The first harness invocation
was rejected by its CLI because it has no `-k` passthrough; the accepted rerun
used the documented target-only command above. The initial red test run then
failed startup as expected, with temporary test-role privilege leakage fixed
before the accepted rerun. No intended DB writes, cloud requests, paid
inference, or untrusted code execution occurred.

### Exact unresolved operator actions

1. Choose/provision the external signing service and approve software-protected
   Google Cloud KMS Ed25519 (or provide an alternative that supports the
   current pure-Ed25519 payload). Provision separate gate signer, receipt
   collector, and capability assessor trust; retrieve public PEMs; assign the
   trusted gate-verification administration; and provision the worker host
   workload identity. Bind actual runtime values only after image qualification.
2. Explicitly authorize creating the dedicated noninheriting worker login and
   applying `m3-verification-worker-grants.sql`, plus separately authorize the
   reviewed migration from 0031 to 0035. The protected backup and disposable
   restore rehearsal are verified; the intended DB remains untouched.
3. Separately authorize the existing five-wheel upload and one retained setup
   spawn. The old failed OCI operation is not a retry candidate. Runtime
   qualification, baseline execution, paid inference, candidate/suite/clean
   replay, and trusted seven-gate acceptance remain subsequent separate
   operations/acceptance checks.
