# M3 recovery plan for GPT-6 Luna

This is a historical diagnosis, not the current Luna work queue. For model
switching use [the Terra/Luna routing plan](m3-m4-model-routing.md) and
[active handoff](m3-m4-active-handoff.md). Luna should execute a READY_LUNA
packet under stable contracts; do not repeat Task 1 or restart the old import
attempts merely because this document mentions them.

For the current repository snapshot and M3/M4 deployment work, use the newer
[GPT-6.1 Terra completion plan](m3-m4-terra-completion-plan.md). Preserve this
document as the historical diagnosis and Task 1/2 evidence trail.

Prepared 2026-10-26 from repository code and retained live observations. Task 1
was completed locally on 2026-10-26 as recorded below; this remains a work plan,
not M3 acceptance.

Latest live follow-up (2026-10-26) supersedes the earlier no-live-import status:
one corrected one-shot request for a fresh, independently verified platform
digest was accepted as `01a17900-0b82-7006-9584-77d718afd5fa` and failed with
registry HTTP404. The terminal failure and three-event journal recovered from
PostgreSQL. The selected source manifest is available directly from Docker Hub.
Omitting the target tag did not resolve the failure. Preserve the attempt and
use `docs/m3-nebius-import-support.md`; do not repeat it. Task2's successful-import
exit and Tasks3-6 remain open. Local diagnostic fixes passed 37 unit and 12
PostgreSQL tests; no repository execution or trusted receipt was produced.

## What is actually blocked

1. **Task 1 complete locally: clean replay semantics corrected.**
   `services/runner/candidate_workspace.py:workspace_for_phase` chooses
   `clean_upload`, which previously contained unpatched original bytes. This
   defect was reproduced and fixed: baseline selects original bytes; candidate
   and clean each independently rebuild from pinned source and unchanged test,
   then apply the retained patch. Distinct phase journals and fresh executions
   remain required. See Task 1 evidence below. This local result does not
   establish live replay.
2. **Pinned runtime import has no successful evidence.** The platform-manifest
   attempt `01a173a3-0a88-765e-91e1-7a4a476328da` failed during registry pull with
   HTTP 404. A separate index-digest attempt returned `ApiStatusCodeError`; its
   HTTP status/body were not captured and no operation UUID surfaced. A later
   image inventory was empty. That inventory does not prove no operation ever
   existed. Preserve attempt guards and investigate uncertain submissions.
3. **Runtime qualification and trust provisioning are unfinished implementation
   and deployment work.** `services/runner/admission.py` validates signed claims
   for 22 controls; it does not perform their assessment. The actual confined
   template has not passed live qualification. No accepted production capability
   profile, assessor trust configuration, or receipt-signing deployment has been
   established. Missing signing setup is not a GitHub login permission problem.
4. **The full workflow is not live accepted.** The real source-read run fetched
   only `pyproject.toml` and stopped at TRIAGING. It is not a complete application
   checkout, reproduction, patch, or repaired replay. Baseline durable collection
   and prepared-environment registration still have documented wiring gaps.
   There are no three trusted execution receipts or actual seven-gate verdict.

Task 2 diagnosis update (2026-10-26): the retained index attempt records only
`ApiStatusCodeError`, with neither HTTP status nor operation UUID. The old
exception cannot be reconstructed from that record; do not query or resubmit
the same digest to try to infer it. Installed `contree-sdk` 0.3.6 source shows
`images._import_image()` starts an operation and then polls internally before
returning an image, while the base client wraps import starts in a circuit
retrier for `ApiTimeoutError` and `TooManyRequestsError`. Thus callers using
`import_from()` do not durably retain an accepted operation UUID before polling,
and the SDK can repeat the start request on those exceptions. A new live attempt
must use a reviewed one-shot admission path that persists intent before POST and
stores the returned UUID before any poll. Added a one-shot REST transport with
required durable callbacks and mocked no-retry/retention-order tests, plus a
bounded exception normalizer. A later local slice added migration0031 and an
`ImageImportJournal`; fake HTTP and PostgreSQL tests now exercise the callbacks
and restart path together. Production runtime admission/operator startup is not
wired to the qualified sandbox execution path; the default-off operator CLI is
available for a future explicitly admitted image-only call. This cannot recover
the historical missing status or establish a live image. Task 2 therefore
remains incomplete. Official API behavior and headers are documented
at the [Nebius image import API](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/images/import-a-container-image-from-a-registry).

