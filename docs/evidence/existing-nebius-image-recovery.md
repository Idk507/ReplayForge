# Existing Nebius Python image recovery

Observed 2026-10-27. This is a targeted runtime inspection. After the user's
follow-up authorization, the currently configured Nebius key was used only for
GET-only image metadata inspection. No credential was displayed, logged,
committed, changed, or included in this report. A Nebius API key had been
exposed during earlier debugging; rotate it as soon as the replacement is
available. No sandbox execution or image import was requested here.

## Candidate and provenance

- Preferred candidate: Python 3.12 slim, image UUID
  `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`.
- Alternate candidate: Python 3.11 slim, image UUID
  `c7ad32fe-8621-3cd2-9022-521c6da02ac1` (not inspected or selected).
- Earlier local metadata records the preferred UUID with tag `python:3.12-slim`
  and creation time `2026-05-08T11:54:48Z` in
  `runtime-base-image-metadata.json`. The source and size fields are null, so
  this is not an OCI digest or complete image provenance.
- Earlier `m0-live-sandbox-attempt.json` reports a successful remote synthetic
  Python 3.12.13 probe on this UUID, operation
  `01a13f95-af3c-73cd-aa52-64eade3aa9c7`, uid/gid 1000, loopback-only
  interface, no Docker socket, and no checked credential variables in the
  guest. This proves that UUID ran a small probe at that observation time. By
  itself it does not prove current project visibility or trusted qualification.
- The capability and confinement observations
  (`runtime-capability-observation.json`,
  `runtime-confinement-observation.json`) also name this UUID. They are
  explicitly unsigned diagnostics and say `can_authorize_execution=false` and
  `can_authorize_verification=false`.
- The known image UUID itself does not establish the exact OCI manifest,
  platform, dependency set, current availability, provider permission, or
  retention/deletion behavior. The prior Docker Hub import failures remain
  retained; neither the Python import nor BusyBox import is to be repeated.

Current project availability was checked using the configured project ID in
the required `Project` header. The first GET to
`/sandboxes/v1/inspect/4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae` returned HTTP 307
with a relative same-host redirect to the path with a trailing slash. Redirect
following was disabled; after inspecting the redirect path, a separate GET to
`/sandboxes/v1/inspect/4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae/` returned HTTP
200. The response UUID matched, tag was `python:3.12-slim`, creation time was
`2026-05-08T11:54:48.078898+00:00`, and `operation_uuid` was absent. No response
body from the 307 was read or logged. This confirms the image is currently
inspectable in the configured project; it still does not qualify it for
untrusted code execution.

Sanitized command form used for the authenticated reads (the script read key
and project from `.env` in process memory; it printed only status and allowlisted
metadata):

```powershell
@'<bounded Python GET-only metadata check>'@ | uv run --env-file .env python -
```

The first request's 307 was not automatically followed. Its validated
same-origin canonical path was then queried explicitly once. No retry was made
for a sandbox operation because none was submitted. Nebius also documents
`GET /sandboxes/v1/images` with an optional UUID filter for publicly available
images.

## Targeted implementation inspection

Inspected only `services/runner/remote.py`, `services/runner/prepared.py`,
`services/runner/admission.py`, `services/runner/confinement.py`,
`services/runner/rest_plan.py`, the focused sandbox/prepared tests, and the
checkout fixture's `pyproject.toml` and two relevant Python files.

- `SandboxConfig` binds a configured UUID and project ID to the fixed HTTPS
  Nebius Sandboxes host. `probe_request()` fixes a non-root disposable process,
  empty non-inherited environment, disabled networking, 15-second timeout and
  output cap. REST writes are one-shot; uncertain submission is not retried.
- `PreparedImageBinding` binds plan, run execution ID, tree identity, provider
  image UUID, an image digest reference, runner ID, and configuration hash.
  `PreparedNebiusBackend` checks the UUID and invokes `CapabilityVerifier`
  before POST. The verifier validates signature, assessor scope, expiry,
  mandatory controls and resource limits. A trusted binding/attestation cannot
  be constructed from the image name or UUID alone.
- `ConfinedMeasuredBackend` retains that prepared admission and additionally
  binds the confinement configuration. The retained remote confinement
  observation reports uid/gid 1000, no effective capabilities, no-new-privs,
  seccomp, read-only root, fork denial, bounded tmpfs and CPU/memory/PID cgroups.
  Those observations are not an independent signed assessment of this image or
  an attestation of the current workload template.
