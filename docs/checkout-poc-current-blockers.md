# Checkout POC: current blockers and resolution guide

**Status observed:** 27 October 2026  
**Purpose:** explain why the checkout POC has not yet reached a trusted live repair, distinguish facts from likely causes, and identify the next steps.  
**Milestone status:** M3 and M4 remain open. This document is a troubleshooting handoff, not acceptance evidence.

**Configuration correction:** A later read-only diagnosis found the existing
`Idk507` identity and confirmed both GitHub session startup role guards pass.
The PEM parses as an unencrypted RSA key. The duplicate database assignment
was corrected by retaining the API role as the sole active assignment and
commenting the collection-role assignment for worker-only use. `uv --env-file`
had selected the first assignment before this correction; other loaders can
resolve duplicates differently. The checkout connection and consent remain
absent. The historical observations below are superseded where they differ.

## Summary

The local code path and several important components are implemented and have passed focused tests. A loopback workbench/API intake also passed against disposable PostgreSQL using synthetic identities. The remaining gap is connecting that tested local composition to the intended database, an authenticated and consented checkout, a qualified remote runtime, independently trusted execution receipts, and real results for all seven verification gates.

There are three immediate external/configuration blockers:

1. The intended PostgreSQL database cannot be inspected or migrated with the configured runtime credentials. Its actual Alembic revision is unknown.
2. The local bearer API's owner UUID and approved repository list are absent. GitHub session-mode authorization has separate configuration and consent requirements. The GitHub App PEM exists and its path is configured; its successful use has not been verified in this check.
3. Nebius accepted an image-import operation, then reported HTTP 404 while pulling a publicly addressable OCI digest. The precise provider-side cause is unknown.

There is also significant local implementation and evidence work that does not depend on resolving the Nebius import: in particular, a deterministic producer for all seven verification gates and final composition of the durable source, execution, receipt, verdict, and workbench records.

## What works so far

- The opt-in `checkout/` source root is consistently supported through repository admission, authenticated selection, patch generation and admission, candidate materialization, and affected publication checks. Existing explicit consent, pinned commit, test, secret, symlink, and unsafe-path protections remain in force.
- The publication patch applier now accepts a valid Git no-final-newline marker for original/context lines and preserves unchanged unterminated source bytes. Replacements use LF. CRLF and NUL inputs remain rejected.
- Local focused checkout tests passed: **304 passed**. The test report records Ruff and targeted type-checking results.
- Fresh disposable PostgreSQL was migrated to code revision `0032`. A selected session/schema integration group passed **12 tests**.
- A second disposable database ran the loopback API and workbench. Playwright passed **12 tests** covering synthetic intake, persistence, cancellation, and reload. The UI correctly showed the seven gates as missing.
- A third disposable PostgreSQL run covered session access, baseline producer schema/worker, baseline preparation and delivery, patched materialization, verification journal, and evidence store/evaluation: **111 passed**, with one upstream deprecation warning.
- The latest combined patch-gateway, candidate-workspace, and publication-patch run passed **42 tests**. The focused publication module passed **16 tests**.
- The Nebius import attempt is durably recorded. The provider accepted it, the operation reached terminal failure, and the operation was not blindly retried.

These are local implementation checks, synthetic integration checks, or a recorded provider failure. They do **not** prove a live fixture repair, trusted test execution, a verified verdict, or M3/M4 completion.

## Blocker 1: intended PostgreSQL configuration and migration

### Confirmed observations

- PostgreSQL 18 is running locally on loopback port 5432.
- The `.env` file previously contained two active `REPLAYFORGE_DATABASE_URL` assignments with different database roles. The collection-role assignment is now retained as a comment for worker-only configuration, leaving the API role active. There is no `REPLAYFORGE_MIGRATION_DATABASE_URL`.
- The first configured role, `rf_api_d448de3d7a19`, is not a superuser and cannot create databases or roles. It can read repository grants, but cannot insert into them and cannot read `alembic_version`.
- The other role, `rf_collect_f5138c9bd328`, also cannot create databases or roles; it cannot read or insert repository grants and cannot read `alembic_version`.
- The `0032` baseline producer tables were absent when checked through the available runtime role. The actual migration revision of the intended application database is therefore **unknown**; `0032` is the code head and the revision reached on disposable databases, not a confirmed revision in the intended database.
- A no-password attempt to connect as PostgreSQL administrator failed. No schema or role changes were made to the intended database, and the application was not started against it.

