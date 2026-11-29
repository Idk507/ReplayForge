# ReplayForge M3/M4 technical completion plan: Terra and Luna

Prepared 27 October 2026, Asia/Kolkata. Status: researched implementation handoff;
M3 and M4 remain open. The user's target is deployment today. This document
defines the work and the real external dependencies; it does not promise that
an unresolved provider failure will be fixed within a particular number of hours.

Workspace: `C:\Users\dhanu\Downloads\ReplayForge`.

Development model allocation, switch checkpoints and copyable prompts are in
[the Terra/Luna routing plan](m3-m4-model-routing.md). The current packet is in
[the active handoff](m3-m4-active-handoff.md): Luna L1 is ready after T1's
initial contract checks, then Terra returns for source/runtime composition. This file
remains the shared technical specification for both models; the legacy filename
is preserved so existing links keep working.

## 1. Read this first: the actual problem

M3 does not need M4 approval or publication to run a repair. M4's live PR exit
does require a genuinely VERIFIED M3 repair. A rejected repair can demonstrate
honest M3 evidence handling, but cannot authorize M4 publication.

The remaining work has four separate causes:

1. **Provider/runtime dependency:** a valid public Python manifest was directly
   fetched and hash-checked, but Nebius accepted its import and then reported
   registry HTTP 404. The provider's internal cause remains unknown. An installed
   SDK and valid credentials do not resolve that error or establish image identity.
2. **Missing production trust assessment:** the capability verifier checks signed
   assertions, but an actual assessor has not established the required controls
   for the exact confined runtime. Collector/gate keys also need a deployed,
   isolated trust configuration. Generating keys alone establishes no controls.
3. **Incomplete application composition:** source, materialization, baseline,
   patch, replay, verdict and UI components exist. Their complete real workflow
   has not been driven and persisted. A deterministic producer that derives all
   seven gates from the actual execution set is still missing.
4. **Live M4 and deployment acceptance:** authenticated review, token brokerage
   and publisher code exist, but there is no real approval-bound PR acceptance,
   completed hidden evaluation, or publicly accepted deployment configuration.

Do not spend another session merely repeating these descriptions. Work through
the numbered stages below, retaining evidence for each completed capability.

## 2. Repository authority and starting state

Read these before changing code:

- [AGENTS.md](../AGENTS.md), [Architecture.md](../Architecture.md),
  [instructions.md](../instructions.md), [milestones.md](../milestones.md),
  [todo.md](../todo.md), and [contracts](../specs/contracts.md).
- [Earlier recovery plan](m3-luna-recovery-plan.md),
  [baseline design draft](m3-baseline-runtime-research-draft.md),
  [baseline worker](baseline-worker.md), [confined runner](confined-runner.md),
  [authorized materialization](authorized-materialization.md),
  [durable producer](durable-producer.md), [verification gates](verification-gates.md).
- [Authenticated approval](authenticated-approval.md),
  [GitHub publication](github-publication.md), [evaluation](evaluation.md),
  [GitHub authentication](github-authentication.md).

The latest implementation in this handoff is uncommitted on top of the existing
checkout. Run `git rev-parse HEAD` and `git status --short`; preserve every
unrelated UI/authentication change and every retained attempt record. Do not
reset, clean, remove guards or assume HEAD contains all files discussed here.
See the generated [handoff snapshot](evidence/m3-m4-terra-handoff-snapshot.json)
for file hashes and actual evidence totals at handoff time.

Older documents contain historical statements such as "approval HTTP is missing"
or "no live import was attempted." Those are superseded by newer code/evidence.
Use the latest tested code and timestamped records, not an old checkbox or a
single historical paragraph. Preserve the old evidence and label supersession.

### What already exists and should be reused

- Authorized pinned source broker and bounded original-file handoff:
  `services/auth/collection.py`, `services/orchestrator/source_broker.py`,
  `services/orchestrator/authorized_materialization.py`.
- Original source/test upload and measured preparation:
  `services/runner/materialization.py`, `services/orchestrator/materialization.py`,
  `services/persistence/materialization.py`.
- Safe patched input construction:
  `services/runner/candidate_workspace.py`,
  `services/orchestrator/patched_materialization.py`,
  `services/persistence/patched_materialization.py`.
- Baseline dispatch and signed-report reducer:
  `services/orchestrator/baseline_dispatch.py`,
  `services/orchestrator/baseline_delivery.py`, `services/persistence/baseline.py`.
- New baseline durable journal and confined composition:
  `services/persistence/baseline_producer.py`,
  `services/runner/confined_baseline_provider.py`,
  `services/orchestrator/confined_baseline.py`,
  `services/orchestrator/produced_baseline_delivery.py`.
- Patch inference and stage handoff:
  `services/orchestrator/repair_flow.py`, `services/orchestrator/patch_worker.py`,
  `services/persistence/patch.py`, `packages/providers/patch.py`.
- Candidate/clean production and delivery:
  `services/runner/durable_producer.py`, `services/runner/confined.py`,
  `services/persistence/producer.py`, `services/orchestrator/replay_dispatch.py`,
  `services/orchestrator/produced_delivery.py`.
- Gate consumption, artifact storage and verdict persistence:
  `services/verifier/authenticated.py`, `services/verifier/gates.py`,
  `services/persistence/evidence.py`, `services/persistence/verification.py`.
- Approval and publication:
  `services/auth/approval.py`, `services/auth/installation.py`,
  `services/auth/publication.py`, `services/approval/journal.py`,
  `services/orchestrator/publication.py`, `services/publication/github.py`.

