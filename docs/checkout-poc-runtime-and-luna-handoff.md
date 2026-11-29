# Checkout POC: runtime recovery and independent Luna work

Prepared 2026-10-27. This is a working handoff, not evidence of a verified
repair. Work in `C:\Users\dhanu\Downloads\ReplayForge`; preserve the dirty
worktree, untracked implementation, retained journals and historical evidence.
The fixture is `Idk507/replayforge_checkout_poc` at commit
`0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`. Do not create a PR for this POC.

Read `AGENTS.md`, the current-focus section of `todo.md`, `SHIP_STATUS.md`,
`docs/checkout-poc-luna-unblock-plan.md`, and
`docs/evidence/checkout-poc-test-report.md` before continuing. Where older
plan statements disagree with a later dated result, retain both and use the
latest observed result; verify current state instead of assuming it is unchanged.

## Current state

- Explicit `checkout/` selection is implemented across admission, patch and
  publication boundaries. A focused local suite passed 304 tests; the browser
  checks used synthetic responses. The PostgreSQL integration test for the
  checkout selection was changed after a collision on a shared synthetic
  repository/commit, but that integration suite has not been rerun.
- A temporary PostgreSQL 18 cluster reached migration head `0032`. Its focused
  integration run exited 1: 11 passed and 1 failed. The disposable cluster was
  removed. The configured application database was not migrated; its actual
  revision is unknown because the available roles cannot read the migration
  ledger. There is no configured migration-owner URL.
- The actual fixture has not been acquired through a current owner-scoped grant
  in this POC. Loopback intake and workbench acceptance remain unverified.
- Nebius import operation `01a17900-0b82-7006-9584-77d718afd5fa` was accepted
  and then failed during registry pull with HTTP 404. A direct Docker Hub
  manifest retrieval succeeded and its digest was verified. The cause of the
  provider's failure is unknown; neither a missing local Docker installation
  nor an invalid manifest has been established as the cause. See
  `docs/m3-nebius-import-support.md` and its linked evidence. Do not reset or
  delete any operation journal.
- No qualified runtime, trusted baseline/candidate/clean receipts, seven real
  gate results, or live repair has been established. M3 and M4 remain open.

## Runtime recovery: what to do later

### 1. Ask the provider to diagnose the recorded operation

Review the redacted support packet at `docs/m3-nebius-import-support.md` and
send it to the provider through an appropriate support channel. Ask for the
exact failing registry request, whether the submitted digest URL is supported,
and a documented way to bind the imported root filesystem to the exact OCI
manifest and platform. Ask about network isolation, resource controls,
collector trust, and retention/deletion as listed in the packet. Record the
support response and date without credentials or private source.

The original request used `docker://docker.io/library/python@sha256:...`, and
two distinct platform digests returned 404 inside provider imports. Removing
the destination tag did not resolve it. An accepted API operation and a direct
manifest HTTP 200 are distinct observations; neither reveals the internal
failing URL. Do not retry the same or an uncertain POST to collect more logs.

### 2. Evaluate a registry mirror if the provider supports it

1. Choose a registry that the provider can reach, with an account and repository
   the operator is allowed to write. Establish whether the provider supports
   digest-addressed imports from it and what credentials, if any, it needs.
2. Copy the intended public image to that registry using an appropriate OCI
   image-copy tool. Local Docker Desktop is optional; select a tool supported by
   the operator's system. Record the source repository, index digest, selected
   `linux/amd64` manifest digest, destination repository and resulting manifest
   digest. Verify the actual destination manifest and platform after copying;
   do not assume a copy preserves the digest if a registry or tool rewrites it.
3. Check the mapping between the original and mirrored content. A changed
   digest needs an explicit, independently verified provenance explanation; a
   mutable tag or image name alone is insufficient. Do not put credentials in
   commands captured in logs, documents, or evidence.