### Why this blocks progress

Without a read-capable migration-owner connection, we cannot safely discover the intended database revision, compare it with the checked-out migration graph, or apply the pending migrations and least-privilege grants. Starting with the wrong duplicate URL could also make the API use the collection role.

### Resolution

1. An operator with local PostgreSQL administration access should provide a migration-owner route through a protected local secret/configuration mechanism. Do not paste the password into this document, chat, or shell history.
2. Resolve the duplicate `.env` setting so the API process has exactly one restricted API-role URL. Configure collection/worker database access separately according to its service boundary. Add the migration-owner URL only to the migration process environment.
3. Back up the intended database. First read its `alembic_version` and inspect role/database grants without changing them.
4. Compare the observed revision with the checked-out Alembic heads. Review the migrations and the repository's role-grant contract. Apply migrations using the migration owner, then grant only the required table-level permissions to API and worker roles.
5. Verify the resulting revision and positive/negative privileges. Keep superuser, `CREATEROLE`, and `CREATEDB` off runtime roles. Record sanitized command results and the evidence path in the checkout POC report.

Disposable migration and role testing has already shown that the checked-out migration sequence reaches `0032`; it does not substitute for this intended-database check.

## Blocker 2: authenticated GitHub repository access and explicit consent

### Confirmed observations

- Correction: the prior check used the wrong private-key variable name. `replayforge-ai.2026-10-23.private-key.pem` exists at the workspace root, is Git-ignored, and the nonempty `GITHUB_APP_PRIVATE_KEY_PATH` in `.env` points to that file. The file parses as an unencrypted RSA private key; its association with the GitHub App has not been verified. The local configuration uses that path when GitHub publication is explicitly enabled; it is not required for ordinary session login or source collection.
- `REPLAYFORGE_OWNER_ID` and `REPLAYFORGE_APPROVED_REPOSITORIES` are absent from the inspected `.env` and process environment. They configure the separate local bearer API. The owner ID is ReplayForge's internal UUID identifying the operator record, not a claim about who created the GitHub repository. Session-mode identity and repository authorization follow the authenticated GitHub flow instead.
- The auth database has an existing `Idk507` identity with two active connections to other repositories. The requested checkout repository is not among those connections. The configured GitHub session application factory starts successfully and both restricted role guards pass. A public GitHub commit API request for the requested fixture commit returned HTTP 200; that is not a repository consent record.
- An OAuth client setting or App ID does not provide App signing credentials, a valid installation grant, authenticated repository authorization, or consent to execute code.
- Existing live source evidence concerns a different repository and a single file read that reached `TRIAGING`. It is not evidence for the small checkout fixture or for test execution.
- No authenticated acquisition of the requested checkout at commit `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1` is recorded in the current POC evidence.

### Resolution

1. Retain the existing private key securely; its path is already configured. Validate the applicable authentication or publication configuration only when that mode is needed, without printing the key.
2. If using the local bearer API, determine the existing ReplayForge owner and registered repository UUIDs from the authoritative records before configuring them. For session mode, use the existing authenticated owner/repository flow instead. Confirm the App installation and current user access to the exact repository.
3. In the authenticated workbench, select the intended fixture repository, pin commit `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`, explicitly consent to execution, and separately enable the `checkout/` path option if that is the fixture's required source root.
4. Acquire only the approved bounded files through the auth broker. Retain repository, commit, selection, consent, and manifest identifiers. Check that source bytes and credentials are not copied into public events or logs.

Repository login or visibility alone does not authorize execution. The execution-consent record must bind the repository and pinned commit.

## Blocker 3: Nebius image import returns registry HTTP 404

### Confirmed observations

- A direct image-import request was accepted and assigned operation `01a17900-0b82-7006-9584-77d718afd5fa`.
- The operation ended in `FAILED`; the provider reported HTTP 404 while pulling the platform-specific Python 3.12 slim Bookworm manifest at digest `sha256:57d96f71de145a98e7ceca18ee4ade77bba4103a33a72dfaea026b23625c6bf0`. No result image was produced.
- The source OCI index digest and platform manifest were resolved independently. A direct Docker Hub manifest request returned successfully and its content hash matched the expected digest.
- An earlier platform digest import also ended in a registry HTTP 404. Both operations are retained. Neither is permission to repeat the same request.
- The exact request, operation IDs, timestamps, and retained evidence paths are in [`m3-nebius-import-support.md`](m3-nebius-import-support.md) and `docs/evidence/m3-runtime-import-failure-support.json`.

