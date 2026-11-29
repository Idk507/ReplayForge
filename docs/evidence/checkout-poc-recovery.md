# Checkout POC recovery: identity and local configuration

## Pinned checkout test acquisition — 2026-10-27

The user had connected `Idk507/replayforge_checkout_poc` at commit
`0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1` with execution consent and the
explicit `checkout/` source root. A read-only auth database check confirmed that
the connection was still active, consent was true, and a live session and
provider credential were present before creating this follow-up run.

The previous run `816556c3-4ed0-4c28-aa1b-2a00e4dd6031` and its manifest were
left unchanged. Through the authenticated workbench, a separate incident was
created with the same repository, commit, and explicit paths; run
`711722c0-26b3-4684-b276-4a35325cc777` was collected by
`uv run --no-env-file python -m scripts.launch_authenticated_worker --run --env-file .env.worker --max-ticks 1`
(exit 0, `PROCESSED`, `TRIAGING`). No repository code was executed. The
persisted remote-service source manifest is
`sha256:b5161c5d7e2de503ec5d12f6274bba9339e9504205e963cd45797e73ce2bcd59`,
bound to the pinned commit and containing both `checkout/payments.py` and
`tests/test_payments.py`. The latter is 1,633 bytes, Git blob
`efbfb597e9816b031a549dac4a2f90294094837a`, and SHA256
`44fb9260355015fdebc1ba57936e776459adfa85416e69daad871316761beeed`.
Its identity and size were independently matched against the local pinned Git
blob using `git -C C:\Users\dhanu\Downloads\replayforge_checkout_poc cat-file blob 0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1:tests/test_payments.py`
piped to a SHA256/byte-count script (exit 0). The source manifest records
`evidence_origin=REMOTE_SERVICE`; the run is at version 4, `TRIAGING`.

The context artifact records `CONTEXT_BUDGET` and includes only the production
file's sanitized context. The test bytes are bound in the source manifest but
not included in this model context. This completes source acquisition; it does
not execute the test or establish a baseline failure.

## Focused restart recovery regression — 2026-10-27

Added `test_worker_restart_after_uncertain_collection_keeps_post_single` to
`tests/unit/test_source_broker.py`. It models the durable lease remaining held
after the collection POST has an unknown timeout result: a restarted worker
performs readiness GET, cannot reclaim the live lease, returns IDLE, and emits
no second POST. First test run: 1 failed, 31 passed due to a missing fake-store
`claimed_run` method. After correcting the fake,
`uv run --no-env-file pytest -q tests/unit/test_source_broker.py --junitxml=docs/evidence/checkout-poc-worker-restart.xml`
exited 0 with 32 passed. Targeted Ruff check and format passed. This uses a fake
provider and fake sticky-lease store, not disposable-PostgreSQL recovery
evidence.

**Next:** add isolated PostgreSQL coverage for consent revoked between
collection admission and source I/O, then continue through reproduction and
materialization. Runtime qualification, trusted receipts, deterministic seven
gate production, and M3/M4 acceptance remain open.

## PostgreSQL consent revocation fence — 2026-10-27

Added `test_collection_rechecks_consent_after_admission_before_source_io` to
`tests/integration/test_collection_broker.py`. The test lets initial admission
and graph scope checks pass, revokes the repository connection immediately
before the source callback's fresh authorization, and asserts HTTP 403 with no
provider loader invocation. The first timing attempt revoked too early, so the
graph correctly ended in a policy-blocked response before the fresh auth check
(1 failed, 11 passed); the hook was moved to the second authorization call to
exercise the intended boundary.

```powershell
uv run --no-env-file python -m scripts.test_postgres --pytest-target tests/integration/test_collection_broker.py --evidence-name checkout-poc-consent-revoked-before-source.xml --timeout-seconds 180
# exit 0; 12 passed, 1 upstream Starlette/AnyIO deprecation warning (29.26s)

uv run --no-env-file ruff check tests/integration/test_collection_broker.py
# exit 0: All checks passed!

uv run --no-env-file ruff format --check tests/integration/test_collection_broker.py
# exit 0: 1 file already formatted
```

Evidence: `docs/evidence/checkout-poc-consent-revoked-before-source.xml`. The
existing disposable PostgreSQL harness created and removed its temporary DB and
roles. Provider data remained synthetic; no repository code, Nebius call,
intended database, or publication action was involved. This verifies the
revocation check at the collection source boundary only.

## Nebius import diagnosis follow-up — 2026-10-27

