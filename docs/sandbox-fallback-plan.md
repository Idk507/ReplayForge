# Sandbox execution: fallback plan (2026-11-04)

Decision from the user: do not stall on the Nebius sandbox. If a blocker persists
past its time-box, move to the next alternative. Deployment was deleted by the
user; the complete working workflow comes first, redeploy later.

## Why this exists
M3/M4 need untrusted repository code (the generated test, then the patch) to run
in a designated remote Linux sandbox, never on the API host (AGENTS.md). The
Nebius path is blocked: the pinned OCI import failed HTTP 404 after SDK URL
normalization, and the provider catalog image carries no source OCI identity
(`docs/confined-runner.md`). Catalog UUID/tag must never be substituted for a
verified OCI identity. That rule stays; only the provider may change.

## Rule: the provider is replaceable, the acceptance is not
Any provider must satisfy the same contract before it can back M2/M3 evidence:
1. Immutable environment identity recorded (image digest or equivalent measured
   hash). Unknown identity => the receipt says so; it cannot yield VERIFIED.
2. Isolation from the API host and from every other run; no ReplayForge, GitHub,
   vault or inference credentials inside the sandbox.
3. Network egress denied by default (allowlist only, e.g. a pinned wheelhouse).
4. Allowlisted command templates only, hard timeouts, forced teardown, bounded
   output; source and tests treated as data.
5. Measured, content-addressed artifacts and receipts; baseline failure on the
   original commit and clean replay in a second fresh sandbox.
6. Spend and run budgets journaled before the request (existing durable
   pre-POST intent rules apply to every provider).
Changing provider never lowers an M2/M3 exit test, and synthetic/fake adapters
stay labelled and can never produce VERIFIED.

## Ordered options
| # | Option | Isolation | Fit | Main risk |
|---|---|---|---|---|
| A | Nebius sandbox (current) | provider-managed | Already integrated (measured upload, receipts) | OCI import HTTP 404; no OCI identity |
| B | **NVIDIA OpenShell** on a remote Linux host (a Nebius VM keeps NVIDIA+Nebius) | kernel-level isolation; declarative YAML policy for filesystem, process, network, inference | Open source; policy model matches our deny-by-default needs; credentials injected rather than stored in the sandbox | Per public docs it runs a K3s cluster inside Docker, so it needs a remote Linux host we operate; GPU support is labelled experimental; created 2026-02, so maturity and API stability are unverified |
| C | Managed microVM sandbox (e.g. E2B, Firecracker) | own kernel per sandbox | Strongest boundary of the managed options per public comparisons | New vendor/account/spend; new adapter; unknown image-digest story |
| D | Managed gVisor sandbox (e.g. Modal) | user-space kernel | Fast to adopt | Weaker boundary than microVM for fully untrusted code |
| E | Self-managed Linux VM with rootless containers plus gVisor or Firecracker | we choose | Full control, identity measurable by us | Most operational work |

Recommendation: time-box A, then take B. B directly answers the isolation and
policy requirements, can be driven by a thin adapter that runs our existing fixed
extractor and measured pytest supervisor unchanged, and keeps NVIDIA technology
in the story. Use C as the second fallback if B's host setup or policy API proves
unworkable. Prefer swapping the provider over debugging the provider.

## Time-boxes (escalate, do not grind)
- A: one focused attempt to fix the OCI import (registry reference, normalization,
  public vs private registry). If still failing after that, record the evidence
  and stop. Preserve all prior attempt records.
- B: spike of one working day. Exit: on a throwaway Linux host, create a sandbox
  with a deny-all network policy, run the fixed extractor and one tiny inert
  pytest, collect an artifact, tear it down. If this fails, move to C.
- Every spike is a tiny inert probe (no source, no credentials) and is not repeated
  as routine testing.

## Work breakdown
1. `SandboxProvider` adapter boundary around the confined runner (start, upload,
   execute allowlisted template, collect, destroy) with the Nebius implementation
   and a clearly labelled fake behind it. No behaviour change for existing paths.
2. Provider conformance tests: the six contract points above, run against the
   fake locally and against each real provider when authorized.
