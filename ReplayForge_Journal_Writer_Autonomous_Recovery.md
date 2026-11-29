# ReplayForge — Dedicated Journal Writer & Autonomous M3 Recovery

**Codex desktop app:** GPT-6 Luna, Medium reasoning  
**Platform:** Windows / PostgreSQL 18  
**Workspace:** `C:\Users\dhanu\Downloads\ReplayForge`  
**Checkout POC:** `C:\Users\dhanu\Downloads\replayforge_checkout_poc`  
**GitHub fixture:** `https://github.com/Idk507/replayforge_checkout_poc`  
**Known base image UUID:** `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`  
**Existing preparation request digest:** `15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`

## Current confirmed facts

- The offline image-preparation adapter and focused mock tests passed; ten journal PostgreSQL integration tests passed in a disposable database. The latest journal recheck also passed ten of ten.
- The intended database is `rf_auth_local_d448de3d7a19`, schema `public`, with two journal tables: `image_import_attempts` and `image_import_events`.
- The existing `rf_collect_f5138c9bd328` has SELECT and INSERT on both but **must not** gain journal UPDATE permissions. It is not the dedicated preparation writer.
- `ImageImportJournal` needs SELECT and INSERT on both tables and only UPDATE on five attempt columns: `state`, `operation_id`, `result_status`, `result_image_uuid`, and `updated_at`. No DELETE, unrestricted UPDATE, sequence, or custom-function grants are required per repository inspection.
- `scripts/import_runner_image.py` expects `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`, currently missing. The existing history has one terminal OCI import and no intent for this pytest preparation.
- The user reports replacing the Nebius key. Its accepted read-only use supports the new key; independent verification of old-key revocation is a separate operator check. Never log any key or password.
- Migration revisions `0032` and `0033` require review; **do not assume** they have been applied to the intended DB. Live Nebius wheel upload, retained spawn, and derived diagnostic have not run. M3/M4 remain open, and **no GitHub PR** is in scope.

## Administrator-run Windows PostgreSQL setup

The following is an operator procedure, not blanket permission for Codex to execute privileged SQL. Inspect the repository's authoritative role/grant migration first, back up the intended DB, and identify the actual Alembic revision and heads. Run the commands only as an authorized administrator in psql connected to `rf_auth_local_d448de3d7a19`. Replace the proposed role name if the repository has an approved naming convention. Confirm role does not already exist before CREATE.

### A. Inspect, back up, and check migration head

```sql
SELECT current_database(), current_user;
SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole
FROM pg_roles WHERE rolname='rf_image_journal_writer';
SELECT to_regclass('public.image_import_attempts'), to_regclass('public.image_import_events');
SELECT version_num FROM public.alembic_version;
```

If the version table is absent or inaccessible, do not infer migration state; inspect with the migration owner. From the repository's Windows PowerShell terminal, compare `uv run alembic heads` with actual current revision using the intended migration connection. Produce an actual pre-migration backup using `pg_dump` under an authorized administrator identity and verify the backup exists and is readable. Never include passwords in shell arguments, chat, or committed files. Review the code for migrations 0032/0033 (dependencies, lock impact, rollback feasibility and role contract). Apply them **only after** explicit database-admin approval and confirmed backup; do not run `alembic stamp head` as a shortcut.

### B. Provision dedicated writer (after approved role review)

```sql
-- Execute once ONLY if this exact dedicated role does not exist.
CREATE ROLE rf_image_journal_writer
  WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
  NOINHERIT NOREPLICATION;
```

Set the password interactively in psql: `\password rf_image_journal_writer`. Store it only in the approved local secret mechanism.

### C. Apply least-privilege grants (after approved migration review)

```sql
BEGIN;
GRANT CONNECT ON DATABASE rf_auth_local_d448de3d7a19
  TO rf_image_journal_writer;
GRANT USAGE ON SCHEMA public
  TO rf_image_journal_writer;
GRANT SELECT, INSERT ON TABLE
  public.image_import_attempts,
  public.image_import_events
  TO rf_image_journal_writer;
GRANT UPDATE (state, operation_id, result_status, result_image_uuid, updated_at)
  ON TABLE public.image_import_attempts
  TO rf_image_journal_writer;
COMMIT;
```