Read-only Docker Hub requests fetched the exact failed platform manifest and
verified its SHA256; HEAD requests for its config and four layer blobs all
returned HTTP 200. Sanitized results and timestamp:
`docs/evidence/m3-registry-blob-diagnosis.json`. This proves local registry
availability at observation time, not what Nebius saw at the earlier failure.
No new provider operation or paid import was issued. Nebius's official import
documentation describes asynchronous OCI rootfs import and flattening, but does
not establish digest-reference support or the failing internal registry request.
The support packet asks for the exact failing endpoint/object and supported
digest/platform binding. Root cause and a verified runtime remain unresolved.

Observed 2026-10-27 at implementation base `977197bdef3f896a5f53295e8fc6b9a09db97cf5`, with the existing uncommitted work preserved.

## Verified diagnosis and change

- The workspace PEM is Git-ignored, `.env`'s `GITHUB_APP_PRIVATE_KEY_PATH` resolves to it, and `cryptography.hazmat.primitives.serialization.load_pem_private_key` parsed it as an unencrypted RSA key (exit 0). The key was not printed. Parsing does not prove GitHub App correspondence.
- With `uv run --env-file .env python -`, `AuthLocalConfig.from_env()` succeeded; the configured execution and auth database connections succeeded, and both `_role` startup guards passed (exit 0). The identity table contains `Idk507` with two active repository connections, neither for the checkout fixture. The session API derives owner UUID from that authenticated identity; `REPLAYFORGE_OWNER_ID` is only for separate local bearer startup.
- The same command successfully constructed `services.auth.local.create_from_env()` and confirmed that the GitHub login route is registered (exit 0). This is a startup check, not a live browser login or access grant.
- A read-only auth database query found zero unexpired session records and no unexpired stored provider credential for `Idk507`. A fresh GitHub login is required before a current-access check and repository connection can succeed; existing identity ownership does not renew credentials.
- `.env` had two active `REPLAYFORGE_DATABASE_URL` lines. `uv --env-file` selected the first, API-role line during this check, while other loaders can differ. The second collection-role line was retained as a comment with a worker-only note. No password was printed or removed. The worker must set its own runtime URL explicitly in its own process.
- A read-only GET of `https://api.github.com/repos/Idk507/replayforge_checkout_poc/commits/0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1` returned HTTP 200. `git -C C:\Users\dhanu\Downloads\replayforge_checkout_poc cat-file -t 0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1` returned `commit`, exit 0. Neither observation is execution consent.

## Remaining

Use the existing session identity to connect the checkout repository at the pinned commit with explicit execution and checkout-path consent, after a fresh current-access check. No authenticated fixture read has been demonstrated. The intended database revision and migration authority remain unverified; no intended schema or role changes were made. The Nebius runtime import failure, trusted execution receipts and seven-gate producer remain open; no live repair or M3/M4 acceptance is claimed. The next task is the session connection and authorized source acquisition, alongside independently testable gate-producer work.

## Authenticated fixture collection follow-up — 2026-10-27

This supersedes the missing-login/connection/source-read statements above. The
user authenticated as `Idk507` and connected repository
`6245e919-f084-4a83-8360-81a61305880d`, commit
`0ab2adbfec28bb2f3d13c3ddff38b412fcbc39f1`, with execution consent and explicit
`checkout/` access. Incident intake created run
`816556c3-4ed0-4c28-aa1b-2a00e4dd6031`. The command
`uv run --no-env-file python -m scripts.launch_authenticated_worker --run --env-file .env.worker --max-ticks 1`
exited 0, returning `PROCESSED` and `TRIAGING`. The persisted remote-service
source manifest has digest
`1db8615f99516b75140e55a25a0ff85c0ae0f9138f801af8d3e8c0014fec0246`;
it records `checkout/payments.py`, Git blob
`bda44d6d38f24469e508bef39921816b6884ae9d`, SHA256
`922db75d8a06e8d822e5efa70dc8a3c46860098b3e6d49dae943c5d88ecc064a`,
1820 bytes. The retained context digest is
`ed18fc2ac9441b7a60ec8e283c6b3b30d92da2767d621a965d0b09a357d54a1e`.
The original read selected only the source file; the test reference ended in a
period and was not selected. That manifest remains unchanged.

The incident selector now accepts a sentence-ending period without accepting
suffixes such as `.py.env` or `.py/extra`. The focused regression initially
failed (1 failed, 12 passed); after correction,
`uv run --no-env-file pytest -q tests/unit/test_context_selection.py --junitxml=docs/evidence/checkout-poc-incident-paths.xml`
exited 0 with 13 passed. Targeted Ruff check and format passed. A local
read-only evaluation against the actual grant and incident now selects both
`checkout/payments.py` and `tests/test_payments.py`. The loopback session API
was restarted to load the fix. This evaluation did not retroactively acquire
the test file or change the existing manifest. No inference, remote test
execution or publication occurred. Next: acquire the unchanged test through an
admitted new collection/materialization path and continue the durable triage
and runtime workflow; the Nebius image import/trust gap remains open.
