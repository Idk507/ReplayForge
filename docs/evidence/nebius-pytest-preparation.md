# Nebius offline pytest image preparation

Observed 2026-10-27. This report records the local preparation adapter,
mocked validation, and the isolated PostgreSQL journal acceptance run. **No file
upload, sandbox preparation, remote diagnostic, or other Nebius operation was
submitted by this implementation.** A live operation may incur charges and
remains pending explicit human approval.

## Confirmed input evidence

- Base image UUID: `4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`.
- Earlier live smoke: operation
  `01a17e22-7b6b-715e-937b-f2dba9355cf9`, terminal, Python `3.12.13`, fixed
  assertion passed, `pytest_available=false`, status `NOT_VERIFIED`.
- The five local wheel files are checked against the SHA256 values in
  `docs/evidence/nebius-pytest-wheelhouse.json` and against a fixed allowlist
  sourced from `uv.lock`. No dependency was downloaded again. The adapter also
  checks the five exact filenames, package names, versions, byte sizes and
  digests before transfer.
- The raw wheel bytes are uploaded using Nebius's SDK-documented file upload
  shape (`POST /v1/files`, `application/octet-stream`); the returned file UUID
  and digest must match before that reference is attached to the spawn request.
  The REST spawn schema documents `files` as absolute guest paths with file
  UUID, owner, group and mode metadata. The REST networking guide documents
  `networking.enabled=false` on every independent operation. References are
  linked below.

## Implementation

`services/runner/image_preparation.py` now provides `ImagePreparationPlan` and
`NebiusImagePreparation`. The adapter uses the fixed base UUID and only the five
approved wheel artifacts. It recomputes each wheel's size and SHA256 before
any provider POST. It commits an intent before the first upload POST, performs
one upload per wheel, then sends one fixed installer operation. Any uncertain
POST becomes sticky in the existing append-only `ImageImportJournal`; a
restarted controller with a known operation uses GET polling only. The image
operation UUID is persisted immediately after the spawn response and before
polling.

The installer uses Python's isolated mode, checks that `pip` exists before
invoking it, uses `--no-index`, `--no-deps`, and `--only-binary=:all:`, and
installs only the five pinned versions into Python's standard `purelib` target.
The setup request uses an empty environment, `preserve_env=false`, direct argv
with `shell=false`, `networking.enabled=false`, and `disposable=false` so the
result is retained. It uses a 300-second command timeout, 4096-byte output cap,
and a 64 MiB `max_layer_bytes` request limit. Setup runs as UID/GID 0 to write
to the image's system `purelib`; no checkout source or test file is uploaded,
and no repository code is run. These are requested provider settings, not yet
independently verified enforcement guarantees.

The existing image operation journal is reused. Its preparation intent records
the parent image UUID, all wheel names/versions/digests/sizes, installer digest,
and network/environment/retention/resource settings. Existing import journal
records retain their original event shape. The journal is not a capability
attestation or execution receipt.

On terminal success the adapter requires a correlated operation, the exact
parent image UUID, exit code 0, no timeout or truncated output, the fixed
`OFFLINE_INSTALL_OK` marker, and a valid derived image UUID. A terminal failed
install or missing derived image is retained as a failed terminal result.
Malformed or mismatched provider data fails closed. The adapter never retries
an upload or spawn POST.

## Focused validation

Command:

```powershell
uv run --no-env-file pytest -q tests/unit/test_nebius_image_preparation.py tests/unit/test_one_shot_image_import.py tests/integration/test_image_import_journal.py --junitxml=docs/evidence/nebius-pytest-preparation-mock-tests.xml
```

Initial result: exit 0, **23 passed, 10 skipped**. The passing unit tests use
`httpx.MockTransport` and cover successful
preparation, exact wheel bytes, base image binding, network and environment
serialization, retained-image request, malformed upload identifiers, bad
digests, install failure, missing/invalid derived UUIDs, base-image mismatch,
sticky uncertain submission, and GET-only recovery.

Evidence: `docs/evidence/nebius-pytest-preparation-mock-tests.xml`.

## Isolated PostgreSQL journal acceptance

