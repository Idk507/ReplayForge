# ReplayForge ship status — 29 October 2026

## Current submission and M3/M4 status — 29 October 2026

The durable Azure ES256 v5 verification pipeline passed synthetic acceptance:
64 disposable PostgreSQL integration tests plus 49 focused unit tests; exact
canonical envelope bytes persisted and independently verified, with a synthetic
four-phase VERIFIED transition. It is not live Azure trust or checkout evidence.
The local migration head is `0036`; a protected backup restored from `0031` and
the full chain was rehearsed to `0036` as the actual migration-owner effective
role on a disposable DB. The intended DB remains `0031`.

No ReplayForge Azure Key Vault, worker host/identity, or worker DB role exists.
The current DB is Windows loopback and cannot serve an Azure-hosted job without
an approved private hosting/network design. Azure ES256 v5 is not yet accepted
by the production trust-document loader. No Azure write/signing request,
intended DB migration, Nebius preparation, checkout execution, new paid
inference during this preflight, or PR occurred. Historical Token Factory and
fixed-fixture calls from 2026-10-15/19 are documented separately. M3 remains
incomplete.

Fresh web lint, typecheck, production build, evaluation browser checks (2/2),
and disposable PostgreSQL API/workbench acceptance (15/15) passed on 2026-10-29.
The evaluation inventory is still 1 available, 3 unavailable, 0 attempted,
0 live; rates are null. Local screenshots and synthetic tests are not a live
repair. GitHub confirms the public `main` branch and README, but no `LICENSE`
exists; this dirty local tree has not been published. No public demo URL or
video exists. M4 and submission publication conditions remain incomplete. See
`docs/evidence/m3-checkout-end-to-end-acceptance.md`,
`docs/evidence/azure-v5-production-operator-configuration.md`, and
`docs/submission/known-limitations.md`, plus the final preflight at
`docs/submission/final-demo-evidence.md`.

## M3 closeout recheck — 27 October 2026

The exact intended application database was read-only queried through
`rf_migrate_d448de3d7a19`; Alembic revision is `0031`, while the current local
head is `0033`. No migration or grant was applied. The image journal writer URL
and a dedicated writer role remain absent. The checkout consent is active at
the pinned commit; the latest GitHub connector read-only permission check for
`Idk507` returned admin. Local image preparation/journal and gate tests pass,
but no live provider operation, checkout execution, trusted receipts or seven
live gates exist. See `docs/evidence/m3-final-closeout.md`.

Follow-up on 27 October: PostgreSQL 18 is running on loopback. A temporary API
using the first of two differently scoped `REPLAYFORGE_DATABASE_URL` entries
returned HTTP 200 and was stopped. The second role lacks repository-grant read
permission. The 0032 baseline tables were absent and the runtime role could not
read the actual migration revision. The checkout POC also needs an explicit
`checkout/` path-policy extension across admission and patching. See
`docs/checkout-poc-luna-unblock-plan.md` for current observations and steps;
the historical startup observations below remain time-specific.

## Follow-up — 27 October 2026

Fresh role check: the API role is `NOSUPERUSER/NOCREATEDB/NOCREATEROLE`, has
repository-grant SELECT, and lacks repository-grant INSERT and alembic-version
SELECT. The collection role has none of those SELECT privileges. No
`REPLAYFORGE_MIGRATION_DATABASE_URL` exists in `.env` or the process. Both
`baseline_preparations` and `baseline_produced_receipts` are absent; the actual
revision remains unknown (code head `0032`). No database was changed. API and
workbench ports were not listening at the end of this turn.

The POC `checkout/` root is now explicitly selected per authenticated repository
connection and consistently constrained through patch and publication policy.
See `docs/repository-admission.md` and `docs/checkout-poc-test-report.md` for
local checks. The workbench build and four synthetic session browser tests pass;
this is not live API, database intake, or authorized repository-access proof.

## Release baseline

The local `main` and `origin/main` refs both point to `9696f99`. They have not
been refreshed from the remote during this assessment. This main snapshot has
no `apps/` workbench directory and is not a viable baseline for the requested
demo. The current branch `codex/m2-checkout-closure` is at `977197b`, 82 commits
ahead of local main; it also has substantial modified and untracked work. Its
HEAD is the candidate starting point, **not an accepted release**: preserve and
review the working-tree changes and select an immutable revision before shipping.
Do not deploy by copying the dirty tree without identifying its contents.

## What can be shown

- Local workbench and API provide incident intake, owner-scoped runs, event
  history and evidence views when PostgreSQL and repository grants are set up.
- Historical checkout fixture evidence is available for a recorded demo; it is
  not a verified live general-repository repair.