Additional request-shape finding: a local call to the installed SDK's
`OCIReference.from_oci()` for a digest produces a source URL ending in
`@sha256:<digest>` and also sets `ref.tag` to `python@sha256:<digest>`; the
high-level `_import_image()` defaults its API target `tag` to that value. The
official API describes `tag` as the listing identifier and permits omitting it
for a private image. This is a plausible cause of the earlier provider failure,
not a proven cause because the old HTTP status/body were not retained. The new
one-shot request deliberately omits `tag`; its fake-transport test checks the
exact body. A corrected, uniquely admitted provider attempt would be required
to confirm or reject the hypothesis.

## Working with Luna

Use this repository's local Codex workspace and select GPT-6 Luna in the model
picker if available. Use High reasoning for debugging/integration. This is a
workflow recommendation, not a claim that a setting guarantees correctness.
Keep ReplayForge's Nebius/NVIDIA runtime model configuration unchanged.
Give Luna one numbered task below at a time; require a concrete diff and evidence
before proceeding. Preserve the current dirty working tree and existing evidence.
Never paste credentials or private keys into chat. Use their existing ignored
local configuration. Do not repeat paid acceptance probes as routine tests.

## Task 1 — Correct clean replay locally

**Completed locally 2026-10-26; M3 remains open.** RED:
`uv run pytest tests/unit/test_candidate_workspace.py -q` produced 2 failed,
8 passed because clean contained original `x=1` while patched candidate had
`x=2` and different workspace hashes. After correcting `CandidateWorkspace`
and phase selection, the same command produced 10 passed. Focused disposable
PostgreSQL materialization/replay tests produced 24 passed, one upstream
Starlette/AnyIO deprecation warning, exit 0; artifact:
`docs/evidence/m3-clean-replay-dispatch-focused.xml`. Ruff check and format
check passed, and targeted mypy reported no issues in 2 source modules. Exact
details are in `docs/authorized-materialization.md` and the implementation log.

- Inspect candidate workspace, authorized materialization, patched journal,
  replay dispatch, measured producer, confinement template, and related tests.
- First reproduce the semantic bug with a small archive test: candidate and clean
  must both contain patched application bytes and byte-identical reproduction
  test content; the baseline must contain original bytes.
- Rebuild clean inputs independently from pinned original source and the retained
  patch. Preserve distinct phase journals, materialization/compute operations,
  leases, and no-resubmission handling. Never reuse a post-execution candidate
  image as the clean replay's starting state.
- Audit existing persisted clean intents. Do not mutate them or reuse an intent
  whose archive/hash was created under the old behavior; preserve it and use an
  admitted new run for acceptance.
- Run `uv run pytest tests/unit/test_candidate_workspace.py -q`, relevant
  authorized-source/patched-materialization integration tests in disposable
  PostgreSQL, and the changed modules' Ruff/format/type checks.
- Correct the superseded claims in authorized-materialization documentation and
  the tracker after tests establish the behavior. No cloud call is needed here.

**Exit:** baseline original; candidate and clean patched with equal source/test/
patch identities; separate fresh executions are required by dispatch; meaningful
negative tests pass. Do not require different archive hashes merely to prove
independence—identical bytes can and should have identical content hashes.

## Task 2 — Diagnose image import completely

- Read the installed contree-sdk source and official import documentation before
  changing request shape. Verify the sandbox endpoint, SDK version, explicitly
  resolved project/auth configuration, scheme, registry host, digest syntax and
  platform. The installed SDK expects `NEBIUS_PROJECT_ID`; do not print values.
- Add a bounded operator diagnostic using existing transport/secret handling.
  Capture HTTP method/path, status, sanitized bounded error fields, request/trace
  ID when provided, timestamp, SDK version and immutable request hash. Never log
  Authorization, cookies, registry passwords, complete credential-bearing URLs,
  or unrestricted response headers/bodies.
- Make default invocation offline. With mocked transport, prove API rejection,
  lost response, accepted operation, bounded polling, terminal failure, restart
  and secret redaction. Commit durable intent before POST and retain the operation
  UUID immediately after a 201 response, before waiting.