The initial ten skips were rerun using the existing disposable PostgreSQL
harness, with a narrowly scoped target so no broader suite ran:

```powershell
uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_image_import_journal.py --evidence-name nebius-pytest-preparation-postgres.xml --timeout-seconds 180
# exit 0; 10 passed, 0 failed, 1 existing Starlette deprecation warning (7.15s)
```

The harness created a random task-owned database and migration/runtime roles,
ran the test module, and dropped those resources in its cleanup path. It did not
use or modify the intended application database. The tests verified append-only
intent/history enforcement, integrity detection, immutable operation/result
binding, recovery after controller reconstruction, and GET-only recovery with
no duplicate POST after an uncertain submission. XML evidence:
`docs/evidence/nebius-pytest-preparation-postgres.xml` (10 cases, zero failures
or errors).

To support this bounded run, `scripts/test_postgres.py` now accepts repeatable
`--pytest-target` paths constrained to existing `.py` files under `tests/`;
the default full-suite behavior is unchanged. Targeted `ruff check`,
`ruff format --check`, and `python -m scripts.test_postgres --help` all exited 0
after this change. No full regression suite was run.

## Fixed request and credential rotation review

Read-only local plan construction revalidated all five approved wheel hashes,
sizes, and filenames against the manifest and adapter allowlist. The fixed
request retains base image UUID
`4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, explicitly sets
`networking.enabled=false`, supplies an empty guest environment with credential
inheritance disabled, and sets `disposable=false` only on the retained image
preparation spawn. The five file uploads are separate file-transfer requests;
the fixed setup spawn is the sole retained preparation operation. No remote
request was sent during this review.

Credential rotation is **not independently verifiable from local evidence**:
the report and journal contain no prior key identifier/fingerprint to compare.
During the 2026-10-27 follow-up, a broad search accidentally included `.env`
and its command output exposed the configured Nebius key. The user subsequently
reported that it was revoked and a replacement configured. A read-only
authenticated GET on 2026-10-27 using the replacement value from `.env` was
accepted. The old key's revocation was not independently verified; no
credential value or fingerprint was recorded. The inherited shell value did
not match `.env`; a fresh process after clearing that inherited variable loaded
the `.env` value. Sanitized results are in
`docs/evidence/m3-nebius-operation-preflight.json`.

Commands and results:

```powershell
uv run --no-env-file ruff check services/runner/image_preparation.py services/persistence/image_imports.py tests/unit/test_nebius_image_preparation.py tests/integration/test_image_import_journal.py
# exit 0: All checks passed!

uv run --no-env-file ruff format --check services/runner/image_preparation.py services/persistence/image_imports.py tests/unit/test_nebius_image_preparation.py tests/integration/test_image_import_journal.py
# exit 0: 4 files already formatted