- One authorized GitHub source read reached TRIAGING on 26 October; see
  `docs/evidence/m3-live-source-acquisition.json`. This did not execute tests.
- The qualified runner, complete repair journey, seven real gates, real approved
  PR, hidden evaluation and public deployment remain unverified. The latest
  pinned image import ended in a provider registry 404; see
  `docs/evidence/m3-runtime-import-failure-support.json`.

## Shortest deployment approach and blockers

Use one private host with local PostgreSQL, API and Next.js. Bind both web and
API to loopback and access the web through the host's local browser or an
authenticated SSH tunnel. The current local bearer bridge is **not public user
authentication**: it rejects non-loopback Host/Origin values and uses one
server-side operator identity. Do not place it on the public internet. A public
URL requires separately tested public authentication, origin/session security,
TLS, and operational review; changing the host binding alone is insufficient.

Before startup, provision a persistent PostgreSQL database, a separate migration
owner and restricted runtime role. Provision the runtime grants and the
operator-owned repository/commit consent required by `docs/postgres-local.md`
and `apps/web/README.md`. The repository does not yet provide a verified
production role-grant installer; do not grant superuser or repository-grant
write permission to the API. Confirm role grants and migrations on a disposable
database first. Back up the persistent DB; artifact retention and deletion are
not established by migrations alone. Keep API and web processes supervised and
restartable by the host's process manager; no supervisor configuration has been
validated in this worktree.

Leave collection, inference, sandbox and publication workers stopped. Do not
configure the optional broker/publication flags. A queued run alone will not
perform a repair. `GET /health/live` proves the process responds, not database
readiness; there is currently no separate database readiness endpoint.

## Commands for a private-host rehearsal

Prerequisites: Python 3.11/3.12, `uv`, Node.js 22, npm, local PostgreSQL, a
reviewed checkout and the provisioned database/roles described above. These
PowerShell commands assume the required variables have been set securely in the
current process; do not put credentials in command history or committed files.
Use `REPLAYFORGE_MIGRATION_DATABASE_URL` only for the migration process.

```powershell
uv sync --locked
uv run --no-env-file alembic upgrade head
uv run --no-env-file alembic current
uv run --no-env-file uvicorn services.api.local:create_from_env --factory --host 127.0.0.1 --port 8000 --no-access-log
```

In a second terminal, set the same API token and web environment, then:

```powershell
Set-Location apps/web
npm ci
npm run build
npm run start
```

Open `http://127.0.0.1:3000`. For a remote private host, an operator may open
an authenticated tunnel from their own machine with
`ssh -L 3000:127.0.0.1:3000 <host>` and use the same loopback URL. Access to
that tunnel grants access to the shared local operator session; restrict it to
the authorized demo operator. The commands above have not been validated as a
fresh deployment in this turn.

## Minimal environment

| Process | Required variables |
| --- | --- |
| Migration | `REPLAYFORGE_MIGRATION_DATABASE_URL` for the migration role. |
| API | `REPLAYFORGE_DATABASE_URL` for the restricted loopback runtime role; `REPLAYFORGE_API_TOKEN` (32–256 printable non-space ASCII characters); `REPLAYFORGE_OWNER_ID` (UUID); `REPLAYFORGE_APPROVED_REPOSITORIES` (JSON array of repository UUIDs). |
| Web | The same `REPLAYFORGE_API_TOKEN`; optionally `REPLAYFORGE_API_URL=http://127.0.0.1:8000` and `REPLAYFORGE_WEB_AUTH_MODE=local`. |

`NEBIUS_API_KEY`, Tavily, GitHub App keys, sandbox image settings and worker
credentials are unnecessary for this local view-only rehearsal. The checked-in
`.env.example` is a name template and is not automatically loaded.

## Targeted verification

```powershell
uv run --no-env-file alembic current
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-WebRequest http://127.0.0.1:3000/ -UseBasicParsing
```

Confirm the current Alembic revision equals the checkout's single head, the
health response reports `LOCAL_DEVELOPMENT`, and the browser shows the intended
data for the authorized operator. Exercise one consented run read or intake
against the provisioned database without sending credentials to logs. These
checks are not a live repair, readiness probe, external accessibility test or
production security review.

Observed in this assessment: both `127.0.0.1:8000/health/live` and
`127.0.0.1:3000/` were unavailable. The environment template contains all four
local API names and synthetic `LocalServerConfig` validation passed without a
database connection. No actual startup, migration or deployment was performed.

## Submission still needed

Choose and test the actual release revision, complete the private-host rehearsal
or build and test a secure public deployment, record an honest short demo and
limitations, prepare the project write-up and links, and verify the final
submission requirements. No deployment URL exists or has been verified here.

