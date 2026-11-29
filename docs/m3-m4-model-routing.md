# ReplayForge: Terra and Luna development plan

Updated 27 October 2026. M3/M4 remain open. This is a sequential development
workflow; it does not add model routing to the ReplayForge application.

Read the [technical completion plan](m3-m4-terra-completion-plan.md) for detailed
stages, architecture, provider references and acceptance requirements. Read the
[active handoff](m3-m4-active-handoff.md) for the current packet and actual evidence.
Use this document to choose the coding assistant and preserve progress at switches.

## 1. Which model to use now

**Next: GPT-6.1 Terra for T2**, High reasoning if available. Luna L1 completed
bounded regression coverage against the tested T1 contract; see the active handoff
for exact evidence. T1 is not a live M3 completion, and source/launcher integration
still needs Terra. These are project packet assignments, not claims about model
quality or speed. Use the model settings actually available in your client.

### What the official guidance does and does not establish

[OpenAI's model-selection guide](https://developers.openai.com/api/docs/guides/model-selection)
describes Luna as efficient for scoped tasks and Terra as useful for scoped code
fixes, writing and visual/computer work. It does not establish Terra as the
strongest model for complex backend engineering. The allocation below is our
project-specific operating recommendation within your chosen pair, not a
benchmark claim. Keep Terra's integration work bounded and judge both models
by the same executable checks.

[Codex/Work model guidance](https://learn.chatgpt.com/docs/models) says model and
reasoning choices can change with the work and client availability. Use the
models actually offered in your picker. The requested models are GPT-6.1 Terra
(`gpt-6.1-terra`) and GPT-6 Luna (`gpt-6-luna`), not an assumed GPT-6.1 Luna.

Model pages document supported reasoning settings for
[Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) and
[Luna](https://developers.openai.com/api/docs/models/gpt-6-luna); your desktop
plan/client may expose a different subset. Do not treat API pricing as a promise
about desktop quota consumption or savings for this repository.

## 2. Role split

**Terra: integration owner and final reviewer within this two-model workflow.**

- Resolve cross-module contracts, source/image/configuration identity and
  durable submission/recovery semantics.
- Implement/review concurrency, lease fencing, signature validation, capability
  assessment and gate-production changes.
- Own provider-error diagnosis and the necessity/bounds of real cloud attempts.
- Own approval/token/publication and production-origin/cookie design changes.
- Review live M3 evidence, M4 publication evidence and deployed behavior.
- Use visual reasoning for final rendered workbench and approval UX inspection.

**Luna: bounded implementer and verification worker under a stable contract.**

- Add focused regression cases, small fixtures and test helpers with explicit
  expected outcomes; run the applicable local test selection.
- Implement narrow UI states, artifact formatting, report/export presentation
  and documentation after the API/data contract is established.
- Build evaluation reporting/seeded fixture mechanics under the agreed oracle
  isolation protocol; do not invent outcomes or expose answers to runtime agents.
- Fix a demonstrated local defect confined to the packet's named files without
  changing policy, identities or public interface semantics.
- Prepare exact reproduction commands and evidence summaries for Terra review.

This split organizes work; it does not create new permissions or lower standards.
Both models retain the existing user authorization and AGENTS.md invariants.
A small authentication/signature change still belongs with Terra by default
because risk matters more than line count. A large mechanical test/report change
can belong with Luna if its contract and expected results are clear.

ReplayForge's runtime triage/patch model remains the configured Nemotron model.
Changing the Codex development model must not change `NEBIUS_MODEL_PRIMARY`,
provider keys, execution policy or model budgets inside the application.

## 3. Ordered work packets and switch checkpoints

Use one active writer in this workspace. The packets refer to Stage numbers in
the technical completion plan; those numbers are separate from packet IDs.

### T1 — Terra: finish the baseline integration boundary

Technical plan Stages 0-2, starting with Stage 1. Initial contract slice tested;
full source/launcher integration remains open for Terra.

Files to inspect first:
`services/orchestrator/confined_baseline.py`,
`services/runner/confined_baseline_provider.py`,
`services/orchestrator/produced_baseline_delivery.py`,
`services/persistence/baseline_producer.py`, `services/persistence/reproduction.py`,
`services/persistence/store.py`, and related baseline tests.

Deliver retained-reproduction validation, an admitted bounded driver with safe
lease maintenance, precise pending/unknown semantics, signed producer-to-reducer
delivery and recovery. Define exact function/type boundaries and failure codes.
Connect the original-source materialization handoff as a tested vertical slice;
do not fabricate a real workspace when provider/runtime trust is missing.

**Switch to L1 when:** initial contracts and representative local tests pass,
no identity/policy decision is deferred to Luna, and the handoff names bounded
remaining tests. This checkpoint was met on 27 October; L1 is now complete.

### L1 — Luna: exercise the agreed baseline contract

L1 completed 27 October. Added tests for cooperative stop during a known pending
operation, heartbeat loss during in-flight work, and expired/revoked-consent
reproduction rejection. Existing tests supplied dispatch cancel/version fences,
producer lease/expiry/tamper/consent checks, receipt owner/tamper/expiry/signature
checks, and duplicate/crash recovery. Disposable-PostgreSQL acceptance: 36
baseline worker/preparation/delivery cases plus 14 baseline-dispatch cases; unit
driver/inspection: 27 passed. See `docs/m3-m4-active-handoff.md` and
`docs/evidence/m3-l1-*`. No contract change or live call was made.

**Next: T2, Terra.** Compose source materialization and worker launcher, then
diagnose runtime provenance. M3 remains open; L1's tests are synthetic.

### T2 — Terra: source/runtime qualification and replay composition

Technical plan Stages 2-6. Diagnose the retained image-import failure before any
new live admission. Finish trusted source/materialization and execution mapping,
assessor/collector configuration, actual baseline/patch handoff and independently
rebuilt candidate/clean inputs. Keep unknown-operation guards and all 22 controls.

**Switch to L2 when:** replay/action/evidence APIs and fixtures are stable enough
for bounded negative coverage. A provider dependency may remain open, but label
it precisely and assign useful local work; do not invent live acceptance.

### L2 — Luna: replay regression and fixture/report mechanics

Cover exact original-versus-patched identities, unchanged test bytes, separate
operations, wrong-phase/configuration/report rejection and restoration under
the fixed interfaces. Prepare a small reproducible fixture manifest/report.
Do not change runtime admission or turn test-origin evidence into real evidence.

**Switch to T3 when:** replay coverage passes or exposes a reproducible integration
defect. Supply exact paths, command, outcome and immutable evidence references.

### T3 — Terra: seven-gate producer and evidence contract

Technical plan Stage 7. Build the missing deterministic producer from trusted
journals and actual retained bytes. Resolve the per-phase configuration-set
contract, signed manifest bindings, existing-suite declaration, freshness and
exactly-once verdict retention. Test a pass and an observed failure using clearly
synthetic authority before real acceptance.

**Switch to L3 when:** all seven gate derivations and artifact/API schemas are
implemented and tested, and a precise UI/report packet can consume them without
making trust or verdict decisions.

### L3 — Luna: workbench states and evaluation/report preparation

Technical plan Stage 8 and bounded preparation from Stage 10. Implement the
agreed gate/result/artifact presentation and seeded report mechanics. Preserve
missing/failed/pending distinctions, private ownership and artifact hashes.
Follow `apps/web/AGENTS.md` before UI edits. Local synthetic UI tests stay labeled.

**Switch to T4 when:** API/UI contract tests pass and the relevant page is ready
for real data. A hidden-oracle protocol change or real workflow rejection returns
to Terra rather than being solved with hardcoded display data.

### T4 — Terra: real M3 acceptance and M4 security integration

Technical plan Stages 4-9 as needed. Run one necessary small real journey only
after actual runtime qualification. Inspect the three receipts, seven derived
gates, durable verdict and real private workbench. Finish the current session/
approval/restricted-token/publisher integration; do not start a new auth system.

Prepare the exact verified patch/source/target review. Human approval through
the authenticated application remains required before publication, regardless
of which development model is selected. Broad development authorization does
not authorize the model to impersonate the approving human.

**Switch to L4 when:** M3 evidence is genuinely accepted, M4's sensitive contracts
are stable, and there is bounded reporting/coverage/packaging work. If provider
or human approval is pending, L4 may do independent local work while that exact
dependency is recorded; M3/M4 status must remain accurate.

### L4 — Luna: evaluation execution support and packaging

Technical plan Stage 10 and the bounded non-security parts of Stage 11. Run
approved local checks, implement agreed evaluation transformations/reports,
document failure cases, repair clear presentation bugs, prepare README/demo
instructions and check links. Never label unrun cases passed or expose oracle
answers to runtime model context. Live calls still require necessity and the
existing applicable authorization.

**Switch to T5 when:** artifacts and reports are ready, or any unresolved issue
affects privileges, public origins, signature/trust, replay identities or deployment.

### T5 — Terra: final M4/deployment acceptance

Complete actual exact-human-approved PR/recovery acceptance, review hidden
evaluation, validate production HTTPS/BFF/session/proxy boundaries and inspect
deployed behavior. Run the required regression/build/security/browser checks
for changed scope. Verify real links and limitations; only then change milestone
status based on retained evidence.

**Finish when:** the current milestone/deployment acceptance is actually met,
or a precise external dependency or exact human decision is the remaining limit.
Neither model may mark it complete because a deadline arrived.

## 4. When to switch immediately

**Luna -> Terra:**

- The correct behavior is unclear or requires a new interface/schema/policy.
- A failure involves concurrency, replay identity, signature/key custody,
  privilege, public origin/session handling or uncertain external writes.
- Two distinct, evidence-driven fixes fail for the same unresolved root cause.
  Save the smallest reproduction; do not loop through speculative edits.
- A live import/run/PR outcome is unknown, or a mandatory control cannot be proven.
- The packet expands into a cross-module redesign or a milestone acceptance claim.

**Terra -> Luna:**

- A bounded task has clear inputs, expected behavior, allowed files and checks.
- Dependencies and contracts are implemented; no architectural ambiguity remains
  in the delegated packet.
- Remaining work is regression coverage, stable-contract UI/report implementation,
  mechanical fixture work or documentation based on retained facts.

Do not switch because a tool is slow or every five minutes. A feature boundary
and a saved handoff are the switch point. Stay on the current model for all
independent work inside its active packet.

## 5. What happens before every switch

Update [the active handoff](m3-m4-active-handoff.md), `todo.md` and the
implementation log using actual observations. Include:

1. Current packet, status (`IN_PROGRESS`, `READY_LUNA`, `READY_TERRA`,
   `EXTERNAL_BLOCKER` or `COMPLETE_PACKET`) and next packet/model.
2. Base commit plus uncommitted changed paths; preserve unrelated work.
3. Implemented contract/type names and decisions the next model should reuse.
4. Exact test commands, exit codes and evidence paths; distinguish local/mock/live.
5. Remaining failure reproduction, provider operation IDs/guard paths and expiry.
6. The next allowed file scope, required negative checks and done condition.
7. A short `NEXT_MODEL: ...` explanation in the final report.

No credentials, raw report dumps or hidden reasoning belong in the handoff.
Do not reset checkpoint/evidence time when switching models. If files changed
since the handoff, inspect the diff and adjust the packet before editing.

Switch through the available model picker in the same chat/workspace where
possible, then send the appropriate prompt below. This document does not switch
the model automatically. Separate chats must read the handoff; they must not
concurrently edit the same checkout/modules. No parallel agents are started by
this plan.

## 6. Prompt A — start or resume Terra

```text
Work in C:\Users\dhanu\Downloads\ReplayForge using the currently selected
GPT-6.1 Terra. Read AGENTS.md, Architecture.md, instructions.md, milestones.md,
todo.md, docs/m3-m4-terra-completion-plan.md, docs/m3-m4-model-routing.md and
docs/m3-m4-active-handoff.md. Preserve existing uncommitted work and all guards.

Execute the current Terra packet in the active handoff. If this is the first
run, execute T1: finish retained-reproduction validation, the bounded baseline
driver/lease heartbeat and durable produced-baseline delivery/recovery around
the new existing controller. Inspect the four passing local cases before adding
code; do not rebuild those modules or repeat old diagnostics without new evidence.

Implement and test the smallest complete vertical path using existing journals
and reducers. Own decisions about interfaces, trust, concurrency and exact
identities. Keep runtime/gate/approval requirements intact. Use small fixtures;
make paid calls only when necessary and already authorized. Do not change the
application's configured Nemotron model when switching development models.

Continue through independently testable work inside this packet. Before a
Luna handoff, stabilize the interfaces, pass the relevant checks and write one
bounded next packet with named files, required negative tests and a clear done
condition. Update the active handoff, todo and implementation log with actual
commands/results and remaining facts. Report NEXT_MODEL: Luna only when its
packet is ready; otherwise continue the Terra packet or identify the real
external/human-approval boundary. No synthetic M3/M4 completion claims.
```

## 7. Prompt B — start or resume Luna

```text
Work in C:\Users\dhanu\Downloads\ReplayForge using the currently selected
GPT-6 Luna. Read AGENTS.md, the current-focus block of todo.md,
docs/m3-m4-model-routing.md, docs/m3-m4-active-handoff.md and the relevant stage
of docs/m3-m4-terra-completion-plan.md. Preserve the dirty tree and all guards.

Execute the READY_LUNA packet in the active handoff under its stable contracts.
Use its named file scope, expected outcomes, negative cases and done condition.
Inspect actual code and tests first. Implement, reproduce failures, run relevant
local checks and retain real evidence. Fix clear bounded defects within the
contract; do not stop after a plan or ask for another continue inside the packet.

Do not invent an interface, weaken a test, redefine a gate, renew evidence time,
repeat an uncertain request or fabricate provider/human authority to pass a test.
The same authorizations and security invariants apply on either model. Do not
change ReplayForge's configured Nemotron model. Use small fixtures and avoid
unnecessary paid calls.

If no READY_LUNA packet exists, or a trust/concurrency/contract change is needed,
do useful read-only diagnosis and write a precise READY_TERRA handoff with the
smallest failing reproduction; do not guess a new architecture. Otherwise finish
the packet, record commands/exits/evidence and changed paths, and update the
active handoff, todo and implementation log. Report NEXT_MODEL: Terra for the
review/next integration checkpoint. Passing local tests alone do not close M3/M4.
```

## 8. Prompt C — prepare a handoff before a manual switch

```text
Finish the current independently testable slice and save a model-switch handoff
in docs/m3-m4-active-handoff.md. Record current packet/status, exact changed files,
implemented contracts, actual commands and exit codes, evidence paths, unresolved
failures, current operation/guard references and the next bounded packet with
allowed file scope and done condition. Preserve all work and evidence timestamps.
Update todo.md and docs/implementation-log.md. Report NEXT_MODEL: Terra or Luna
with one reason. Do not mark a milestone complete or start new cloud operations
merely to prepare this handoff.
```

## 9. Practical rule for the deadline

Use Terra to decide and connect, Luna to implement/test/report well-defined
pieces, then Terra to review sensitive integration and actual acceptance.
Keep the four main checkpoints: baseline/replay, seven gates/UI, approval/PR,
deployment. Do not create an approval ceremony or a model switch for every edit.
If the preferred pair repeatedly fails a defined task, record the reproduction
and capability limit; selecting a model is not evidence that the task is solved.