No `GRANT ALL`, no broad UPDATE, no DELETE, no table ownership change, no `CREATEDB`/`CREATEROLE`, and no grants to `rf_collect`.

### D. Effective privilege verification (read-only)

```sql
SELECT current_database() AS database_name;
SELECT has_database_privilege('rf_image_journal_writer',
       'rf_auth_local_d448de3d7a19','CONNECT') AS db_connect,
       has_schema_privilege('rf_image_journal_writer','public','USAGE') AS schema_usage;
SELECT t.relname,
       has_table_privilege('rf_image_journal_writer',t.oid,'SELECT') AS can_select,
       has_table_privilege('rf_image_journal_writer',t.oid,'INSERT') AS can_insert,
       has_table_privilege('rf_image_journal_writer',t.oid,'DELETE') AS can_delete,
       has_table_privilege('rf_image_journal_writer',t.oid,'TRUNCATE') AS can_truncate,
       has_table_privilege('rf_image_journal_writer',t.oid,'UPDATE') AS has_full_table_update
FROM pg_class t JOIN pg_namespace n ON n.oid=t.relnamespace
WHERE n.nspname='public'
AND t.relname IN ('image_import_attempts','image_import_events');
SELECT a.attname,
       has_column_privilege('rf_image_journal_writer',
          'public.image_import_attempts',a.attname,'UPDATE') AS can_update
FROM pg_attribute a
WHERE a.attrelid='public.image_import_attempts'::regclass
AND a.attnum>0 AND NOT a.attisdropped
ORDER BY a.attnum;
```

Expected: both tables SELECT/INSERT true; DELETE/TRUNCATE false; only the five named columns allow UPDATE; no full-table UPDATE. Note `has_table_privilege(...,'UPDATE')` should not be used as the sole proof of unrestricted update rights; **inspect column-level rights** too. Verify actual login and GET-only journal reconciliation with the writer using protected credentials.

### E. Configure journal connection on Windows

In a protected local configuration that is not committed:

```dotenv
REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL=postgresql://rf_image_journal_writer:<URL_ENCODED_SECRET>@127.0.0.1:5432/rf_auth_local_d448de3d7a19
```

The placeholder is not a password. URL-encode any reserved characters in the actual password using a local secure procedure. Confirm file permissions and `.gitignore`. Check the repository's SQLAlchemy/async driver requirements before choosing `postgresql://` versus the actual expected dialect. Clear stale inherited PowerShell variables that override `.env`; validate connection provenance without revealing the DSN. Restrict the connection to the import controller only, not the API or sandbox guest.

## Copy/paste into Codex — autonomous execution directive