- Local durable callback evidence (2026-10-26): migration0031 and
  `ImageImportJournal` make the source-digest claim sticky, persist a known
operation UUID before polling, retain structured diagnostics and terminal
status/image UUID, then validate ordered event checksums and bindings on
restart. The typed lifecycle also requires the journal project/request to
match the HTTP client and blocks GET recovery unless that journal has the known
operation in OPERATION_KNOWN. A default-off operator controller/CLI now submits
only absent attempts and resumes known operations with GET; uncertain attempts
are reported without POST. Fake HTTP plus disposable-PostgreSQL tests passed
12 cases combined with patched-materialization, with one upstream deprecation
warning; 32 selected unit tests passed. This is local composition evidence only:
the CLI is not connected to qualified runtime admission/deployment, and no real
provider result exists.
- Investigate the prior uncertain index attempt through supported GET/discovery
  facilities. An empty image list is insufficient to authorize blind resubmission.
  A new request needs a diagnosed/corrected configuration or reference and an
  explicit bounded attempt record; keep all older guards.
- If a diagnosed request still fails on the provider, prepare a support packet:
  project ID, public image reference, operation/request ID, UTC time, SDK version,
  HTTP status and redacted provider error. The user can send it to Nebius support;
  do not send credentials. Never send messages without user authorization.
- Avoid publishing/replacing a shared image tag. The import API documents that a
  colliding public tag can replace the existing tag; use an admitted private import
  or an approved unique name.

**Exit:** known terminal import success, provider image UUID, exact OCI source
digest/platform and input/operation/output evidence retained. Keep the OCI digest,
provider snapshot UUID, prepared filesystem hash and configuration hash separate.
Nebius imports a flattened rootfs and ignores most OCI configuration metadata.

## Task 3 — Qualify the actual runtime and configure trust

- Prepare a minimal pinned Python/pytest environment with recorded package and
  dependency identities. Run only tiny controlled qualification probes remotely.
- Implement an assessor outside the untrusted child. Assess the actual production
  confinement template against every REQUIRED_CONTROLS entry in admission.py:
  image identity, non-root/read-only/no-host-access, syscall/network/credential
  boundaries, CPU/memory/PID/time/storage/output/file limits, fresh workspace,
  owned termination, artifact integrity and retention policy.
- For each control retain actual supporting evidence and PASS/FAIL/UNKNOWN. A
  requested limit or code hash alone is not evidence that the limit is enforced.
  A provider guarantee needs its documented scope and any required operator
  configuration. Keep unsupported controls UNKNOWN/FAIL; do not generate a
  profile with all fields set to PASS to satisfy admission.
- The operator must designate the trusted assessor and approve its trust root.
  Provision its signing key outside workloads; configure only its public key at
  admission. Use a distinct collector receipt key, also inaccessible to guest
  code/models/browser. Key generation alone does not prove any control.
- If a required control cannot be established, record the exact incompatibility.
  A narrower demonstration policy would require an explicit documented product
  decision and distinct claims; it cannot close the existing M3 criteria.

**Exit:** live, evidenced, time-bounded capability attestation for exact runner,
image, template/configuration and limits; trusted collector deployment; all
required admission controls satisfied under the unchanged M3 policy.

## Task 4 — Finish the admitted worker composition

- Reuse existing source broker, materialization, baseline, patch, replay producer,
  delivery and verification journals rather than adding another workflow engine.
- Connect real source acquisition to measured baseline preparation, dispatch,
  protected collection and durable baseline acceptance. Then admit patch
  generation, independently prepare candidate and clean workspaces, dispatch
  both, retain receipts and compose deterministic evidence.
- Persist known operations and signed receipts before handoff. On restart only
  collect known operations; never retry an uncertain model or sandbox submission.
- Bind exact run/source manifest/source tree/patch/test/OCI/configuration/plan/
  execution/operation/collector identity as required by existing contracts.
  Preserve current owner/membership/consent/lease/version checks and expiry.
- Prove local small-fixture orchestration, cancellation, expiry, tampering,
  revoked consent and crash recovery before live acceptance. Distinguish synthetic
  test results from remote execution evidence in all reports.