- The fixed execution serialization uses `shell=false`,
  `preserve_env=false`, disabled networking, uid/gid 1000, bounded timeout/output
  and provider `max_layer_bytes`; it does not by itself prove provider-enforced
  CPU or memory bounds. Result-image download is bounded and treated as
  untrusted bytes. Closing the HTTP client does not terminate compute or delete
  saved images. Cleanup/retention acceptance remains open.

The fixture declares `requires-python = ">=3.11"` and optional test dependency
`pytest>=8,<10`. Its source imports only Python standard-library modules; its
tests import pytest. Python 3.12 is therefore within the declared version range,
but pytest availability in either pre-existing image is unknown until the
approved remote smoke is run. The smoke below now checks this directly; this
static source check does not run fixture code.

## Offline mocked compatibility check

Command:

```powershell
uv run --no-env-file pytest -q tests/contract/test_sandbox_smoke.py tests/unit/test_sandbox_lifecycle.py tests/contract/test_prepared_backend.py --junitxml=docs/evidence/existing-nebius-image-recovery-mock-tests.xml
```

The new focused assertions first failed as expected (8 failed, 24 passed): the
old probe lacked the requested fields and still passed `-S`, which disables
site-package discovery. After the change, exit 0 with 71 passed. All tests use
HTTPX mock transports. They cover the expanded fixed probe serialization,
network/environment defaults, image/plan/configuration binding, signature
rejection, provider errors, and single-submit/no-blind-retry behavior. The
mocked run makes no Nebius call; it cannot prove the image's package inventory.

Targeted Ruff check and format check both passed for
`services/runner/remote.py`, `services/runner/smoke.py`,
`packages/contracts/sandbox.py`, and `tests/contract/test_sandbox_smoke.py`.

## Fixed live smoke — completed, pytest missing

The user explicitly authorized proceeding with the next smoke action and use of
the currently configured key. This ran once through the existing
`scripts.check_sandbox --live` opt-in with image UUID forced to the inspected
value. No credential was printed or written to the evidence. The API accepted
and completed operation `01a17e22-7b6b-715e-937b-f2dba9355cf9`; there was no
retry. The real sanitized report is
`existing-nebius-image-recovery-live.json`.

Command and process result:

```powershell
$env:SANDBOX_IMAGE_UUID = '4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae'
uv run --env-file .env python -m scripts.check_sandbox --live |
  Tee-Object -FilePath docs/evidence/existing-nebius-image-recovery-live.json
# process exit code: 2 (diagnostic status NOT_VERIFIED)
Remove-Item Env:\SANDBOX_IMAGE_UUID -ErrorAction SilentlyContinue
```

Observed: remote service origin; terminal state confirmed; Python `3.12.13`,
Python version compatible, fixed assertion passed, uid/gid 1000, only loopback
interface, Docker socket absent, and checked credential variables absent. The
blocking finding is `pytest_available=false`, producing `NOT_VERIFIED` and
`S_PYTEST_MISSING`. The operation did not install packages or run repository
code. This smoke is diagnostic and does not attest the runtime.

The repository's `uv.lock` provides a compatible Linux wheel set to prepare a
derived image without guest networking. The locked requirements are pytest
9.0.3, iniconfig 2.3.1, packaging 26.3, pluggy 1.6.0, and pygments 2.21.0;
the `colorama` dependency is Windows-only. The lock records these Linux
`py3-none-any` wheel SHA256 values:

| Package | Version | Wheel SHA256 |
| --- | --- | --- |
| pytest | 9.0.3 | `2c5efc453d45394fdd706ade797c0a81091eccd1d6e4bccfcd476e2b8e0ab5d9` |
| iniconfig | 2.3.1 | `9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7` |
| packaging | 26.3 | `d7193f7c8e4e93f444fde0262bf90af30e16fa0ad0ad44cb553c87339b23cd1c` |
| pluggy | 1.6.0 | `e920276dd6813095e9377c0bc5566d94c932c33b27a3e3945d8389c374dd4746` |
| pygments | 2.21.0 | `2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9` |