Do not replace these with a second orchestrator or a standalone script that
executes tests but bypasses the worker journals and cannot show a run in the UI.

### Evidence that exists, and its limits

- [M2 fixture exit](evidence/m2-final-exit.json) records a retained real fixed
  checkout contingency. It explicitly says production M2 is not complete and
  cannot authorize execution or verification. Preserve it; do not promote it.
- [Real M3 source read](evidence/m3-live-source-acquisition.json) proves one
  consented `pyproject.toml` read at a pinned GitHub commit and a TRIAGING
  checkpoint. It is not a complete checkout incident or test execution.
- [Real Tavily evidence](evidence/m3-live-research.json) records one successful
  search. It proves the service plumbing; some returned pages have versions that
  differ from the query. Check relevance/version before using them for a repair.
  Do not repeat a paid search merely to demonstrate configuration again.
- [Import failure](evidence/m3-runtime-import-failure-support.json) and the
  [support packet](m3-nebius-import-support.md) record the accepted operation,
  terminal failure and successful journal recovery. They do not prove a runtime.
- [Baseline producer regression](evidence/m3-baseline-producer-final.xml) has
  43 passing local tests, including existing replay producer tests.
- [Fenced baseline regression](evidence/m3-baseline-producer-fenced.xml) has
  26 passing tests after the dispatch-intent check was strengthened.
- [New controller acceptance](evidence/m3-confined-baseline-worker.xml) has
  four passing disposable-PostgreSQL cases with mocked provider responses:
  submit/collect/cached restart, pending recovery, uncertain response handling,
  and denial of test-origin evidence at production delivery. This is initial
  local acceptance, not a finished worker scheduler or live repair.
- [Session/publication checks](evidence/session-publication-checks.json) record
  1,418 passing backend cases at an older implementation, synthetic UI checks,
  and explicitly no live GitHub writes. That is historical scope, not a fresh
  full regression for the current dirty tree.

Migration 0032 adds the baseline producer tables and audit kinds. It has been
tested in disposable databases; this workstream has not applied it to the
configured application DB. The last observed application migration was 0031.
Check the actual current database version read-only before deciding what to do.

## 3. Authoritative references and how to apply them

Sources were consulted on 27 October 2026. These are implementation references,
not evidence that ReplayForge's particular deployment passed a control.

- **R1 — [Nebius image import](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/images/import-a-container-image-from-a-registry).**
  The API describes asynchronous import and an operation UUID. It imports a
  flattened filesystem and ignores most OCI configuration. An omitted listing
  tag is private. Persist the accepted operation; keep source identity and
  result snapshot distinct. Replacing a shared listing tag is inappropriate.