4. Before a new provider POST, inspect the retained claim and operation history
   with the existing import controller. The new request must be materially
   different and supported, have a durable intent and bounded cost, and retain
   the provider operation ID before polling. A lost or uncertain response is
   reconciled by admitted discovery, never a blind retry. Use
   `services/runner/image_import_controller.py`,
   `services/runner/one_shot_image_import.py`,
   `services/persistence/image_imports.py`, and `scripts/import_runner_image.py`.
5. Record actual status, redacted request identity, operation ID, result image
   UUID, source and destination digests, timestamps, and any known cost. Stop if
   the outcome is uncertain or the source identity cannot be established.

This is a candidate approach, not a demonstrated fix. Another option is a
provider-supplied image or a different remote sandbox, subject to the same
identity, isolation and trusted collector requirements. A catalog UUID by
itself is not evidence of an OCI digest or runtime capabilities.

### 3. Qualify a successful runtime before executing fixture code

Nebius imports can flatten an OCI image into a root filesystem; the OCI digest,
result image UUID, resulting filesystem measurement and execution settings are
different facts. Establish their binding and conversion details using provider
documentation and retained measurements. Review the provider's
[image import reference](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/images/import-a-container-image-from-a-registry),
[execution lifecycle](https://docs.tokenfactory.nebius.com/sandboxes/concepts/execution-lifecycle),
[security and data handling](https://docs.tokenfactory.nebius.com/sandboxes/operate/security-and-data-handling),
and [retention and usage](https://docs.tokenfactory.nebius.com/sandboxes/operate/limits-retention-and-usage).

Record evidence for the exact image, platform and execution configuration:
network isolation, filesystem boundaries, CPU/memory/PID and time limits,
output limits, retention, and a collector/signing key outside guest control.
Keep unsupported or unverified properties unknown. Keys generated inside the
guest and unsigned provider output cannot establish trusted receipts. Do not
run repository code on the API host or turn a catalog selection or synthetic
profile into a live trust claim. If the provider cannot establish a mandatory
property, document that gap and evaluate a different remote executor.

### 4. Finish the real POC after qualification

Use the existing authorized source and stage controllers. Retain an original
baseline failure for the intended assertion, then run the exact patch against
independent candidate and clean workspaces. Bind trusted receipts to the run,
owner, repository, source commit, input/workspace measurement, unchanged test,
patch, image, configuration and collector. Persist and inspect all seven gates:
`BASELINE_REPRODUCED`, `PATCHED_REGRESSION_PASS`, `EXISTING_SUITE_PASS`,
`CLEAN_REPLAY_PASS`, `PATCH_SCOPE_PASS`, `ARTIFACT_INTEGRITY_PASS`, and
`SECURITY_GATE_PASS`. Show the actual results and missing evidence in the
workbench. The ordinary consistency preview cannot authorize VERIFIED. Keep
lease, consent, budget, expiry and uncertain-operation fences throughout.

## Work independent of the provider 404

Do these in order where dependencies require it; continue with other local
items when one is blocked. Reuse existing implementation and inspect relevant
tests and contracts before editing. Commands below are examples to run from the
repository root; capture actual exit codes and evidence, not expected results.

1. **Recheck and test PostgreSQL safely.** Inspect service, role capabilities,
   migration head and actual configuration without displaying secrets. Repeat
   the corrected `tests/integration/test_session_access.py` and
   `tests/integration/test_baseline_producer_schema.py` against a freshly
   created disposable database/cluster and retain JUnit output. Confirm the
   synthetic provider accepts the changed commit; if it does not, fix the test
   fixture so it proves the intended consent behavior. Exercise migration
   `0032`, minimal table-specific role grants and denied privileges there. Do
   not point the disposable fixture at the application DB. Use
   `tests/integration/test_postgres.py` and `scripts/test_postgres.py` as
   references; the latter runs a full suite by default and prompts securely.
2. **Prepare the intended DB and loopback application once the disposable
   checks pass.** Obtain a migration-owner connection using available local
   administration, verify the intended host/database and current revision,
   back up the persistent DB, then migrate and apply narrowly scoped grants.
   Confirm restricted API and worker role behavior, including no grant writes
   or DDL by runtime roles. Start the API and workbench on loopback using the
   instructions in `SHIP_STATUS.md`; never print tokens or URLs containing
   credentials. Check health, authorized and unauthorized reads and intake,
   and show a queued run accurately. Separate temporary synthetic grants and
   identities from real authenticated acceptance in all reporting.
3. **Obtain the actual authorized source.** Through the existing session and
   authenticated broker, establish current owner access, explicit execution
   consent and `checkout/` selection for the pinned fixture commit. Validate
   bounded manifest and file identities for the application file, regression
   test and necessary manifest. Record run/grant and artifact references.
   Do not infer consent from login or put GitHub credentials in guest code.
   This may depend on GitHub App configuration/access, but not image import.
4. **Complete local orchestration and recovery wiring.** Inspect the T2
   source/launcher handoff, baseline driver, journals, reproduction retention,
   candidate/clean materialization, verifier and workbench. Implement missing
   composition in small slices using existing typed controllers. Cover current
   lease/version and consent, budget exhaustion, immutable test and patch,
   restarts, uncertain submissions, stale/expired/tampered receipts and
   independent clean workspace. Use clearly labeled fake providers and a
   disposable DB for local tests; never use their output as live receipts.
   Escalate a trust-boundary design decision rather than relaxing it.
5. **Make evidence gaps visible.** Connect persisted gate/evidence records to
   the workbench, with missing, failed and untrusted states shown accurately.
   Test owner isolation and missing/expired/mismatched artifact behavior.
   Do not mark a preview or fake result VERIFIED. Continue local browser/API
   checks without requiring the remote image.
6. **Update the handoff.** Record exact commands, exit status, test counts,
   implementation revision/worktree status, artifact paths, remaining gaps
   and next task in `todo.md`, `docs/evidence/checkout-poc-test-report.md` and
   the chronological `docs/implementation-log.md`. Preserve its existing
   encoding and history. M3/M4 acceptance follows `milestones.md`; do not
   weaken it or create a PR for this POC.

## Copyable prompt for Luna

```text
Work autonomously in C:\Users\dhanu\Downloads\ReplayForge. Read AGENTS.md,
the current-focus section of todo.md, SHIP_STATUS.md,
docs/checkout-poc-luna-unblock-plan.md, and
docs/checkout-poc-runtime-and-luna-handoff.md. Inspect current status and
relevant code/evidence before making changes; preserve all uncommitted work,
untracked files, operation journals, and historical evidence.

Implement the independent tasks in the handoff in dependency order. First
rerun the corrected session-access and baseline-schema integration tests on a
fresh disposable PostgreSQL cluster/database; validate migration and minimal
role grants there before any application DB changes. Then safely prepare the
intended database and loopback API/workbench if the required owner access is
available, and verify authorized/unauthorized access and incident intake.
Continue with actual explicitly consented source acquisition at commit
0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1, the local source/launcher and
recovery composition, deterministic gate/evidence persistence, and honest
workbench evidence states. Work through tasks that can be tested independently
when another dependency is blocked. Use meaningful positive and negative
tests, disposable DBs, and clearly labeled fake adapters for local coverage.

The Nebius image import 404 is a separate unresolved external issue. Do not
repeat the retained failed or uncertain provider operation, reset journals,
send support messages, or create a new provider import as part of this packet.
Document the exact runtime qualification and trusted receipt gaps. Do not run
repository code on the API host; preserve pinned commits, explicit consent,
lease/version/budget fences, test and secret protections, and clean replay
independence. Do not present synthetic or local fixture output as trusted live
evidence, create a PR, or mark M3/M4 complete without their real acceptance.

The user has authorized necessary admin actions and API calls; apply that
authorization within these task boundaries and avoid unnecessary external
calls. Keep credentials out of output. Update todo.md,
docs/evidence/checkout-poc-test-report.md, and docs/implementation-log.md
with actual commands, exit results, evidence paths, implementation revision,
remaining blockers, and next concrete task. Report what works and what remains
unverified. If a contract or security boundary requires a larger design
decision, preserve the evidence and hand it to Terra rather than bypassing it.
```
