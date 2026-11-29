# ReplayForge — Final M3 Completion Prompt (Codex Desktop App)

Use **GPT-6 Luna / Medium reasoning** in the existing ReplayForge workspace:

`C:\Users\dhanu\Downloads\ReplayForge`

## Role and objective

Act as the lead reliability, Python infrastructure, and AI security engineer. Complete **M3** for the real checkout repair fixture, preserving the existing architecture and proof standard. Do not stop at writing a plan: implement, test, and advance as far as safely permitted, then stop at any explicit human authorization boundary.

Checkout fixture (separate from the ReplayForge application):
- Local: `C:\Users\dhanu\Downloads\replayforge_checkout_poc`
- GitHub: https://github.com/Idk507/replayforge_checkout_poc
- Candidate original buggy commit (verify it is still the intended immutable baseline): `0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`

## Known accepted work — don't repeat

- Existing Nebius Python 3.12 slim image UUID: `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`.
- Prior live diagnostic executed Python 3.12.13 but found no pytest.
- Five locked pytest wheels are already present and SHA256-verified in `artifacts/nebius-pytest-wheelhouse/`; use `docs/evidence/nebius-pytest-wheelhouse.json`.
- `services/runner/image_preparation.py` implements offline file transfer, journaled retained REST preparation with network disabled, and GET-only recovery. Do not rewrite it.
- Preparation-focused mocked tests: **23 passed**.
- Disposable PostgreSQL image-import journal tests: **10 passed, 0 skipped**, via the `scripts.test_postgres --pytest-target` harness; the intended application database was untouched.
- Targeted Ruff and mypy passed.
- No preparation upload or retained remote image creation has happened as of the latest report.

Read `docs/evidence/nebius-pytest-preparation.md` and relevant current implementation, plus the minimum security/verification contracts required. Avoid rescanning large historical docs, full test suites, or rebuilding the design.

## Stage 0 — preflight and credential safety

1. Check git status and preserve all user changes. Check the existing journal and remote operation records for later additions since the last report before proposing any new operation.
2. **The previous Nebius API key was exposed. Require the operator to confirm its revocation/rotation in Nebius and that the replacement is configured. Never print, hash into public logs, transmit to the guest, or ask the user to paste the replacement key.** Only nonsecret identifier and rotation time may be recorded.
3. Validate the fixed image UUID, project binding, five wheel digests, file input paths, installer digest, network disabled, empty guest environment, `preserve_env=false`, `shell=false`, and retained `disposable=false` plan. Use current docs/API schema; inspect the actual request serializer, not only a narrative document.
4. Check that the 10 disposable PostgreSQL integration cases remain accepted. Do not rerun them needlessly unless code affecting the journal changes.
5. **Potential installer issue to test locally before live execution:** `pip install --target <sysconfig purelib>` may not be the intended pip mode for writing system site-packages, and `--target` can create a sublayout with scripts that differs from assumptions. Confirm importability from the final saved image under `python -I` via offline/local compatibility tests; use a fixed, reviewed installer change if needed.

## Stage 1 — exact live preparation approval gate

Prepare a concise human-readable proposal for **five artifact uploads and one retained Nebius setup spawn** using the already approved image UUID, five wheel hashes, exact effective JSON payload (redacted), journal ID/plan digest, potential charges (unknown unless official price confirms), execution timeout, and cleanup/retention limitations. Do not infer that the prior blanket master prompt authorizes paid operations.

**STOP until explicit fresh user approval** of this live preparation and confirmed key rotation. Never submit the five POST uploads or retained spawn without approval. When approval is granted, perform only the authorized actions once using the existing append-only durable journal; record file UUID/digest matches, spawn operation UUID before polling, terminal state, and exact returned derived image UUID. If any request is uncertain, do not resubmit; reconcile only documented safe GET paths. Never mask failures as success.

## Stage 2 — independent derived-image diagnostic

After a successful retained image and separately approved potentially billable smoke operation, use a new disposable execution against the **derived** immutable UUID (not the base). Verify exact Python version, `import pytest`, `python -I -m pytest --version`, fixed assertion, uid/gid 1000, no inherited credentials, no exposed Docker socket, restricted networking, timeout/output bounds, and terminality. Capture sanitized operation records. If pytest is still missing, isolate whether package paths, installation result, saved filesystem, or Python isolated mode caused it; repair the narrowly scoped installer after the relevant authorization. Passing this step means `DEPENDENCIES_READY`, not `QUALIFIED`.