The lockfile's wheel files were fetched from the exact HTTPS URLs in `uv.lock`,
then each byte count and SHA256 were checked against the lock before writing to
the Git-ignored directory `artifacts/nebius-pytest-wheelhouse/`. The bounded
Python downloader read only those five named packages, allowed only
`files.pythonhosted.org`, capped each wheel at 5 MB, followed no redirects,
retried nothing, and executed none of the downloaded package code. Command:
`@'<bounded uv.lock wheel fetch and SHA256 check>'@ | uv run --no-env-file python -`.
Result: 5/5 verified, 1,783,442 total bytes, exit 0; manifest
`docs/evidence/nebius-pytest-wheelhouse.json`. This prepares package data only;
the wheels have not been installed in a guest or used to run pytest.

The application-owned guest program now checks the following:

```python
import importlib.util, json, os, pathlib, subprocess, sys
version = subprocess.check_output([sys.executable, '-V'], text=True).strip()
fixed = subprocess.run([sys.executable, '-I', '-c', 'assert 6 * 7 == 42'],
    capture_output=True, timeout=3, check=False)
print(json.dumps({
    'python_version': version,
    'python_compatible': sys.version_info >= (3, 11),
    'pytest_available': importlib.util.find_spec('pytest') is not None,
    'fixed_check_passed': fixed.returncode == 0 and not fixed.stdout
                           and not fixed.stderr,
    'uid': os.getuid(), 'gid': os.getgid(),
    'interfaces': sorted(p.name for p in pathlib.Path('/sys/class/net').iterdir()),
    'docker_socket_present': any(pathlib.Path(p).exists() for p in
        ('/var/run/docker.sock', '/run/docker.sock')),
    'credential_env_present': any(k in os.environ for k in
        ('NEBIUS_API_KEY', 'NEBIUS_PROJECT_ID', 'GITHUB_TOKEN', 'TAVILY_API_KEY'))
}))
```

The single operation used `command=/usr/local/bin/python`,
`args=["-I", "-c", PROGRAM]`,
`shell=false`, empty `env`, `preserve_env=false`,
`networking={"enabled": false}`, `disposable=true`, `uid=1000`, `gid=1000`,
`cwd=/tmp`, `timeout=15`, `truncate_output_at=4096`, and
`resources_limits={"max_layer_bytes": 67108864}`. These are request values;
provider enforcement must be independently observed. The program is fixed and
synthetic. Do not send fixture files or call pytest on the repository in this
smoke.

## Request, cost, and cleanup characteristics

Nebius's current documentation index lists REST API, Python SDK, CLI and MCP
interfaces and links the Python quickstart, run-command/result guide, networking
guide, execution lifecycle and limits/retention pages. ReplayForge used the
documented single submit endpoint:

```text
POST https://api.tokenfactory.nebius.com/sandboxes/v1/instances
Authorization: Bearer <ROTATED_NEBIUS_API_KEY>
Project: <CURRENT_NEBIUS_PROJECT_ID>
Content-Type: application/json
```

The placeholder above is intentionally not a credential. The request body is
the fixed payload specified in the preceding section with `image` set exactly
to `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`. Save the returned operation UUID
before polling. Poll only `GET
https://api.tokenfactory.nebius.com/sandboxes/v1/operations/{operation_uuid}`
with the same headers until terminal state or a bounded deadline. For an
uncertain POST, do not submit again; retain the unknown operation and use only
an independently authorized discovery path. On timeout, request `DELETE
.../sandboxes/v1/operations/{operation_uuid}` only for that owned UUID and
confirm terminality with GET. A 202 cancellation acknowledgement is not proof
of termination.

The single operation may incur Sandboxes usage charges; no price estimate was
returned. Its 15-second guest timeout does not bound queue time or billing. The
request set `disposable=true`, returned no result image, and confirmed terminal
compute. This does not establish deletion of provider operation history or
logs. Rotate the exposed key when its replacement is available.

## Qualification gaps and next action

The official Nebius workflow supports file inputs through the Python SDK and
retained setup runs (`disposable=False`) that return a new immutable image UUID.
The networking guide also states that every independent operation requiring
network isolation must set `networking.enabled=false`, and documents that
control on REST spawn requests. In the installed `contree-sdk==0.3.6` interface
used by `services/runner/nebius_sandbox.py`, `ImageLike.run` and the adapter
do not expose a networking argument. The SDK file-input and retained-image
workflow therefore cannot safely be used for this preparation as currently
integrated. Do not substitute an SDK run that defaults to networking enabled.

