# M3 final closeout status — 2026-10-27

This closeout records the furthest safe local progress. The M3 repair is **not
complete**. No Nebius operation, fixture execution, paid inference, migration,
database grant, GitHub write, or pull request occurred in this closeout.

## Phase results

| Phase | Status | Evidence / next action |
| --- | --- | --- |
| 1. Journal identity | `BLOCKED_EXTERNAL` | No dedicated writer role or `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`. The collection role cannot perform scoped updates. Read-only database revision is `0031`; local head `0033`. Review [privilege audit](m3-image-journal-access-review.json) and [admin SQL template](m3-image-journal-admin-grants.sql). Operator must provision/configure writer, apply exact grants, and recheck read-only history. |
| 2. Offline preparation | `PASS` locally; live part `BLOCKED_EXTERNAL` | [Offline CLI result](m3-image-preparation-cli-preflight.json) is `NOT_RUN`. The fixed base image, five hashes, installer and request digest were revalidated. [30 focused tests](m3-image-preparation-cli-checkpoint.xml), [13 disposable PostgreSQL tests](m3-image-preparation-upload-journal-final.xml), Ruff and targeted mypy pass. Requires writer health and explicit approval for five uploads plus retained spawn. |
| 3. Runtime qualification | `BLOCKED_EXTERNAL` | No derived pytest image, independently trusted runtime assessor, qualified confinement profile, or actual provider receipts. The separate diagnostic requires its own approval. |
| 4. Checkout repair | Source consent `PASS`; execution `BLOCKED_EXTERNAL` | Current repository connection/consent and GitHub collaborator permission were checked read-only. The retained manifest has the pinned production and test files. No baseline, patch execution, or clean replay exists. |
| 5. Seven gates | Local tests `PASS`; live `NOT_RUN` | [25 verifier unit cases](m3-final-gate-verifier-unit.xml) and [31 disposable PostgreSQL cases](m3-final-verification-journal.xml) pass. No live signed gates exist; a production gate producer and per-phase binding remain missing. |
| 6. Workbench/release | Local checks partial `PASS`; release `BLOCKED_EXTERNAL` | Existing disposable browser acceptance passed 12 tests with desktop/mobile evidence. Loopback GETs returned workbench HTTP 200 and API health `live`; web lint/typecheck passed. Build/Playwright not repeated because a pre-existing Next server owns port 3000 and the test config refuses reuse. Actual database is behind code head. |

Detailed commands and observations: [M3 acceptance report](m3-checkout-end-to-end-acceptance.md).

## Implemented in this closeout

- Added `scripts.prepare_nebius_pytest_image`: local verification is the default;
  `--submit` is project-pinned and checks existing history before starting; the
  separate `--recover` mode requires a journaled known operation and polls by
  GET only. Failure output includes the durable attempt/state/known-operation
  checkpoint needed for recovery and omits raw provider detail and secrets.
- Added migration `0033` and durable per-wheel upload intent/result plus exact
  spawn-intent events. Pending or uncertain uploads cannot be resubmitted.
- Added focused mocked and disposable PostgreSQL coverage, and prepared a
  reviewed least-privilege role/grant template without applying it.
- Added the journal connection name to `.env.example` without adding a
  credential or changing runtime configuration.

## Consolidated next actions

1. An authorized database administrator provisions the dedicated `NOINHERIT`,
   non-privileged journal writer, applies the reviewed CONNECT/schema/table
   grants, and configures
   `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` through the protected secret
   mechanism. Verify effective grants and history read-only. Do not grant the
   collection role broader rights.
2. Decide and authorize application migration from `0031` through `0033` before
   any production use of the new event types. No migration ran against the
   intended database.
3. After journal verification, explicitly approve one preparation attempt (five
   file uploads plus one retained setup spawn). Cost/retention details are not
   available. If uncertain, recover from the journal without retrying POST.
4. Obtain separate approval for a disposable derived-image diagnostic; establish
   independent provenance, confinement, assessor and collector trust.
5. Implement the trusted production seven-gate producer and per-phase config
   binding, then acquire real baseline, candidate and clean replay receipts.
6. Repeat isolated web build/browser acceptance after the existing server is
   safely stopped; choose a clean immutable release revision from the dirty
   working tree.

The checkout commit remains
`0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`. Source acquisition is not a test
execution. No result in this report is represented as trusted live repair
evidence, and neither M3 nor M4 is marked complete.

## Journal writer recheck supersession — 2026-10-28

The dedicated writer was created and its effective least-privilege grants are
now visible in the intended database. The previous Stage 1 line stating that
the role itself was missing is superseded. The writer direct login remains
unverified because `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` is absent and the
password entered during setup was shared in chat; rotate it before protected
configuration. The actual database remains revision `0031`, local head `0033`,
and existing journal history still contains only the old terminal failed import.
No migration, DB mutation, Nebius request, or live execution occurred. See the
2026-10-28 checkpoint in `m3-checkout-end-to-end-acceptance.md` and the updated
`m3-image-journal-access-review.json`.

The existing loopback services were also read-only checked on 2026-10-28:
GET workbench `/` returned HTTP 200 and API `/health/live` returned HTTP 200
with status live in LOCAL_DEVELOPMENT mode. No run was created. Existing browser
evidence remains synthetic/disposable, not production M3 acceptance.

2026-10-28 gate schema checkpoint: schema v2 with explicit per-gate phase,
operation UUID, image/config refs, source/patch/workspace refs and artifact
reference. Focused verifier tests: 36 passed; Ruff, format and targeted mypy
passed. Synthetic-only. Production producer and durable operation/configuration
correlation remain incomplete. Details are in
`docs/evidence/m3-checkout-end-to-end-acceptance.md`.