Checkout POC update (2026-10-27): a disposable PostgreSQL 18 cluster was
initialized on loopback and migrated to code head 0032, then stopped and
removed. Its first integration test run exited 1 (11 passed, 1 failed) because
the synthetic checkout-selection test collided with another immutable consent
record using the same fixed repository/commit. The test now uses a distinct
synthetic commit; PostgreSQL integration rerun remains pending. The refreshed
local focused suite passed 304 tests in 2.43s. No intended DB change, fresh API
startup, live repository authorization, or workbench intake is claimed. M3/M4
remain open. Full record: `docs/evidence/checkout-poc-test-report.md`.

Checkout POC follow-up (2026-10-27; supersedes the pending statement above):
the corrected test uses a unique synthetic owner, not a changed source commit.
Fresh disposable PostgreSQL migration `0032` and selected integration tests
passed (12 passed, one upstream warning). A second disposable DB ran the real
loopback API and workbench browser suite (12 passed); synthetic incident intake,
persistence, cancellation and reload worked, while all seven gates remained
missing. Results and screenshots are retained in
`docs/evidence/checkout-poc-disposable-acceptance.json` and linked XML/PNG files.
The intended database remains unchanged: its actual revision is unreadable,
the migration URL is absent, and `.env`'s effective duplicate API URL is the
collector role, which cannot read repository grants. No authenticated fixture
source or trusted execution evidence exists. M3/M4 remain open.

Read-only configuration follow-up: GitHub App ID and OAuth client settings are
present, but the App private key, local owner UUID, and approved repository
list are absent. A no-password PostgreSQL admin login failed. These results
explain why this run could use temporary synthetic consent for loopback
acceptance but could not inspect or migrate the intended application DB or
acquire the real fixture through GitHub. No credentials were printed.

Additional independent PostgreSQL-backed local coverage ran on a third fresh
temporary cluster: session access, baseline producer schema, confined baseline
worker, baseline preparation/delivery, patched materialization, verification
journal, evidence store and evidence evaluation. Migration `0032` passed; the
suite exited 0 with 111 passed in 104.96s and one upstream deprecation warning.
Cluster and roles were removed. See
`docs/evidence/checkout-poc-independent-integration.xml`. These are local
synthetic-provider checks and do not establish live M3 evidence.

Patch/publication format follow-up (2026-10-27): the pure publication patch
applier now accepts the valid original/context no-final-newline marker already
handled by patch admission and candidate replay. It retains unchanged
unterminated source bytes and LF-normalizes replacements. RED was 2 failed;
GREEN was 16 passed in `tests/unit/test_publication_patch.py`; Ruff, formatting
and targeted mypy passed. The combined patch gateway/candidate/publication run
passed 42, retained at
`docs/evidence/checkout-poc-publication-compat.xml`. CRLF stays unsupported.
This does not change M3/M4 status.

### M3 safe execution update — 2026-10-28

Read-only connection checks confirm the intended database is still at revision
0031, and the dedicated journal writer is healthy with its scoped privileges and
original failed-import history intact. A protected ownership-preserving backup
now passes archive inspection and disposable restore/hash/count checks. Forward
migrations 0032 and 0033 pass when rehearsed on that disposable restore. The
intended DB was not migrated; the reviewed one-time migration still awaits
scoped authorization.

Fresh web build, lint, typecheck and session-mode Playwright checks pass; six
browser tests use synthetic provider interception. The API health endpoint and
workbench loopback root return HTTP 200. They do not prove real OAuth or a live
incident-to-repair journey. Schema-v3 per-phase verification binding is now
implemented and targeted tests pass; durable phase-journal sourcing, production
signer custody, an independent existing-suite dispatch, runtime qualification,
real repair receipts and seven live gates remain unimplemented/unverified.
No Nebius POST or external write was made. M3/M4 and release readiness remain
open.

2026-10-28 workbench evidence display update: per-gate runtime binding details and missing/failed gate lists now render in the evidence tab. Focused synthetic Playwright 1/1, production build, lint and typecheck passed; see `docs/evidence/m3-workbench-gate-details.json`. This does not establish live evidence. Existing suite dispatch, phase journal correlation, production gate signer, trusted runtime and real seven-gate run remain open; no live provider operation occurred.

2026-10-28 existing-suite verifier update: an authenticated report-inspection method now checks exact suite plan/path bindings, report hash, test-file coverage and passing outcomes. Focused suite: 31 unit tests passed; Ruff and mypy passed. Test key and bytes are synthetic. Durable existing-suite dispatch, production producer/key custody and all live M3 acceptance remain open.