**Exit:** one admitted command can advance the real worker through the existing
stages and durable verifier handoff without manual DB edits or fabricated state.

## Task 5 — Execute one real small repair

- Choose a few real application/test files at a consented immutable repository
  commit and a concrete failing behavior. The earlier pyproject-only source check
  is insufficient. Do not upload the whole large repository for development.
- Retain the exact source manifest and reproduction test. Run original source in
  Nebius and confirm the intended behavioral failure, not a setup/import failure.
- Generate and admit a bounded retained patch from that observed failure. Apply
  it to source data; retain the reproduction test unchanged.
- Run candidate and separately rebuilt patched clean replay on fresh compute.
  Record distinct execution/operation IDs and actual command/process results.
- Collect three actual trusted signed receipts. Verify signatures and all exact
  bindings before making a repair claim. Signatures authenticate the collector;
  the verifier must still validate the contents and observations.

**Exit:** baseline intended failure plus actual candidate/clean results and all
receipt/report/artifact references. A failed real candidate is acceptable evidence
for an honest rejection; a missing runtime or fabricated test is not a repair.

## Task 6 — Gates, workbench and final acceptance

- Produce BASELINE_REPRODUCED, PATCHED_REGRESSION_PASS, EXISTING_SUITE_PASS,
  CLEAN_REPLAY_PASS, PATCH_SCOPE_PASS, ARTIFACT_INTEGRITY_PASS and
  SECURITY_GATE_PASS through the existing deterministic evaluator.
- Do not call a partial file test the entire existing suite. Retain the suite
  declaration/command/test identities and report actual scope/omissions.
- Persist the verdict/evidence under the run and inspect the real API-backed
  workbench. Each gate needs actual evidence, not mocked UI statuses. Display
  failure reasons, source/patch/image/configuration identities and inspectable
  bounded artifacts. Refresh/restart must recover the same result.
- Run relevant unit/contract/PG tests, lint/format/type checks, policy/secret/
  dependency checks and browser smoke for changed surfaces. Reuse prior results
  only where their implementation and scope remain applicable.
- Record commands, actual exits, implementation commit or uncommitted base,
  evidence hashes, live calls/costs when returned, limitations and next work.

**Exit:** one real VERIFIED repair with every mandatory gate PASS, or a real
NOT_VERIFIED repair with the actual failing gate/receipt visible. M3 only closes
when all user-required execution, trusted receipt and UI evidence exists. M4
approval/publication remains a separate exact-human-approval action.

## Copyable first prompt

```text
Work in C:\Users\dhanu\Downloads\ReplayForge using GPT-6 Luna.
Read AGENTS.md, Architecture.md, instructions.md, milestones.md, the current-focus
block of todo.md, and docs/m3-luna-recovery-plan.md. Inspect the dirty working tree
and preserve unrelated work and historical evidence.

Task 1 is complete locally. Task 2 has a default-off operator CLI, one-shot
adapter and durable PostgreSQL journal exercised together using fake HTTP, but
remains unaccepted: the old index attempt's exact status is unrecoverable, the
CLI lacks qualified runtime admission/deployment binding, and no successful live import
result exists. Review admission/provenance and charge prerequisites before any
provider call. Preserve the
prior uncertain-operation guards. Baseline must use
original bytes; candidate and clean independently rebuild the same pinned source
+ exact retained patch + unchanged test. Preserve distinct phase journals and
fresh compute IDs. Equal content hashes are expected for identical inputs. Do
not mutate old persisted intents to fit the correction.

Run only applicable local tests/checks, update the superseded documentation and
todo with actual evidence, and report the concrete diff and results. No cloud
calls are needed for local diagnostics. Do not change authentication, weaken
admission, invent control PASS results, or mark M3 complete. Preserve uncertain
operation guards and make provider errors diagnosable before another admitted
live attempt. Continue in this order until
the complete real repair/gate/UI acceptance exists or an evidenced external
provider dependency prevents further authorized progress.
```

## Official references

- https://developers.openai.com/api/docs/models/gpt-6-luna
- https://docs.tokenfactory.nebius.com/api-reference/sandboxes/images/import-a-container-image-from-a-registry
- https://docs.tokenfactory.nebius.com/sandboxes/concepts/execution-lifecycle
- https://github.com/nebius/contree-sdk