3. OpenShell adapter spike (needs user authorization: host, spend, account).
4. Wire baseline and clean-replay through the adapter; keep unsigned observations
   unsigned until collector trust bindings exist (`docs/replay-collection.md`).
5. Update `docs/confined-runner.md` with the chosen provider and findings.

## Needs the user's authorization before any external call
A Linux host or provider account, the spend cap, and the first real repository.
Nothing here has been run against OpenShell yet; the capabilities above come from
public documentation and are unverified for our workload.

## Sources
- [NVIDIA OpenShell overview](https://docs.nvidia.com/openshell/latest/about/overview)
- [Agent sandbox providers compared (Fly.io)](https://fly.io/learn/agent-sandbox-providers/)

## Progress (2026-11-06)
- Done: provider-neutral port and labelled fake in `services/runner/provider.py`
  (`SandboxProvider`, `SandboxSpec` with no env/credential/egress field,
  allowlisted `ExecRequest`, `can_support_verified`), and the reusable contract
  suite `tests/contract/provider_conformance.py`. Observed: ruff, format, mypy
  (173 files) clean; unit+contract 1272 passed (exit 0). Commit recorded below.
- Not done: no Nebius or OpenShell adapter exists behind the port yet, and the
  existing confined runner is not yet routed through it. The fake runs nothing and
  its `TEST_TRANSPORT` origin cannot support VERIFIED. Real adapters need user
  authorization (host, account, spend).
- Triage correction: the retained repository map already reaches triage through
  the ContextBundle, and collection-to-triage with a labelled synthetic transport
  is already covered by `tests/integration/test_triage_worker.py`; no extra
  "feed the index" work was needed.

## OpenShell spike preparation (2026-11-06; user authorized the spike)
No sandbox has been created. Findings from public docs (v0.1.7) and this machine:
- Install: official `install.sh` (SHA-256 of the copy reviewed:
  04c1a437d4a4fc11930d75a336fc4f52bf0c95251e8469c306e407e203769ae7). It downloads a
  release asset, verifies a published checksum, installs a .deb with sudo and starts
  a systemd user gateway at https://127.0.0.1:17670. Pin with `OPENSHELL_VERSION`.
- Prerequisites: Docker Engine 28+ (or Podman/MicroVM/Kubernetes); Landlock ABI 3+
  (Linux 6.2+), seccomp user-notification. Windows via WSL2+Docker Desktop is listed
  **Experimental**; native Windows is not supported.
- This machine: WSL2 Ubuntu 24.04, kernel 6.6.87 with CONFIG_SECURITY_LANDLOCK and
  SECCOMP_FILTER enabled, systemd running. Blockers: Docker Desktop daemon is not
  running, and the installer needs a sudo password that only the user can enter.
  Landlock ABI level and `/sys/kernel/security/lsm` were not confirmable from here.
- Unconfirmed: SDK file upload/download, deny-all policy YAML, WSL kernel meeting
  every runtime check. A WSL spike proves feasibility only; evidence-grade runs
  still need a designated remote Linux host (AGENTS.md).

### OpenShell spike result (2026-11-06, WSL2 Ubuntu 24.04 + Docker Desktop)
Observed, inert only (`echo inert-hello`; two sandboxes `rf-spike-1/2`, both deleted,
no leftover sandboxes/containers listed afterwards):
- Install worked: `openshell 0.1.7`, gateway `https://127.0.0.1:17670`, `openshell
  status` Connected over mTLS (user ran the installer).
- **Sandbox creation failed**: phase `Error`, supervisor "Startup configuration fetch
  failed after 5 attempts: failed to connect to OpenShell server". No command ran;
  exec/egress/upload/download could not be tested.
- Cause (from `docker inspect`): the supervisor container uses `NetworkMode=host`
  with `OPENSHELL_ENDPOINT=https://127.0.0.1:17670`. Under Docker Desktop, host
  networking is the Docker VM's loopback, not the WSL distro where the gateway
  listens, so the supervisor cannot reach the gateway. This matches the docs' label
  of WSL2+Docker Desktop as experimental. Not fixed by changing configuration.
- CLI surface confirmed by `--help`: `sandbox create/exec/upload/download/delete`,
  `--cpu`, `--memory`, `--policy`, `--no-keep`, `--from`.
- Next options (time-boxed): (a) native Docker Engine 28+ inside WSL (needs sudo, a
  user action), then retry the same inert probe; (b) a throwaway remote Linux host
  (the evidence-grade target anyway). Until one works the port has no real adapter.

### OpenShell spike result, retry (2026-11-10, WSL2 Ubuntu 24.04 + native Docker Engine 29.9.3)
After the user disabled Docker Desktop's WSL integration and installed `docker-ce`
in Ubuntu, the same inert probes worked (sandboxes `rf-spike-3` to `-6`, all deleted;
`openshell sandbox list` empty and zero OpenShell containers afterwards). Observed:
- Create/ready: sandbox reaches `Ready` when its main process stays alive
  (`-- sleep N`); a command that exits leaves the phase `Completed` and later
  `exec` is refused. Image `nvcr.io/nvidia/base/ubuntu:24.04` pulled (digest
  `sha256:fef8f2708dbb85fbfcba6503d805397d89d9210f375362ff3b9f7888eb297ca5`).
- Isolation: runs as uid 1000, no credential-like env vars, no Docker socket.
- Network: direct TCP to an external IP was denied ("Permission denied"). DNS still
  resolves (example.com -> 198.18.0.2, a policy-proxy address), so name lookup is
  not itself blocked. Default policy only; a custom deny-all policy was not tested.
- Files: `upload` verified by matching SHA-256; `download` works for paths under
  `/sandbox` (a `/tmp` path failed in the earlier, `Completed`-phase attempt).
- Exec: `--timeout 3` ended `sleep 20` after about 3.07 s.
- Default image has no `python3`, `pytest` or `curl`; a custom image (`--from`)
  carrying Python and the pinned pytest wheelhouse is required for real runs.
- Not shown: any ReplayForge workload, an image-digest binding we can attest, or
  evidence-grade isolation (WSL2 is a developer machine, not the designated remote
  host). Findings are feasibility only; nothing here is VERIFIED.
- Next: write `OpenShellProvider` behind `services/runner/provider.py` (CLI first,
  Python SDK later) and run `assert_provider_contract` against it; build the
  Python+pytest image; test a custom deny-all policy.

## Progress (2026-11-10): OpenShell adapter
- Added `services/runner/openshell.py` (`OpenShellProvider`: argv-only CLI driver,
  scrubbed environment, image pinned by digest, fixed command templates supplied by
  the deployment, origin `TEST_TRANSPORT` unless `designated_remote=True`) and
  `scripts/check_openshell.py` (opt-in `--live`).
- Observed: 12 fake-CLI unit tests pass; ruff/format/mypy (175 files) clean;
  unit+contract 1284 passed. Live inert contract run through WSL
  (`python -m scripts.check_openshell --live --wsl-distro Ubuntu`): PASSED, origin
  TEST_TRANSPORT, image `nvcr.io/nvidia/base/ubuntu@sha256:fef8f270...`; no sandbox
  left behind afterwards.
- Finding fixed: files staged on `/mnt/c` (DrvFs) reached the sandbox as 19 zero
  bytes; staging via the distro filesystem (`//wsl$/Ubuntu/tmp/...`) round-trips
  correctly.
- Still open: the confined runner is not routed through the port; the real command
  templates (extractor, measured pytest) and a Python+pytest image do not exist
  here yet (templates in the live check are inert `true`); custom deny-all policy
  untested; designated remote host not chosen. Nothing is VERIFIED.

## Progress (2026-11-10): Python+pytest runner image
- Added `images/pytest-runner/` (Dockerfile, hash-pinned requirements generated from
  `docs/evidence/nebius-pytest-wheelhouse.json`, `build.sh`). Base
  `python@sha256:5e2bdb1b...` (3.12.16); pytest 9.0.3 and deps installed offline with
  `--require-hashes`; unprivileged uid 1000. Built locally in WSL as
  `replayforge/pytest-runner:0.1.0`, manifest-list digest
  `sha256:14b4ac7c9f3fc6178efbdbae63e55529ac8773fbe2c6effd616af2e6f9edf085`.
- Observed: OpenShell started it via `name:tag@sha256:...`; an uploaded failing and a
  passing test ran inside the sandbox (exit 1 and 0) as uid 1000. Adapter now accepts
  tagged refs and only `/sandbox/<name>` arguments (no leading dot).
- `python -m scripts.check_openshell --live --wsl-distro Ubuntu --pytest`: PASSED
  (contract + pytest probe, 14.7 s, no sandbox left behind), origin TEST_TRANSPORT.
- Observed intermittent failure: the first run after pulling/building failed with
  `SANDBOX_NOT_READY` (90 s readiness timeout); a manual create then succeeded and
  the rerun passed. Cause not diagnosed; keep the timeout and treat as flaky.
- The image is a local build, not a registry image, so it carries no registry
  provenance; an attestable identity still needs a registry push or equivalent.
  Still open: real measured-pytest/extractor templates, deny-all policy, remote host.

## Progress (2026-11-10): real templates wired through the port
- Port: `ExecRequest.stdin_artifact` (bytes of an uploaded artifact piped to the
  command). Adapter: `CommandTemplate` (fixed argv, optional workdir, per-template
  argument validator), `--detach --no-tty` on create, `openshell.not_ready` log with
  the last phase, fail-fast on terminal phases.
- `services/runner/openshell_templates.py`: extractor = the Nebius
  `EXTRACT_PROGRAM` (`python -I -S -c`, tar on stdin); pytest = the application's
  `pytest_argv` prefix. A test pins the prefix against `pytest_argv`; the only
  difference is the junit path (`/sandbox/...` instead of `/tmp/...`) because the
  CLI only downloads from `/sandbox`. Test paths must be repo-relative `.py` files.
- Image 0.2.0 adds `/workspace/repo` (uid 1000): ID
  `sha256:29080d9c3c516dc65f655b2b3bebe41606f4cf4f6a5eca63bf78c760878440eb`.
- Policy `images/pytest-runner/sandbox-policy.yaml`: default policy plus
  `/workspace/repo` read-write and `/workspace` read-only; `landlock:
  hard_requirement` was accepted. Observed: direct TCP to two external IPs refused
  (`PermissionError`); DNS still answers with a proxy address (198.18.0.2), so name
  resolution is not blocked.
- Observed live (3 consecutive runs, `--pytest --real-templates`): PASSED; extractor
  completed, passing test exit 0, failing test exit 1, JUnit XML collected (303 and
  453 bytes); no sandbox left behind.
- Earlier flakiness explained (probable): without `--detach` the sandbox waits for
  the creating client; when that connection broke it stayed `Provisioning`. With
  `--detach` 5 of 5 starts took about 3 s. Not proven beyond that sample.
- Not provided by this path: workspace measurement, signed receipts, collector trust
  binding, registry image provenance. Results are unsigned observations with origin
  `TEST_TRANSPORT`. The reproduction/baseline/verification workers still use the
  Nebius path; they are not yet routed through the port.

## Progress (2026-11-10): local baseline lane
- `services/orchestrator/local_baseline.py` + `scripts/local_baseline.py`: runs the
  reproduction test on the original source in a fresh OpenShell sandbox (real
  extractor + pytest templates), classifies with `inspect_baseline`, destroys the
  sandbox, returns an observation (hashes only, no raw output) with
  `can_authorize_verification=False` and `advances_run_state=False`.
- Observed live on the checkout fixture: original source -> `BASELINE_FAILURE_OBSERVED
  / ASSERTION_MATCH` (extract 0, pytest exit 1); control with the defect patched ->
  `INVALID_REPRODUCTION / TEST_PASSED_ON_BASELINE` (pytest exit 0). Origin
  `TEST_TRANSPORT`; no sandbox left behind.
- **Why a separate lane, not the durable pipeline:** `BaselineJournal.retain` refuses
  anything whose signed receipt origin is not `REMOTE_SERVICE`, and a test-transport
  receipt can never open PATCHING. A laptop OpenShell gateway cannot honestly provide
  signed remote receipts, and I did not weaken that rule. Advancing a run from this
  lane would need an explicit decision (for example a distinct, non-verifiable
  `LOCAL_DEV` origin) and migrations; not made.
- **Finding in the application argv:** `pytest_argv` uses `-c /dev/null`, which makes
  pytest's rootdir `/dev`; real JUnit then has an empty `classname`, and
  `junit_cases`/`inspect_baseline` reject it as `REPORT_SCHEMA`. The OpenShell
  template adds `--rootdir=/workspace/repo` (drift test allows exactly this and the
  junit path). Fixing `pytest_argv` itself changes plan hashes, receipts and
  attestations, so it is left for a decision. Also: with `-I`, the working directory
  is not on `sys.path`, so a reproduction test must add the repo root itself.
- **Cold-start root cause (fixed):** after a WSL restart `/tmp` is wiped; the policy
  file staged under `/tmp/rf-stage` was gone and every `create` failed (the adapter
  had ignored the create result and waited 90 s on phase "Absent"). The adapter now
  stages the policy per start, re-creates its scratch dir, runs `create`
  synchronously, retries failed creates until the ready deadline only while no sandbox
  of that name exists, and waits for a Connected gateway first. A forced cold start
  (`wsl --terminate`) completed in 15 s.

## Progress (2026-11-11): local patch check
- Added `services/runner/patch_apply.py` (strict in-memory diff applier on top of
  the admission grammar via new `diff_summary`; exact match, no fuzz, modify-only,
  no-op and encoding denials), `services/orchestrator/local_repair.py`
  (baseline -> candidate -> clean replay over the port; stops at the first unmet
  condition; clean replay must rebuild a byte-identical archive; JUnit must show
  exactly the expected number of clean cases) and `scripts/local_repair.py`.
  `run_tests_in_fresh_sandbox` was extracted from the baseline lane.
- Observed live on the checkout fixture (TEST_TRANSPORT, 3 sandboxes per run, none
  left behind): good candidate fix -> `PATCH_REPLAY_PASSED` (candidate and clean
  replay each ran 2 tests: reproduction + oracle, exit 0); amount-based dedupe
  ("bad patch") -> reproduction passes but the oracle fails, `CANDIDATE_FAILED /
  TESTS_FAILED`, no replay run.
- The patch here is the repository-owned fixture fix, not model output: no
  inference was used. Real PatchAgent output still needs authorized inference.
- Flags are always `can_authorize_verification=False`, `can_open_pull_request=False`,
  `advances_run_state=False`. The durable verifier/evidence/approval stages are
  unchanged and still need signed REMOTE_SERVICE evidence.

## Progress (2026-11-11): pytest argv fixed in the application template
- `packages/contracts/execution.py`: `pytest_argv` now includes
  `--rootdir=/workspace/repo` (shared `REPO_ROOT`, also the plan cwd). Reason: with
  `-c /dev/null` pytest used `/dev` as rootdir, real JUnit had an empty `classname`
  and `junit_cases`/`inspect_baseline` rejected every real report (`REPORT_SCHEMA`).
  Found when the OpenShell baseline ran real pytest; confirmed fixed live
  (`PATCH_REPLAY_PASSED`, 2 clean tests per phase, classnames present).
- The OpenShell template now differs from the application argv only in the junit
  path (`/sandbox/...` vs `/tmp/...`); the drift test asserts exactly that.
- Impact: plan hashes and any signed receipts/attestations over the old argv no
  longer match. Plans retained before the change fail closed with
  `COMMAND_TEMPLATE_DENIED` and must be re-planned; historical evidence files under
  `docs/evidence/` were produced with the old argv and are unchanged (superseded for
  any new run). The command id (`PYTEST_FILES_MEASURED_V1`) was kept, not bumped,
  because the deployment that held retained plans was deleted and nothing else
  persists them; revisit if a persistent environment is ever restored.