uv run --no-env-file mypy services/runner/image_preparation.py services/persistence/image_imports.py
# exit 0: Success: no issues found in 2 source files
```

No full regression suite was run. No test contacted Nebius or installed packages
on the Windows host.

## Exact sanitized live preparation plan

This is the operation the adapter is prepared to perform after approval; it has
not been sent. Authentication placeholders below are intentionally not
credentials. `NEBIUS_API_KEY` and `NEBIUS_PROJECT_ID` stay in the local API
process and are never passed in guest `env`, argv, files or output.

First, the application commits the journal intent using
`ImageImportJournal(store, project_id, plan).claim(plan.request_digest())` before
any POST. It then verifies all wheel bytes and uploads each of these five
existing files once:

| File | SHA256 | Bytes |
| --- | --- | ---: |
| `iniconfig-2.3.1-py3-none-any.whl` | `9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7` | 7,552 |
| `packaging-26.3-py3-none-any.whl` | `d7193f7c8e4e93f444fde0262bf90af30e16fa0ad0ad44cb553c87339b23cd1c` | 129,956 |
| `pluggy-1.6.0-py3-none-any.whl` | `e920276dd6813095e9377c0bc5566d94c932c33b27a3e3945d8389c374dd4746` | 20,538 |
| `pygments-2.21.0-py3-none-any.whl` | `2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9` | 1,250,147 |
| `pytest-9.0.3-py3-none-any.whl` | `2c5efc453d45394fdd706ade797c0a81091eccd1d6e4bccfcd476e2b8e0ab5d9` | 375,249 |

For each upload:

```text
POST https://api.tokenfactory.nebius.com/sandboxes/v1/files
Authorization: Bearer <NEBIUS_API_KEY held only by local client>
Project: <NEBIUS_PROJECT_ID>
Content-Type: application/octet-stream
Body: exact bytes of one allowlisted wheel
```

The response must contain a valid file UUID and the matching SHA256. After all
five match, one retained instance is submitted:

```text
POST https://api.tokenfactory.nebius.com/sandboxes/v1/instances
Authorization: Bearer <NEBIUS_API_KEY held only by local client>
Project: <NEBIUS_PROJECT_ID>
Content-Type: application/json
```

Exact JSON fields (the five file UUID values are obtained and checked from the
preceding uploads):

```json
{
  "image": "4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae",
  "command": "/usr/local/bin/python",
  "args": [
    "-I",
    "-c",
    "import importlib.util, subprocess, sys, sysconfig\nif importlib.util.find_spec(\"pip\") is None:\n    raise SystemExit(\"PIP_UNAVAILABLE\")\nwheel_dir = \"/tmp/replayforge-wheelhouse\"\ntarget = sysconfig.get_paths()[\"purelib\"]\npackages = [\n    \"iniconfig==2.3.1\", \"packaging==26.3\", \"pluggy==1.6.0\",\n    \"Pygments==2.21.0\", \"pytest==9.0.3\",\n]\ncommand = [\n    sys.executable, \"-I\", \"-m\", \"pip\", \"install\", \"--no-index\", \"--no-deps\",\n    \"--only-binary=:all:\", \"--no-cache-dir\", \"--find-links\", wheel_dir,\n    \"--target\", target, *packages,\n]\nresult = subprocess.run(\n    command, stdin=subprocess.DEVNULL, capture_output=True, timeout=240, check=False\n)\nif result.returncode:\n    raise SystemExit(\"OFFLINE_INSTALL_FAILED\")\nprint(\"OFFLINE_INSTALL_OK\")\n"
  ],
  "shell": false,
  "env": {},
  "preserve_env": false,
  "networking": {"enabled": false},
  "disposable": false,
  "uid": 0,
  "gid": 0,
  "cwd": "/tmp",
  "timeout": 300,
  "truncate_output_at": 4096,
  "resources_limits": {"max_layer_bytes": 67108864},
  "files": {
    "/tmp/replayforge-wheelhouse/iniconfig-2.3.1-py3-none-any.whl": {"uuid": "<verified upload UUID>", "uid": 0, "gid": 0, "mode": "0644"},
    "/tmp/replayforge-wheelhouse/packaging-26.3-py3-none-any.whl": {"uuid": "<verified upload UUID>", "uid": 0, "gid": 0, "mode": "0644"},
    "/tmp/replayforge-wheelhouse/pluggy-1.6.0-py3-none-any.whl": {"uuid": "<verified upload UUID>", "uid": 0, "gid": 0, "mode": "0644"},
    "/tmp/replayforge-wheelhouse/pygments-2.21.0-py3-none-any.whl": {"uuid": "<verified upload UUID>", "uid": 0, "gid": 0, "mode": "0644"},
    "/tmp/replayforge-wheelhouse/pytest-9.0.3-py3-none-any.whl": {"uuid": "<verified upload UUID>", "uid": 0, "gid": 0, "mode": "0644"}
  }
}
```

The command first checks `importlib.util.find_spec("pip")`; if unavailable it
exits with `PIP_UNAVAILABLE` without trying network access. Otherwise it runs
pip offline against only `/tmp/replayforge-wheelhouse`, with exact versions and
`sysconfig.get_paths()["purelib"]` as its target. Pip output is captured and
not returned; success emits only `OFFLINE_INSTALL_OK`. The journal appends one
immutable plan intent, each wheel's upload intent before its POST, its verified
file UUID/hash result, and a spawn intent binding all five file UUIDs before
the retained spawn POST. The operation UUID is committed before any GET poll,
followed by the correlated terminal result and derived UUID. On restart, the
recorded chain is checksum- and binding-validated. A pending upload with no
verified result and any uncertain upload/spawn are sticky; they cannot be
resubmitted. A known spawn UUID may resume only with
`GET /sandboxes/v1/operations/{owned-operation-uuid}`. Missing or mismatched
identifiers fail closed; no file or image UUID is inferred or reconstructed.

The plan represents five file-upload requests and one retained setup operation;
the latter requests up to 300 seconds of guest runtime. Account pricing was not
returned by the provider and queue time may affect usage. The adapter does not
cancel automatically. If an operation is known and remains pending, cancellation
must target only that owned UUID and terminality must be confirmed by GET. A
successful derived image is intentionally retained; this adapter does not delete
images, and cleanup/deletion guarantees require operator/provider confirmation.

## 2026-10-27 closeout update

The read-only access review is retained in
`docs/evidence/m3-image-journal-access-review.json`. Database
`rf_auth_local_d448de3d7a19` has no configured
`REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` and no visible journal-specific writer
role. The collection identity can read/insert both tables but lacks UPDATE on
the five required attempt columns; it must not be broadened. The administrator
grant template is `docs/evidence/m3-image-journal-admin-grants.sql` and was not
executed. One historical failed OCI import was reconciled; no matching pytest
preparation intent exists.

The offline-default operator entrypoint is
`scripts.prepare_nebius_pytest_image`. No-action mode verifies local wheel bytes
and prints a sanitized `NOT_RUN` result. `--submit` requires the dedicated
journal connection, refuses a matching existing intent, and is the only mode
that can submit new POSTs. `--recover` requires a known journaled operation and
uses GET-only polling. Neither remote mode was invoked in this closeout.

Migration `0033` adds the three preparation event types. Focused local results
are retained in `docs/evidence/m3-image-preparation-cli-checkpoint.xml`
and `docs/evidence/m3-image-preparation-upload-journal-final.xml`; these prove
local adapter/journal contracts only, not live Nebius behavior.

## Remaining acceptance work

1. An authorized administrator must provision/select a dedicated writer role,
   apply only the reviewed grant template, configure
   `REPLAYFORGE_IMAGE_IMPORT_DATABASE_URL` through the protected mechanism, and
   verify effective grants. This session made no role/grant changes.
2. Reconcile matching preparation history read-only through that identity.
3. Review the exact fixed plan and explicitly approve its five uploads plus one
   retained setup spawn. Do not use `--submit` before approval.
4. After journal verification and approval, submit exactly once and retain the
   real operation UUID, terminal state and derived UUID. Recover a known
   operation through GET only; never retry a pending/uncertain request.
5. Obtain separate approval for the disposable derived-image diagnostic.
   Independently establish provenance, isolation and trusted receipts before
   checkout execution. Actual baseline failure, patched execution, clean replay
   and all seven gates remain required; M3/M4 remain open.

Installing pytest alone does not qualify the runtime or verify a repair.

The ten PostgreSQL journal tests are accepted locally. The user has confirmed
rotation and the replacement passed a read-only GET. This report does not
authorize or record a live operation. The next action is durable journal access,
history reconciliation, then the user's explicit approval of the exact billable
retained preparation plan above.

## Nebius documentation

- [Prepare and reuse environments](https://docs.tokenfactory.nebius.com/sandboxes/guides/prepare-and-reuse-environments)
- [Work with files and artifacts](https://docs.tokenfactory.nebius.com/sandboxes/guides/work-with-files-and-artifacts)
- [Configure networking and secrets](https://docs.tokenfactory.nebius.com/sandboxes/guides/configure-networking-and-secrets)
- [REST spawn request](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/instances/spawn-a-new-container-instance)
- The locally installed `contree-sdk==0.3.6` source was inspected for its exact
  `POST /v1/files` octet-stream upload and `UploadedFile{uuid,sha256}` response
  use. Its high-level `Image.run()` still omits networking, so this adapter
  makes the spawn request directly through REST and explicitly sets networking
  off.