> Continue ReplayForge M3 as implementation owner on the existing Windows workspace. Read this file and the latest acceptance evidence. DO NOT repeat passed tests or recreate existing architecture. The only current hard blocker is dedicated image journal writer configuration and reviewed migrations 0032/0033.
>
> **Phase 1 — database recovery.** Inspect the exact migration heads, current intended DB revision, role/grant contract, journal schema and connection loader. Generate administrator-ready SQL and a backup/migration checklist. Never grant new privileges to `rf_collect`. If the operator has already created `rf_image_journal_writer`, configured `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL`, and approved and applied reviewed migrations, use the actual connection to read the existing journal history and verify effective SELECT/INSERT, five column UPDATE permissions, and negative privileges. Otherwise complete every possible offline implementation/test task, and report the exact remaining administrator action. Do not apply role/DDL/grant/migration changes without explicit authority.
>
> **Phase 2 — reconcile and prepare.** Reconcile project/plan journal entries and Nebius operation history through GET only. Confirm the source image, five wheels, installer hash and preparation request digest still match accepted evidence. Do not pre-claim a journal intent unless doing so is part of a safely authorized execution flow; current `ImagePreparation` may claim and proceed to uploads in the same call. On uncertainty, never repeat any upload/spawn POST. Write the sanitized live request and journal checkpoint.
>
> **Phase 3 — retained Nebius pytest image.** After separate explicit authorization of the exact billable five uploads and one retained spawn, execute once using the dedicated journal writer, no guest network, no inherited environment, no fixture code, and the locked offline wheels. Persist operation ID before GET polling. Accept the derived image only after correlated terminal success and immutable UUID evidence. Without approval, perform all safe local integration and stop this branch; do not imply execution occurred.
>
> **Phase 4 — independent diagnostic.** After separate approval for a potentially billable disposable check, use the derived image to verify Python/pytest 9.0.3 availability under `-I`, uid/gid restrictions, no credentials or Docker socket, network confinement, terminal status, and artifact hashes. Passing pytest establishes dependency readiness only.
>
> **Phase 5 — independently trusted runtime.** Review base/derived image lineage, filesystem provenance, enforced resource/namespace/network controls, independent assessor keys, signed and unexpired capability attestation, collector identity/key custody, trusted execution receipts, and retention/cleanup. Do not self-sign an assessor statement merely to satisfy acceptance. If provider proof is unavailable, mark the precise control `INCONCLUSIVE` and continue all other local work.
>
> **Phase 6 — real fixture replay.** Verify current GitHub installation access and explicit execution consent for pinned commit `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`. After independent runtime qualification and the required live execution authorization, run real baseline failure, Nemotron repair, admitted patch, candidate tests and independent clean replay. Do not execute untrusted checkout code on the Windows host or API process. Never modify regression tests to force a pass. No GitHub PR.
>
> **Phase 7 — seven gates and demo.** Finish any missing deterministic production gate producer with per-phase configuration/source/patch/image/operation/artifact bindings, negative checks for evidence tampering/substitution and receipt trust, and workbench integration. Validate application DB migration state and perform a fresh loopback rehearsal using authorized identities. Do not call a repair `VERIFIED` until all actual mandatory gates pass. Review uncommitted changes without wiping them; prepare a reproducible release revision but do not push remotely without approval.
>
> **Autonomy policy.** Execute all safe local tasks continuously, targeted tests and static analysis included. Never stop just to restate a problem. If a step hits genuine required consent, privilege, cost, external provider, secret or GitHub-write boundary, preserve the checkpoint, continue independent tasks, then present one consolidated authorization packet. Earlier general prompts are not blanket permission. Never invent test results, credentials, signed receipts, or remote execution evidence. Treat a passed mock test as local only.
>
> **Output.** Update `docs/evidence/m3-checkout-end-to-end-acceptance.md` and `todo.md` with actual status, journal identities, grants, migration revision, backup reference (no secret paths or passwords), operation UUIDs, source/patch/configuration/artifact hashes, targeted tests, evidence provenance and precise blockers. Continue until all currently authorized work is complete, then output a compact list of external actions needed to finish live acceptance.

## Completion rubric

- **Journal ready:** dedicated role created under approved administration, correct connection loaded, intended schema reviewed/migrated, exact grants and negative rights verified, history reconciled, no stale or uncertain plan submission.
- **Nebius prepared:** genuinely retained derived UUID exists, same source and wheel digests, fixed installer completed once, journal has operation/result evidence.
- **Dependencies ready:** separate diagnostic establishes pytest import and execution inside the actual derived image.
- **Runtime qualified:** independently assessed isolation/provenance and trustworthy signing/receipt chain, not only unsigned child observations.
- **Repair evidenced:** pinned checkout baseline failure, actual model patch, candidate pass, independent clean replay with signed receipts.
- **M3 accepted:** seven real deterministic gates pass and the workbench shows the same bound records. M4 publication remains outside scope.

## Security notes

The Nebius key previously exposed in a chat must be revoked. The replacement has been reported configured, but key revocation must be confirmed in the provider's management surface. PostgreSQL passwords previously pasted in a chat should be rotated too. Do not store secrets in documentation, terminal history, public logs or commits. Keep `rf_collect` grants unchanged and preserve existing database history. External operations need a specific authorization and a bounded scope; autonomous development is not permission to spend money or bypass privileges.