- **R2 — [Nebius execution lifecycle](https://docs.tokenfactory.nebius.com/sandboxes/concepts/execution-lifecycle).**
  Each operation starts fresh compute; a saved image carries files. Inspect
  process exit/signal/timeout separately from operation status. A client wait
  ending is not itself evidence that remote work ended.
- **R3 — [Nebius security/data handling](https://docs.tokenfactory.nebius.com/sandboxes/operate/security-and-data-handling).**
  Use the service's VM boundary plus application controls. Explicitly disable
  networking on relevant spawns and keep control credentials out of the guest.
  Confirm unresolved data-retention scope; disposable files do not establish
  deletion of all provider records.
- **R4 — [Nebius limits/retention/usage](https://docs.tokenfactory.nebius.com/sandboxes/operate/limits-retention-and-usage).**
  Check current retention and quota details for the account. Record actual
  returned usage; absent billing data is unknown, not zero cost.
- **R5 — [Official Contree SDK repository](https://github.com/nebius/contree-sdk).**
  Compare examples to the installed version before copying them. The current
  upstream README uses an injected client; local 0.3.6 has different construction
  and retry behavior. Do not upgrade the dependency during deadline recovery
  without a separate compatibility check and lockfile review.
- **R6 — [OCI descriptors](https://github.com/opencontainers/image-spec/blob/main/descriptor.md)**
  and **[OCI layers](https://github.com/opencontainers/image-spec/blob/main/layer.md).**
  Verify content against the descriptor digest and platform. A rootfs comparison
  alternative must account for layer application, whiteouts and file metadata;
  hashing a few installed files does not prove complete image equivalence.
- **R7 — [Linux cgroup v2](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html).**
  Use the CPU, memory and PID controller interfaces as the reference for bounded
  enforcement probes and readback, rather than treating a spawn request as proof.
- **R8 — [Linux seccomp](https://www.kernel.org/doc/html/latest/userspace-api/seccomp_filter.html).**
  Validate the filter and denied behaviors. The kernel documentation explicitly
  describes syscall filtering as one mechanism rather than a complete sandbox.
- **R9 — [tmpfs manual](https://man7.org/linux/man-pages/man5/tmpfs.5.html).**
  Validate the writable mount's byte and inode limits, including observed
  exhaustion behavior, when assessing the confined template.
- **R10 — [PostgreSQL 16 locking](https://www.postgresql.org/docs/16/explicit-locking.html).**
  Reuse transactional run/job locks, CAS versions and append-only claims.
  Database locks do not make an HTTP POST and a DB commit atomic together.
- **R11 — [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence).**
  Checkpoints and cross-run stores serve different purposes. Preserve the
  existing request/submission journals around external effects; a checkpoint
  alone cannot safely repeat an uncertain external action.
- **R12 — [GitHub App JWT](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-json-web-token-jwt-for-a-github-app).**
  Use the documented RS256 claims, issuer and bounded lifetime. Verify the
  configured signing key against the actual App, not just PEM syntax.
- **R13 — [Installation token restriction](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app).**
  Scope a token to the selected repository and permissions; validate the response
  and expiry. Current token formats need not have a fixed 40-character length.
- **R14 — [Git trees](https://docs.github.com/en/rest/git/trees),
  [Git commits](https://docs.github.com/en/rest/git/commits),
  [references](https://docs.github.com/en/rest/git/refs), and
  [pull requests](https://docs.github.com/en/rest/pulls/pulls).**
  Use the existing publisher's content-addressed object construction and exact
  branch/PR discovery. The API does not supply the app's durable idempotency.
- **R15 — [Repository contents behavior](https://docs.github.com/en/rest/repos/contents).**
  Preserve the publisher's Git-object reads and file-mode checks; do not replace
  them with a convenience read that can obscure a symlink's identity.
- **R16 — [Next.js self-hosting](https://nextjs.org/docs/app/guides/self-hosting)**
  and **[FastAPI HTTPS](https://fastapi.tiangolo.com/deployment/https/).**
  Prepare explicit public origins, TLS termination, trusted proxy handling and
  cookie behavior. A listening development server is insufficient deployment
  acceptance. Also read the installed Next.js guide required by `apps/web/AGENTS.md`.
- **R17 — [Tavily search API](https://docs.tavily.com/documentation/api-reference/endpoint/search).**
  Keep bounded results, documented request fields, recorded source metadata and
  returned usage. Search snippets remain untrusted model context.
- **R18 — [pytest reports](https://docs.pytest.org/en/stable/how-to/output.html)**
  and **[Playwright CLI](https://playwright.dev/docs/test-cli).**
  Use retained JUnit plus actual browser assertions. Screenshots or a test count
  alone do not establish the workflow's semantics.

## 4. Dependency graph and delivery priority

```mermaid
flowchart TD
  A[Review current code and preserve journals] --> B[Finish baseline worker and delivery]
  A --> C[Diagnose provider import and qualify runtime]
  B --> D[Connect authorized source and prepared workspace]
  C --> D
  D --> E[Actual intended baseline failure]
  E --> F[Retain patch and independently prepare two patched inputs]
  F --> G[Candidate and clean fresh executions with trusted receipts]
  G --> H[Deterministic seven-gate producer and durable verdict]
  H --> I[Workbench evidence and real M3 acceptance]
  I --> J[Authenticated exact human review of VERIFIED repair]
  J --> K[Restricted token and one draft PR with recovery]
  I --> L[Hidden evaluation and honest report]
  K --> M[M4 acceptance]
  L --> M
  I --> N[Public-host configuration and deployment checks]
  M --> N
```

Baseline/replay composition, gate production, evaluation tooling and public-host
configuration can be developed locally while the provider dependency is being
investigated. The live acceptance steps require the qualified runtime. M4
publication also requires the actual human approval of the eventual patch.

For today's delivery, choose one tiny incident and use the existing stack.
Defer general language support, vector memory, additional tools, broad repository
benchmarks, aesthetic redesign and orchestration rewrites. No new authentication
system is needed; complete the current interfaces and their real acceptance.

## 5. Stage 0 — Establish the exact starting point

**Inputs:** dirty checkout, existing evidence, local service configuration.

1. Read governing documents and inspect `git status`, HEAD and recent diffs.
2. Inspect the new confined baseline modules and their four-case local acceptance.
3. Check the actual DB version without printing any DSN or environment values.
   The disposable test DB must remain separate from the application database.
4. Identify which process owns the worker, auth/API and web ports before restart.
5. Use configured ignored secret files. Never copy values from chat into source,
   reports, command-line arguments or test artifacts.

**Done:** a small timestamped inventory identifies the code base, worktree
changes, schema versions, retained attempts and next missing behavior.

## 6. Stage 1 — Finish and harden the confined baseline controller

**27 October T1 update:** The retained reproduction binding, bounded single-lease
heartbeat driver, terminal journal observation, and production-shaped synthetic
delivery/recovery have initial local tests. See `m3-m4-active-handoff.md` for
the evidence and Luna L1 coverage packet. The list below is historical planning,
not a statement that each listed item remains undone. Source-to-launcher
composition, additional adverse cases, runtime qualification and live evidence
remain open. No milestone exit is implied.

**Current code:** `ConfinedBaselineProvider`, `advance_confined_baseline`,
`BaselineProducerJournal`, `DurableConfinedBackend`, `deliver_produced_baseline`.

**Current positive evidence:** one synthetic controller path persists a
premeasurement, submits once, collects/signs a baseline carrier, and restores the
cached result without provider I/O. TEST_TRANSPORT remains at REPRODUCING and
cannot enter PATCHING. Pending and unknown submissions do not trigger a new POST.

**Remaining implementation/validation:**

1. Bind the controller to the retained `ReproductionJournal` artifact before
   dispatch, matching run/source/context, reproduction target, test name and
   expected behavioral marker. The new provider currently compares run refs;
   it does not yet reload the reproduction artifact as the older provider does.
2. Add a bounded worker driver that claims only REPRODUCING for the selected
   run and maintains the same lease while polling. `Store.claim` permits only
   three acquisitions; do not burn a new lease acquisition on every status poll.
   The current lease is 30 seconds while a workload may take up to 60 seconds;
   heartbeat safely during waits and stop when the fence is lost.
3. Connect current repository membership/consent checks through the existing
   authorization boundary before actions. Keep App/vault credentials in auth.
4. Test production-shaped receipt delivery with explicit synthetic authority:
   matched failure -> PATCHING plus queued patch; invalid reproduction ->
   INCONCLUSIVE; exact redelivery -> read reconciliation. Mark these as synthetic.
5. Test a crash after carrier retention and before reducer acceptance; after
   baseline report retention and before acceptance; after acceptance and before
   response. Recovery must not sign new facts, renew time or repeat execution.
6. Add cancellation, revoked consent, wrong owner, stale lease/version, expiry,
   tampered report, changed source/test/configuration and concurrent-delivery tests.
7. Confirm no raw JUnit, source, key or bearer value enters events or public results.
8. Retain an actual owned terminal observation through `OperationJournal` when
   compute is observed terminal. Distinguish that observation from client
   shutdown and from later evidence acceptance; never invent terminal status.

The new controller currently returns a bounded status but has no complete
scheduler/launcher composition. It validates admission again before collection;
an expired profile or missing measurement fails closed. Do not bypass that
failure to make cached execution look fresh. References: R2, R10, R11.

**Tests to extend:** `test_confined_baseline_worker.py`,
`test_baseline_preparation.py`, `test_baseline_delivery.py`,
`test_baseline_dispatch.py`, `test_patch_worker.py` under `tests/integration`.

**Done:** a single admitted worker path can submit, resume, retain and accept a
baseline through existing reducers, with exactly one POST and no manual DB edits
needed by the application. Synthetic tests still do not close live M3.

## 7. Stage 2 — Connect real source and measured materialization

**Files:** `authorized_materialization.py`, `materialization.py`,
`patched_materialization.py` in `services/orchestrator`, their journals, and
`services/runner/source_archive.py` / `materialization.py`.

1. Pick a small authorized application and concrete incident at a pinned commit.
   Use a few files and a declared complete tiny test suite. The existing
   pyproject-only source-read run is insufficient; it may require a new run with
   a complete approved manifest. Do not relabel its TRIAGING record as a repair.
2. Obtain original bytes through the current broker, not sanitized model context.
   Check path set, byte length, SHA256, Git blob identity and immutable commit.
3. Retain the generated reproduction artifact separately. Original application
   source must remain unchanged during reproduction.
4. Upload/extract data using the fixed materializer in Nebius, with one-use
   intent before POST and immediate known-operation retention.
5. Read back and measure the saved workspace. Derive `PreparedImageBinding`
   from that result and the actual admitted plan/configuration. Never fill
   measured facts with the hashes the caller hoped to observe.
6. Wire the measured result into the Stage 1 provider and worker driver.

**Pitfalls:** source archive and expanded content are tightly bounded; file modes
and symlinks have explicit restrictions. Import/setup errors are not the intended
baseline failure. A manifest subset cannot establish tests outside its declared
scope. Never run repository code or package installation on the Windows/API host.

**Done:** one command advances a consented small source manifest to a measured,
dispatchable baseline workspace, with recovery and revocation tests.

## 8. Stage 3 — Resolve the runtime import dependency

This is a real external dependency, not an M4/login dependency.

### Confirmed facts

- The latest corrected one-shot import returned an accepted operation, then
  terminal FAILED with registry HTTP 404. The source was
  `docker.io/library/python@sha256:57d96f71de145a98e7ceca18ee4ade77bba4103a33a72dfaea026b23625c6bf0`.
- Docker Hub's independently fetched platform manifest matched that digest.
- Omitting the destination listing tag did not make the fresh import succeed.
  This does not establish exactly why either older attempt failed.
- The historical uncertain index attempt lacks sufficient original HTTP data.
  An empty image inventory/history result does not prove it never ran.

### Investigation sequence

1. Read the retained request hash, operation ID and sanitized failure record.
   Compare installed 0.3.6 source with R1/R5; do not mix latest upstream APIs
   with the installed package or change URL syntax by guesswork.
2. Use bounded GET-only observation of recorded IDs if new information is needed.
   Inspect provider status separately from the registry's upstream status.
3. Use the ready support packet to ask Nebius whether digest imports and this
   registry/platform are supported, and request the operation's pull failure
   explanation. Do not send the message without user instruction to send it.
4. Distinguish hypotheses: unsupported digest parsing, registry authentication
   behavior, provider-side registry access, unavailable upstream object/layer,
   or platform/reference conversion. Each needs a discriminating provider
   observation or documented correction; none is established by credentials alone.
5. Only after a documented correction, use a bounded one-shot import with durable
   intent. Preserve older attempts. Do not defeat a source-digest guard by using
   a different journal, deleting rows or changing a label.

### Alternatives if import cannot be fixed promptly

- A provider-supported private registry or supported exact-image reference may
  work, but first verify its manifest independently and establish the supported
  provider path. A mutable tag-to-digest lookup before a later tag import leaves
  a race; it does not automatically prove imported content.
- Independently comparing an inspected provider rootfs to a verified OCI layer
  application is possible in principle. It is substantial new work involving
  whiteouts, links, modes, ownership and conversion rules. R6 is the reference;
  this is not a quick "hash Python" substitute.
- Architecture.md permits a designated remote Linux alternative if the preferred
  provider cannot satisfy the required controls. That is a documented deployment
  choice with its own assessment and evidence, not permission to run source on
  this workstation or claim the Nebius integration passed.

**Done:** retain a known terminal import success and provider snapshot with an
independently justified exact source/platform binding, or explicitly record the
provider incompatibility. The latter does not close the current Nebius M3 exit.

## 9. Stage 4 — Assess the runtime and provision trust

`services/runner/admission.py` requires all 22 controls. The assessor must be
trusted application/operator code outside the untrusted child, with retained
supporting evidence. Probe the actual workload template, not only an earlier
diagnostic on a different image. R2/R3/R7/R8/R9 inform the assessment.

For each control record PASS/FAIL/UNKNOWN, evidence hash, observed time, exact
image/template/limit binding and expiry:

1. `remote_linux`: observed remote Linux workload environment, correlated to the
   owned provider operation; a local platform string is insufficient.
2. `image_digest_verified`: Stage 3 provenance plus measured prepared-environment
   identity; keep base OCI identity and modified snapshot separate.
3. `non_root`: actual child UID/GID and an attempted privileged operation.
4. `read_only_root`: observed child mount state and bounded write-denial test.
5. `no_privileged_mode`: evaluate the untrusted child's effective privileges and
   provider scope. The fixed supervisor currently uses guest root for setup.
   Do not claim the entire VM is rootless. If policy requires that interpretation,
   record incompatibility instead of redefining the gate to pass.
6. `no_host_mounts`: bounded mount inspection plus applicable provider guarantees;
   absence of one Docker socket alone proves too little.
7. `syscall_filter`: exact filter identity and bounded denied syscall checks.
8. `offline_execution`: explicit network setting for every spawn plus observation
   of the relevant runtime boundary.
9. `metadata_denied`: a bounded denial probe through the same child boundary.
10. `control_plane_denied`: no reachable privileged endpoints or injected control
    credentials; keep the observation's scope explicit.
11. `no_inherited_credentials`: exact empty/allowlisted environment and no key
    files in source, upload, image metadata or accessible guest paths.
12. `cpu_enforced`: controller readback plus bounded workload/accounting probe.
13. `memory_enforced`: controller readback plus safe bounded exhaustion behavior.
14. `pids_enforced`: actual process/thread creation limit behavior and readback.
15. `wall_timeout_enforced`: intentional timeout, owned cancellation and terminal
    observation; a client timeout alone cannot pass this control.
16. `writable_bytes_enforced`: observed writable mount limits and exhaustion.
17. `output_bytes_enforced`: a small controlled output-overrun probe and truncation
    or termination evidence from the actual collection template.
18. `file_count_enforced`: bounded inode/file creation test, not just a post-run
    enumeration that rejects a large tree after it already existed.
19. `ephemeral_workspace`: distinct execution identities and original/rebuilt
    inputs; never continue clean replay from candidate output.
20. `owned_termination`: termination of the owned operation and later terminal
    status. Do not cancel arbitrary guessed IDs.
21. `artifact_integrity`: protected supervisor collection, exact report/tree
    hashes, signature validation and hostile-file/oversize tests.
22. `retention_policy`: documented actual handling for source, uploads, results,
    operation logs and local evidence, with retention limitations disclosed.

Prepare tiny bounded probes, not large stress tests. Reuse evidence only when
its exact scope, validity and template identity legitimately cover the workload.
Keep unsupported controls UNKNOWN/FAIL. Do not bulk-fill PASS fields from code
inspection or create a synthetic REMOTE_SERVICE profile for live execution.

Provision distinct assessor, collector and gate-producer signing keys outside
guest/model/browser access; install only their public keys at consumers. Reuse
appropriate existing cryptography APIs. Record key IDs and public fingerprints,
not private material. No default hardcoded keys or automatic trust of a guest key.
Independence here means independence from model claims and the untrusted child;
do not invent a requirement for an unavailable vendor signing service. Prepare
and configure the trusted assessor/collector within the user's applicable
authorization. This is implementation work, not a reason to request another
blanket permission. Only actual observations may support its signed claims.

**Done:** the unchanged admission policy accepts a live, time-bounded assessment
for each actual execution configuration, with independent source evidence.

## 10. Stage 5 — Baseline and patch generation

1. Run the original source plus retained reproduction via the admitted baseline
   controller. Capture the intended behavioral assertion failure and signed report.
2. Reject syntax/import/dependency/setup errors as invalid reproduction; do not
   let them authorize PatchAgent.
3. Deliver the durably produced baseline through the existing reducer and queue
   PATCHING. Persist every binding before model inference.
4. Use the existing patch worker for one necessary bounded model call. Preserve
   source/context/expected marker, request identity and cost reservation. Never
   retry an uncertain inference after restart.
5. Retain the admitted exact patch. Keep the reproduction test byte-identical.

Patch generation/materialization and the inert publication patch applier now
accept the same valid Git no-final-newline marker for original/context lines;
the applier preserves unchanged unterminated bytes and emits LF for replacement
lines. Focused coverage is `tests/unit/test_publication_patch.py` (16 passed on
2026-10-27). CRLF remains unsupported, so keep the first publishable journey
within the documented LF-only diff/source scope.

**Done:** a real intended baseline failure enters PATCHING, and one retained
admitted patch enters VERIFYING through existing journals.

## 11. Stage 6 — Candidate and independent clean replay

1. Re-fetch or resolve the same authorized original source and unchanged test.
2. Build candidate and clean inputs independently with `prepare_candidate`.
   Both contain the same retained patch. Do not undo the clean-replay fix by
   choosing the original unpatched archive for CLEAN_REPLAY.
3. Use separate phase materialization journals and saved prepared images, then
   separate execution IDs/operations on fresh compute. Identical input hashes
   are expected; independence is about rebuild/dispatch, not randomizing bytes.
4. Measure inputs before each POST. Capture actual process/JUnit/final tree
   through the confined collector. Persist each receipt carrier before delivery.
5. Use `deliver_produced_replays` to retain the actual evidence bundle.

Run the declared existing suite as well as the regression. If it fits the bounded
plan, record exactly which files/tests constitute the full tiny suite. Otherwise
add a typed, budgeted suite action. Do not label one selected regression as the
entire repository suite.

Freshness matters: receipt authentication and gate authentication currently have
a 300-second age limit and five-second future skew. Do not renew observed_at on
restart or widen the threshold silently. Schedule the small journey accordingly;
if longer-lived evidence is required, design its authenticated retention semantics
explicitly before changing the contract.

**Done:** baseline, candidate and clean receipts exist for distinct owned
executions, with exact source/patch/test and per-phase runtime bindings.

## 12. Stage 7 — Implement the missing deterministic seven-gate producer

This is a substantive implementation gap. `GateVerifier`, `EvidenceStore` and
`VerificationJournal` consume authenticated evidence; they do not derive the
seven gate facts. A repository search currently finds `SignedGates` consumption
and synthetic fixtures, but no production gate-producing implementation.

Add a bounded producer in the existing verifier layer, for example a new
`services/verifier/producer.py`; the path is proposed, not an existing file.

### Trusted input contract

Load inputs from current owner-scoped journals and retained artifact bytes:
baseline action/receipt/report, candidate and clean actions/receipts/reports,
materialization measurements, exact patch/reproduction/source manifest, suite
declaration, assessment/security evidence and actual operation histories.
The model/browser must not provide gate statuses or expected identities.

Add a versioned execution-set artifact containing all three execution IDs,
operation IDs, prepared/result image UUIDs, measured source/final hashes,
OCI/dependency identities, per-phase configuration refs and receipt hashes.
Validate its contents against journals, include it in the manifest, and bind it
through the signed gate envelope. Existing execution receipts sign the plan and
tree/report facts; their operation ID is separately journal-correlated. Do not
claim they directly sign fields absent from their schema.

Resolve one contract issue explicitly: `GateContext` currently has one
`configuration_ref`, while `confinement_configuration_ref` includes the plan,
prepared image and execution ID, so phase configurations can differ. Do not force
all three to share an incorrect hash. Use an approved, versioned configuration-set
identity plus the exact per-phase artifact bindings, or version the context schema
and all consumers together. Add negative tests proving one altered phase cannot
pass. This is a design decision to implement, not an existing accepted contract.

### Derive every mandatory gate

- `BASELINE_REPRODUCED`: authenticate actual baseline, correlate its exact action
  and intended assertion, require no setup/import/syntax substitute.
- `PATCHED_REGRESSION_PASS`: authenticate candidate report for the unchanged
  regression and expected patched input; require a passing actual process/test.
- `EXISTING_SUITE_PASS`: compare actual test identities/counts and results to the
  retained suite declaration; skipped, missing or omitted tests cannot pass.
- `CLEAN_REPLAY_PASS`: authenticate the independent clean result for the same
  patch/test from rebuilt source; require fresh owned execution correlation.
- `PATCH_SCOPE_PASS`: rerun deterministic path/diff/source checks against the
  pinned authorized manifest and retained original test; no model assertion.
- `ARTIFACT_INTEGRITY_PASS`: rehash actual bounded artifacts, verify signatures,
  exact bindings, manifest membership and duplicate/substitution resistance.
- `SECURITY_GATE_PASS`: derive from the actual valid runtime assessment,
  confinement observations and policy-owned patch/security checks. Absence of a
  report or successful Python execution cannot stand in for security evidence.

Retain the complete inspectable artifacts first. Sign only after deriving the
facts with an isolated configured producer key. Use the database clock and
expected run version after evidence retention; an envelope for the previous
checkpoint version cannot authorize the new checkpoint. Submit it through
`VerificationJournal.accept`, which revalidates inside its transaction.

**Tests:** real-shaped synthetic receipts for pass and observed-failure cases;
missing/duplicate gate, changed source/test/patch, swapped phase configuration,
reused operation, omitted test, stale signature, altered artifact, key substitution,
revoked consent and crash/idempotent verdict delivery. Include genuine negative
tests that fail before implementation. Do not lower coverage or skip failures.

**Done:** actual evidence is converted into seven policy-owned gate records and
the existing durable verifier produces VERIFIED or an honest rejection.

## 13. Stage 8 — Connect and prove the workbench

Use existing private run, source-manifest, patch, evidence and verification APIs
and the BFF's explicit allowlist. Inspect `apps/web/AGENTS.md` and the installed
framework docs before touching UI code.

The run must show source commit, retained patch digest, actual baseline and replay
outcomes, seven named gates, bounded artifact previews/downloads, model/Tavily
provenance and limitations. Distinguish PENDING, unavailable evidence and FAIL.
Each displayed outcome must come from the current private API-backed run.

Prove refresh/restart, reconnect, wrong-owner denial and tamper rejection with
the retained run. Existing missing/rejected synthetic UI tests are useful
regression tests, but they are not the live M3 acceptance screenshot.

**M3 exit:** all source/execution/receipt/gate/UI requirements have real retained
evidence. An infrastructure import failure is INCONCLUSIVE; it is not a rejected
repair. For M4 continuation, obtain one actual VERIFIED repair with seven PASSes.

## 14. Stage 9 — Complete M4 authenticated review and restricted publication

### Existing code to validate rather than rewrite

`services/auth/approval.py` has session review routes;
`services/auth/installation.py` mints a reduced installation credential;
`services/auth/publication.py` connects authenticated permission and durable
approval to the publisher. `services/publication/github.py` and its journal
implement exact Git objects and branch/PR recovery. See R12-R15.

### Required live acceptance

1. Verify the configured App/key/installation matches the authorized test repo
   with read-only identity/access checks. PEM syntax alone is insufficient.
2. Produce the review from the accepted M3 evidence. Display and hash the exact
   diff, source commit, verification identity and target branch.
3. The authenticated human approves that exact binding through the existing
   session/CSRF path. Broad permission to work autonomously is not a fabricated
   click, a browser-supplied role or a replacement for this runtime invariant.
   Prepare everything up to this concrete review before asking for that action.
4. Request a short-lived token for the one selected repository with only the
   required contents/pull-request permissions. Validate actual returned scope,
   expiry and origin. Keep the token in the privileged service.
5. Recheck current membership, consent, approval TTL/nonce and exact patch/source/
   verification/base immediately before writes. Changed target or patch requires
   current evidence/review; do not silently rebase or force-push.
6. Create one deterministic branch and one draft PR. Retain actual URL, expected
   Git commit/tree and durable publication identity. No merge or automatic deploy.
7. Resume after lost responses through exact owned branch/PR discovery. Prove
   that a duplicate request returns the same PR and creates no second identity.
8. Test expired/rejected approval, permission loss, altered diff, conflicting
   branch, existing closed PR and uncertain mint/write boundaries.

If the actual human is unavailable at step 3, that is a real M4 authorization
boundary; keep a reviewable VERIFIED result ready rather than inventing approval.
Do not enable publication merely to test whether credentials are present.

**Done:** a real authenticated approval and one approval-bound draft PR with
persisted exactly-one identity and admitted restart discovery evidence.

## 15. Stage 10 — Complete hidden evaluation and rejection evidence

The repository currently contains the checkout fixture/candidate. The proposed
ETL/concurrency fixtures and holdout protocol in evaluation.md are not established
merely by being described there. Inventory actual files before assigning status.

1. Implement any remaining small first-party named fixtures needed by the M4
   acceptance wording, or record incomplete cases explicitly. Keep one real
   repair as the main product story.
2. Keep hidden oracle paths and answers unavailable to triage, patch, research
   and reusable memory. Run the oracle in a separate controlled remote test step
   after a candidate is fixed; it must not become training feedback in that run.
3. Use seeded small variations and a clear case list. The existing evaluation
   document proposes 10-15 variants; do not invent results for unrun cases or
   silently present a single fixture as general success.
4. Record attempted, valid reproduction, VERIFIED, oracle-correct, rejected,
   inconclusive and false-verified counts separately, with numerator/denominator.
5. Include an intentionally rejected candidate and inspectable failing evidence.
   Never weaken the reproduction or hide a failed case to improve a rate.
6. Record returned model usage, actual execution timing and unknown billing.
   Do not estimate a measured zero cost when a provider omits billing data.

**Done:** reproducible case/result data and an honest benchmark report meeting
milestones.md. Do not expose oracle test contents in the public worker context.

## 16. Stage 11 — Deployment blockers beyond M3/M4

Deployment is also M5 scope. It does not follow automatically from local M3 tests.
Current inspected gaps include:

- `apps/web/lib/session-bridge.ts` only accepts loopback HTTP hosts, a loopback
  backend URL and `rf_dev_session`. Public HTTPS requests will be denied.
- `services/auth/local.py` constructs development settings; although
  `GitHubAuthSettings` models a production HTTPS mode, the current local entry
  point is not a complete production deployment factory.
- No `infra/` or `.github/` directory was found in this checkout during the audit.
  Verify again; the architecture's proposed infrastructure is not deployment code.

Implement an explicit production configuration that preserves the local mode:

1. Exact configured HTTPS public origins and correct OAuth callback allowlisting.
2. Production session-cookie handling and CSRF/origin checks through the BFF;
   no wildcard origin, shared operator bearer or untrusted forwarded-host shortcut.
3. A documented TLS/reverse-proxy topology and trusted proxy configuration.
4. Separate auth/API/worker/migration roles; worker has no App/vault credentials.
5. Apply validated additive migrations through the migration role, with backup
   and rollback considerations. Grant only the necessary table operations.
6. Start separate web/API/auth/worker processes with bounded readiness checks,
   cancellation and background lease heartbeats; no guest workload on API host.
7. Configure private artifact access, retention, bounded storage and safe logs.
8. Run a production build, deployed login/repo/repair/evidence/review smoke and
   negative origin/owner/CSRF checks against the actual HTTPS deployment.

Use an existing suitable deployment target if available; do not introduce a large
platform migration to satisfy the deadline. Provisioning new paid infrastructure
must have applicable user authorization and an explicit configuration/cost scope.
Provider availability and exact human review remain dependencies; a public page
with synthetic data cannot be called a production-ready repair deployment.

## 17. Quality checks and reproducible commands

From the repository root, using the checked-in environment and lockfile:

```powershell
git status --short
git rev-parse HEAD
uv run --no-env-file ruff check packages services scripts tests migrations
uv run --no-env-file ruff format --check packages services scripts tests migrations
uv run --no-env-file mypy
uv run --no-env-file pytest -q tests/unit tests/contract
uv run --no-env-file python -m scripts.test_postgres --evidence-name m3-m4-terra-postgres.xml
```

The PostgreSQL wrapper prompts securely and creates/drops only disposable random
test resources. It is not an application migration command. Do not embed the
administrator password or bypass the wrapper's cleanup. Add a bounded focused
selection facility if needed; never point test fixtures at the application DB.
The full database suite can take several minutes; use focused tests after each
behavioral change and run the full suite before the readiness claim.

From `apps/web`, read its local instructions and run:

```powershell
npm run lint
npm run typecheck
npm run build
npm test
```

The standard browser configuration starts a real local server and does not reuse
an existing one. Avoid port conflicts; inspect the repository's auth-browser
configuration and `scripts.test_web_acceptance` for its separate bootstrap.
An optional skipped real-API smoke is not passing real-API acceptance. Add the
actual private run evidence check and retain the browser result.

Use a separately admitted disposable bootstrap for real API/browser integration:

```powershell
uv run --no-env-file python -m scripts.test_postgres --web --evidence-name m3-m4-terra-web.xml
```

Inspect the wrapper's current output handling before reporting the evidence
filename; the web child has its own browser reporter. Reuse the configured
secret/dependency scanning tools from prior scripts/instructions, record exact
commands and findings, and never suppress a check solely to obtain green output.

Focused files for the next baseline slice:

```powershell
uv run --no-env-file pytest -q tests/unit/test_baseline_provider.py tests/contract/test_confined_producer.py
uv run --no-env-file mypy services/persistence/baseline_producer.py services/runner/confined_baseline_provider.py services/orchestrator/confined_baseline.py services/orchestrator/produced_baseline_delivery.py
```

Do not execute arbitrary fixture/repository tests directly on the host. The
commands above exercise trusted ReplayForge tests; the actual supplied code runs
only in the designated remote workload boundary.

## 18. Expected final evidence bundle

Retain private, content-addressed objects and a safe summary containing:

- Build base/implementation commit, dirty-state note, policy version and trace ID.
- Authorized repo, immutable source commit, manifest paths and original hashes.
- Original reproduction artifact, intended failure and declared suite scope.
- Base OCI/platform proof, dependency/prepared snapshot identity, configuration
  set and per-phase exact configuration refs, qualified assessment and key IDs.
- Baseline/candidate/clean execution and provider operation IDs, measurement,
  report hashes, actual exit/timing and three trusted signed receipts.
- Exact admitted diff/patch hash, unchanged test identity and seven gate records.
- Signed gate envelope, verified manifest, persisted verdict and current run ref.
- Actual API/browser evidence of the corresponding private workbench run.
- Authenticated exact human decision, reduced-token scope metadata, real draft
  PR URL/commit and idempotent discovery result for M4.
- Hidden evaluation rows and denominators, actual costs/usage where returned,
  failure cases, deployment checks and remaining limitations.

Do not include secret values, raw credential-bearing logs, private PEMs, hidden
reasoning or hidden oracle answers in public artifacts.

## 19. Copyable development prompts: Terra and Luna

Use [the routing plan](m3-m4-model-routing.md) for full prompts A/B/C and the
[active handoff](m3-m4-active-handoff.md) for current scope. Start with Luna L1
now that a concrete READY_LUNA packet is saved; switch
back for integration/security review, unresolved contracts or actual acceptance.

### Terra kickoff or return

```text
Read AGENTS.md, Architecture.md, instructions.md, milestones.md, todo.md,
docs/m3-m4-terra-completion-plan.md, docs/m3-m4-model-routing.md and
docs/m3-m4-active-handoff.md in C:\Users\dhanu\Downloads\ReplayForge.
Execute current Terra packet T2. T1's initial baseline slice and Luna L1
adversarial tests are complete; inspect evidence in the active handoff. Compose
authorized source materialization with the admitted baseline worker, then
diagnose runtime provenance before any new live attempt. Preserve uncommitted
work and sticky operation guards. Report NEXT_MODEL after a tested bounded slice.
Do not weaken runtime, receipt, gate or approval requirements to meet a deadline.
```

### Luna kickoff or return

```text
Read AGENTS.md, todo.md, docs/m3-m4-model-routing.md,
docs/m3-m4-active-handoff.md and the relevant technical completion-plan stage.
Execute only the READY_LUNA packet under its stable contracts. Preserve the
current tree/guards, implement its bounded tests/UI/report/documentation work,
run applicable checks and record actual evidence. Finish independent work in
the packet without waiting for another continue. If an interface, trust,
concurrency or security decision is unresolved, save the smallest reproduction
and a READY_TERRA handoff rather than guessing a new contract. Update the handoff
and tracker, and report NEXT_MODEL. Do not change the app's Nemotron model or
claim M3/M4 acceptance from synthetic results.
```

The technical requirements in Stages 0-11 apply equally to both models. Coding
model choice does not supply runtime human approval or establish evidence truth.

## 20. Today's decision rule

Spend effort on the missing vertical journey, gate producer, deployment mode and
acceptance, not repeated successful smoke calls. If qualified runtime import or
the required assessment remains unavailable, report that exact remaining live
dependency alongside completed local work. If human review is pending, present
the exact verified patch for review. These are concrete dependencies; do not
replace them with invented success or claim full production readiness from this
handoff document.