## Stage 3 — runtime provenance and confinement

Inspect the current `PreparedNebiusBackend`, `ConfinedMeasuredBackend`, `CapabilityVerifier`, collector/trust roots and relevant acceptance contracts. Establish source-to-derived image lineage (base UUID, wheel digests, installer digest, retained operation UUID, derived UUID), provider scope, exact execution configuration, enforced non-root fixture execution, disabled network, resource/cgroup/seccomp/no-new-privs/FS/PID limits, output/artifact integrity, cleanup/retention, and receipt-signature custody. Independently validate or obtain authorized evidence for mandatory controls. Do **not** invent OCI digests for preexisting provider images or treat unsigned smoke output as a signed assessment. Where provider controls are unobservable, mark qualification `BLOCKED` and specify the smallest acceptable escalation/alternative. Do not disable gates.

## Stage 4 — genuine checkout baseline / candidate / clean replay

Only when runtime qualification, repo authorization/consent, and necessary remote-execution approval are present:

1. Verify the exact buggy commit exists on the authorized GitHub repo and is unchanged. Bind owner, installation, repo, commit, and `checkout/` source-root consent, with durable records.
2. Acquire only admitted checkout files, preserve manifest/source hashes, and run the **original failing pytest regression** in the qualified remote runtime. Retain the real failure, not a fabricated red result.
3. Invoke the configured real NVIDIA Nemotron via Nebius Token Factory to generate the smallest repair. Validate and bind patch digest and paths; do not modify/disable the regression test to create a pass.
4. Materialize and run the patched candidate in its own admitted execution. Then materialize the authorized original source plus exact patch anew and run a separate clean replay. Preserve per-phase config, image, operation, execution, artifact and test-result identity.
5. Collect independently trusted receipts, evidence hashes and timestamps. Never run unknown checkout code on the Windows host.
6. Show the persisted workflow and evidence in the existing workbench.

Do not create a GitHub PR, merge, or deploy; M4 remains a separate human-approved step.

## Stage 5 — deterministic seven-gate acceptance

Run the existing seven-gate producer against actual durable journals and immutable artifact bytes, not model-generated claims. Verify exact phase-specific configuration bindings, source SHA, patch digest, runtime qualification, collector identity and signatures, baseline failure, candidate pass, clean replay pass, evidence integrity, expiry, and current consent. Add focused negative tests for swapped phase bindings, altered artifact hashes, missing or expired signatures, missing receipts, and synthetic/mock evidence wrongly presented as live. Only emit `VERIFIED` when **all seven mandatory gates** pass. Otherwise record specific `BLOCKED`, `INCONCLUSIVE`, or `NOT_VERIFIED` with per-gate reasons.

## Engineering discipline and reporting

- Windows-native development; do not assume Docker Desktop exists or bypass any organizational restrictions. Use the existing remote Nebius runtime.
- Make minimal changes; reuse current adapters, journals and verifier; avoid sweeping refactors, new infrastructures, or a full-suite run unless a scoped failure justifies it.
- No remote writes, payment-bearing operations, new resources, or credential changes without explicitly scoped user approval.
- For every remote operation, preserve exactly-once **submission intent**, the observed provider operation identity, bounded polling, and safe recovery. Do not claim transport-level exactly-once execution if API idempotency is unproven.
- Keep a single up-to-date report: `docs/evidence/m3-checkout-end-to-end-acceptance.md`. For each stage record: `COMPLETE` / `BLOCKED` / `NOT_RUN`, real commands/test counts, source/image/operation IDs, artifact hashes, trust findings, remaining blockers, and next smallest authorized action.
- Update `todo.md` only for genuinely accepted work. Do not treat local mocked tests as provider or security acceptance evidence.

**Start now:** inspect only the current preparation report, repository changes and relevant installer/journal contracts; perform safe offline preflight and the targeted pip/isolated-mode check. Then prepare the exact approval-ready live request and stop at that boundary if permission has not yet been explicitly granted.