### Root cause: not yet established

The evidence shows that the provider's import worker could not retrieve the requested object. It does **not** show why. Plausible hypotheses to have the provider test are:

- Its importer or registry proxy does not support digest-addressed references in the submitted URL form, or normalizes the reference differently.
- The importer resolves the multi-platform index or platform manifest differently from the direct client request.
- Provider-side registry egress, proxy/cache behavior, or a transient registry response caused the failed pull.
- The provider has a defect in the import path for this valid reference.

These are hypotheses only. The available evidence does not identify Docker Desktop or local Docker availability as the cause: the import pull is performed by the remote provider service. Installing Docker locally would not, by itself, explain or repair the remote 404.

### Resolution path

1. Use the retained support packet to ask Nebius for the exact normalized URL/reference and provider-side pull response for the failed operation; ask whether digest imports and explicit platform selection are supported and what request form is required.
2. Ask how the imported snapshot can be bound to the exact source manifest and platform, how rootfs flattening affects comparison, and what retention/deletion, networking, resource limit, and operation-history guarantees apply.
3. If the provider documents a different import method, create a **new** durable attempt with a materially changed, supported request and preserve its operation ID and terminal result. Never repeat an uncertain POST or infer success from request acceptance.
4. A registry mirror is a possible alternative only if the provider confirms it can pull from that registry. Verify the mirrored manifest digest and platform; do not treat a mutable tag as image identity. A provider-supplied image or another runtime is also only an option after its source provenance and confinement controls are qualified.

No support message has been sent as of this document. No local Docker installation or registry mirror is assumed to exist.

## Blocker 4: runtime trust and actual execution evidence

### Missing evidence

The repository contains source acquisition, baseline dispatch, materialization, confined-runner, patch, candidate/clean replay, durable receipt, and evidence-consumption components. Disposable tests exercise many of their contracts. However, the current POC has no qualified runtime image and no actual fixture baseline/candidate/clean execution with independently trusted receipts.

In particular, synthetic profiles, mocked provider responses, unsigned materialization measurements, a successful process launch, or a model's claim cannot establish:

- That a baseline reproduces the captured failure on the pinned source.
- That the patched candidate passes the intended test and regression suite.
- That a clean replay repeats the candidate result from a clean materialization.
- That execution happened in the qualified, network-restricted, resource-bounded environment.
- That collector identity, signing key custody, configuration, artifacts, and operation IDs are independently bound to the receipts.

### Resolution

After the runtime import problem is resolved, qualify the exact runtime and collector configuration against the controls in `docs/confined-runner.md` and the runtime completion plan. Then drive the existing journaled workflow in order: consented source acquisition, retained reproduction, baseline preparation and execution, patch generation/admission, candidate execution, clean replay, trusted receipt persistence, deterministic verification, and workbench evidence display. Preserve operation IDs, source and final hashes, configurations, and artifact checksums. Do not convert saved local files or synthetic receipts into trusted evidence.

## Blocker 5: deterministic derivation of the seven verification gates

### Current state

Verification gate schemas, signed-evidence consumption, journal persistence, and evidence display paths exist, and are covered by local and disposable-database tests. The workbench correctly displayed all seven gates as missing for the synthetic intake. The outstanding implementation gap is a production deterministic producer that derives every gate from the relevant durable journals and immutable artifact bytes for the same baseline/candidate/clean execution set.

The gate producer must bind exact source commit, patch digest, reproduction, runtime/image identity, configuration, operation and execution IDs, measured inputs/results, and stored artifacts. It must reject phase substitution, stale or expired evidence, mismatched hashes, and synthetic/test-origin evidence. A gate must not be set from a model response or a serialized claim alone.

One design issue to resolve while implementing it: the current gate context has a single `configuration_ref`, while baseline, candidate, and clean phases can have distinct configurations. A versioned configuration-set reference with explicit phase-to-configuration bindings (or a versioned schema with equivalent exact bindings) is a likely solution. It needs migration/compatibility review and negative tests proving that swapping phase configurations is rejected.

### Work that can proceed without Nebius

