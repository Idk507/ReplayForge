# Checkout POC: remaining work while Nebius responds

**Status:** 27 October 2026. The user reports that the Nebius support email has been sent. The provider reply and image import remain pending. This file lists the other unfinished work and its dependencies.

## Already working

- The user authenticated as `Idk507` and connected `Idk507/replayforge_checkout_poc` at commit `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`, with explicit execution and `checkout/` consent.
- Investigation `816556c3-4ed0-4c28-aa1b-2a00e4dd6031` acquired `checkout/payments.py` through the authenticated GitHub broker and reached `TRIAGING`. Its retained manifest and source hashes are recorded in [the recovery evidence](evidence/checkout-poc-recovery.md).
- A path selector bug that skipped a file name followed by a sentence-ending period was fixed; 13 focused tests passed. The original investigation's manifest remains unchanged.
- The API and workbench have run on loopback. Disposable PostgreSQL migration and integration checks passed; they do not prove the intended application's migration revision or a live repair.

## Work that can proceed now

### 1. Acquire the unchanged checkout test — complete

**Result:** The original investigation's manifest was preserved. Separate consented run `711722c0-26b3-4684-b276-4a35325cc777` collected both approved files at the exact commit. Its remote-service source manifest digest is `b5161c5d7e2de503ec5d12f6274bba9339e9504205e963cd45797e73ce2bcd59`. The test is 1,633 bytes, Git blob `efbfb597e9816b031a549dac4a2f90294094837a`, SHA256 `44fb9260355015fdebc1ba57936e776459adfa85416e69daad871316761beeed`; identity matched the local pinned Git blob. The test was not executed. The context artifact records `CONTEXT_BUDGET` and omits its body.

**Next action:** Use the existing bounded context/materialization design if triage needs the test body. The source manifest remains the provenance record; preserve the unchanged test for reproduction.

### 2. Finish the deterministic seven-gate producer

**Gap:** Gate contracts, evidence storage and consumption exist, but a complete production producer that derives all seven gate results from the same durable execution and artifact set is still missing.

**Next action:** Use the existing journals and immutable artifacts to bind source commit, reproduction, patch digest, baseline/candidate/clean executions, operation IDs, images, per-phase configuration and trusted receipts. Resolve the current single `configuration_ref` versus multiple phase configurations with a versioned representation or equivalent contract that binds each phase exactly.

**Verification:** Use synthetic evidence in focused positive and negative tests; reject missing or expired receipts, invalid signatures, test-origin evidence in production, changed bytes, wrong hashes, swapped phases and mismatched configurations. Use disposable PostgreSQL if persistent schema changes are necessary. Synthetic tests cannot count as real gate acceptance.

**Done when:** All seven results are deterministically derived and persisted from valid real evidence; incomplete or invalid evidence cannot yield `VERIFIED`. Technical detail: [completion plan, Stage 7](m3-m4-terra-completion-plan.md).

### 3. Complete and exercise the workflow handoffs

**Gap:** Source collection, reproduction, baseline, patch, replay and evidence modules exist, but the complete fixture journey has not been demonstrated through their durable handoffs.

**Next action:** Complete any missing source/launcher/controller wiring using existing components. Test lease expiry, consent revocation, cancellation, budgets, restart recovery, tampering and uncertain submissions against disposable PostgreSQL and fake providers. Preserve every retained intent and operation journal.

**Done when:** A locally tested controller can progress and recover through the stages without bypassing consent, leases, budget, or one-shot operation guards. A synthetic provider result must remain labeled synthetic.

### 4. Inspect the intended database revision and authority

**Gap:** The intended database is reachable by restricted API and auth roles, but its actual Alembic revision cannot be read with those roles. A migration-owner URL is not configured; `0032` is code head and was reached in disposable tests, not proven in the intended database. The `0032` baseline producer tables were previously observed absent.

**Next action:** Obtain an authorized migration-owner connection, verify a backup exists, inspect the current revision and privileges read-only, and review pending migrations and minimal grants. The prior recovery instructions require the user's approval before changing the intended database schema. Runtime roles must remain restricted.

**Done when:** The actual revision and backup are recorded and, if migration is approved, the reviewed schema and required least-privilege grants are applied and verified. No reset, stamp, or destructive operation is implied.

### 5. Make the workbench show real persisted evidence

**Gap:** Local synthetic browser acceptance passed, and the workbench shows missing gates honestly. The connected checkout has not yet produced actual baseline, candidate, clean replay, receipts or seven gate results for the workbench to display.

**Next action:** Exercise the API and UI using persisted records from the workflow, including incomplete and rejected states; verify artifact references, test commands, source/patch identities and missing-gate explanations. Keep raw secrets and logs out of public events.

**Done when:** The workbench accurately presents the real retained evidence and limitations for the fixture. Local synthetic browser checks alone do not satisfy this live requirement.

## Work that depends on a resolved and qualified runtime

### 6. Independently qualify the runtime and receipt trust

After the image import has a supported provenance-preserving resolution, establish the exact image and prepared-workspace identity, isolation, networking and resource limits, and independently controlled collector/signing trust. Bind the assessment to the actual runtime and configuration. A successful import or a generated signing key alone does not establish those controls. See [confined runner](confined-runner.md) and [Stage 4](m3-m4-terra-completion-plan.md).

### 7. Execute and verify the actual repair

Use the existing durable workflow to capture the baseline failure at the pinned source, generate and admit a patch, execute candidate and independent clean replay, retain trusted receipts, derive all seven gates, and display the evidence. The local fixture's earlier expected failing test is useful development evidence; it is not a trusted live baseline. Do not execute repository code on the API host.

**M3 remains open** until its actual acceptance criteria and real evidence are satisfied.

## Later work and scope

- **M4:** Live human approval and publication acceptance remain incomplete and depend on an actually verified M3 result. The user has instructed that no PR be created for this POC. Any later publication requires independently authenticated human approval bound to the exact patch and source.
- **Release/deployment:** Select and review an immutable release revision, validate deployment configuration and operational controls, and complete the applicable acceptance checks before presenting a public deployment as ready. The current working tree contains uncommitted work and retained journals that must be preserved.

## Suggested order

1. Implement and test the deterministic gate producer and phase configuration binding.
2. Complete local workflow handoffs and recovery tests on disposable PostgreSQL.
3. Resolve the intended database revision and migration authority; request approval before any intended schema migration.
4. Once Nebius responds, resolve image provenance, qualify the runtime and collector, and run the actual repair journey.
5. Verify persisted evidence in the workbench. Keep M3/M4 open until their real acceptance criteria are met.

The [detailed blocker guide](checkout-poc-current-blockers.md), [recovery evidence](evidence/checkout-poc-recovery.md), and [technical completion plan](m3-m4-terra-completion-plan.md) contain the supporting details. Where older notes conflict, use the later timestamped observations above.