The safe next implementation step is a narrowly scoped, journaled image
preparation adapter that uploads only the five hash-verified wheels and submits
one fixed setup program through a supported API path where
`networking.enabled=false` is explicitly serialized. It must persist the
preparation intent before POST, retain the operation UUID before polling, and
never resubmit an uncertain POST. Then inspect the returned image UUID and run a
separate disposable fixed diagnostic against it to establish pytest availability.
The setup must not receive repository source or execute fixture code. Nebius
documents `image.run(..., files=..., disposable=False)` and retained immutable
UUIDs, plus REST networking disablement; the docs do not show that the SDK
surface combines those options. This integration gap remains open pending the
adapter and focused tests.

Still required before using this image as a ReplayForge execution runtime:

1. Implement and test the network-disabled, journaled preparation adapter;
   then transfer the verified wheelhouse, install it, and save an immutable
   derivative. No preparation operation has been submitted.
2. Obtain/measure trustworthy provenance for the exact base and derived image.
   Current inspect metadata has no source digest.
3. Independently establish the required runtime controls and trusted collector,
   then obtain a signed capability attestation and trusted receipts. Current
   confinement observations are unsigned diagnostics.
4. Only after these controls exist, use the admitted prepared-runtime path to
   execute the pinned fixture baseline, candidate, and clean replay; derive all
   seven deterministic gates and retain trusted evidence. M3/M4 remain open.

## Official Nebius documentation checked

- [Sandboxes documentation index](https://docs.tokenfactory.nebius.com/llms.txt)
  lists current setup, Python/CLI quickstarts, execution lifecycle, command and
  result handling, networking/secrets, security/data handling, and
  limits/retention pages.
- [Sandboxes overview](https://docs.tokenfactory.nebius.com/sandboxes/overview)
- [Set up access and find a base image](https://docs.tokenfactory.nebius.com/sandboxes/start/set-up-access)
- [Python quickstart](https://docs.tokenfactory.nebius.com/sandboxes/start/python-quickstart)
- [Run commands and handle results](https://docs.tokenfactory.nebius.com/sandboxes/guides/run-commands-and-results)
- [Configure networking and secrets](https://docs.tokenfactory.nebius.com/sandboxes/guides/configure-networking-and-secrets)
- [Limits, retention, and usage](https://docs.tokenfactory.nebius.com/sandboxes/operate/limits-retention-and-usage)
- [Security and data handling](https://docs.tokenfactory.nebius.com/sandboxes/operate/security-and-data-handling)

The docs index confirms supported interfaces and relevant procedures. The
REST reference specifies the base URL and `POST /instances`; a created operation
returns its UUID and status can be polled. Its request schema exposes the image
UUID, argv, shell/env behavior, uid/gid, networking, timeout, output truncation,
disposable flag and `max_layer_bytes`. These are API fields and do not establish
that all submitted limits are enforced as requested. The reference does not
establish image availability, this project's permission, this image's complete
controls, account-specific cost, or deletion/retention behavior.

- [REST reference and base URL](https://docs.tokenfactory.nebius.com/sandboxes/reference)
- [Prepare and reuse environments](https://docs.tokenfactory.nebius.com/sandboxes/guides/prepare-and-reuse-environments)
- [Work with files and artifacts](https://docs.tokenfactory.nebius.com/sandboxes/guides/work-with-files-and-artifacts)
- [Configure networking and secrets](https://docs.tokenfactory.nebius.com/sandboxes/guides/configure-networking-and-secrets)
- [Spawn a new container instance](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/instances/spawn-a-new-container-instance)
- [List publicly available images](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/images/list-publicly-available-images)
- [Inspect an image](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/inspect/inspect-an-image)
- [Get operation status](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/operations/get-an-operation-status)
- [Cancel an operation](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/operations/cancel-an-operation)

## Remaining qualification state

- Current project image inspection: **PASS** (read-only GET, HTTP 200, UUID
  matched; see result above).
- Live smoke: **NOT_VERIFIED**, terminal operation confirmed, `pytest` missing;
  actual diagnostic evidence is retained in
  `existing-nebius-image-recovery-live.json`.
- Local serialization/error handling: **PASS**, 71 mocked tests, exit 0; see
  `existing-nebius-image-recovery-mock-tests.xml`.
- Live fixed smoke: **run once; NOT_VERIFIED because pytest is missing**.
  Trusted runtime qualification, receipts, fixture baseline / candidate / clean
  replay, seven gates, and M3/M4 acceptance remain **open**.