- Implement the deterministic seven-gate producer against existing journals and immutable evidence storage.
- Define and validate exact phase configuration bindings.
- Add positive tests for a fully matched synthetic evidence set and negative tests for swapped phase IDs/configurations, altered artifact bytes, mismatched hashes, expired evidence, missing receipts, and test-origin receipts.
- Exercise recovery, cancellation, lease/consent revocation, sticky uncertain operations, and reducer idempotence with disposable PostgreSQL.
- Complete local source/launcher/orchestrator composition and ensure the resulting persisted evidence is rendered correctly in the workbench.

Synthetic tests can demonstrate producer logic and rejection behavior. They cannot close the runtime-trust gap or count as real gate acceptance.

## M4 publication is not the next unblock

No real verified repair exists yet, so there is no eligible patch for an exact-hash human approval or publication. This POC was explicitly scoped not to create a PR. M4 must remain open. Even later, publication requires an independently authenticated human approval bound to the exact patch SHA, source commit, target, and one-use intent; broad project authorization does not manufacture that evidence.

## Evidence and commands already retained

See [`checkout-poc-test-report.md`](evidence/checkout-poc-test-report.md) for the chronological commands and results. Key artifacts include:

- `docs/evidence/checkout-poc-final-tests.xml` — focused local checkout suite, 304 passed.
- `docs/evidence/checkout-poc-postgres-rerun.xml` — disposable PostgreSQL migration/role integration, 12 passed.
- `docs/evidence/checkout-poc-workbench-disposable.xml` — loopback API/workbench Playwright run, 12 passed.
- `docs/evidence/checkout-poc-disposable-acceptance.json` — structured disposable DB/workbench result and screenshots.
- `docs/evidence/checkout-poc-independent-integration.xml` — selected disposable PostgreSQL integration, 111 passed.
- `docs/evidence/checkout-poc-publication-compat.xml` — patch gateway/candidate/publication compatibility run, 42 passed.
- `docs/evidence/m3-runtime-import-failure-support.json` — retained provider import failure.
- `docs/m3-nebius-import-support.md` — prepared provider support request; not sent.

The test report and artifacts contain the exact test commands, observed exit results, and details of the disposable database setup. Do not interpret an XML test report as live provider or user authorization evidence.

## Suggested order of work

### Operator actions

1. Securely provide/configure the migration-owner connection and resolve the duplicate database URL assignments. Then inspect and migrate the intended DB only after backup and revision review.
2. Use the existing GitHub App key where the selected mode requires it, and configure the actual owner/repository IDs where the local bearer mode requires them. Authenticate, select the exact fixture and commit, and record explicit execution consent.
3. Ask Nebius to diagnose the retained failed import and confirm a supported, provenance-preserving import route. Keep the operation journal; do not resubmit the same request.

### Local implementation actions

1. Proceed with deterministic seven-gate production and exact per-phase configuration binding using synthetic positive/negative evidence.
2. Finish and exercise the persisted source-to-workbench composition and its journal/lease/consent recovery cases using disposable PostgreSQL.
3. Once operator and provider blockers are resolved, run the fixture at the pinned commit through the actual qualified remote runtime. Capture baseline failure, patch, candidate success, clean replay, trusted receipts, and seven real gates before making any VERIFIED claim.

## Ready-to-unblock checklist

- [ ] Intended database revision inspected read-only by a migration owner; backup exists; duplicate runtime URL is resolved.
- [ ] Intended schema migrated to reviewed code head; restricted API/worker grants verified; runtime roles remain unprivileged.
- [ ] Applicable GitHub authentication configuration is validated; owner and repository are selected; current access is verified.
- [ ] Fixture repository and exact commit are pinned; execution and `checkout/` path consent are recorded.
- [ ] Provider has explained the 404 or documented a supported alternative; exact OCI/platform-to-snapshot identity is verifiable.
- [ ] Runtime controls and collector trust are independently qualified for the exact image/configuration.
- [ ] Actual baseline, candidate, and clean replay executions have durable trusted receipts.
- [ ] Deterministic producer emits all seven gates from those receipts and immutable artifacts; workbench displays them.
- [ ] M3 acceptance evidence is independently reviewed. M4 remains separate and requires exact human approval and its own acceptance evidence.

Until the relevant evidence exists, mark each item blocked or incomplete rather than inferred complete.
