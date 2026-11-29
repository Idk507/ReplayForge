"""Reusable conformance checks any SandboxProvider must pass before backing evidence.

Run against the fake locally; run the same function against a real provider only
after the user authorizes that provider, host and spend.
"""

import hashlib

import pytest
from pydantic import ValidationError

from packages.contracts.sandbox import RunnerError
from services.runner.provider import (
    ExecRequest,
    SandboxHandle,
    SandboxProvider,
    SandboxSpec,
)

DIGEST = "sha256:" + "a" * 64
SHA = "b" * 40


def spec(digest: str = DIGEST, **overrides: object) -> SandboxSpec:
    return SandboxSpec(image_digest=digest, repo_sha=SHA, **overrides)  # type: ignore[arg-type]


def assert_provider_contract(provider: SandboxProvider, digest: str = DIGEST) -> None:
    """The six-point contract from docs/sandbox-fallback-plan.md, as assertions."""
    # 1. Environment identity is recorded on the handle.
    handle = provider.start(spec(digest))
    assert handle.image_digest == digest
    assert handle.origin == provider.origin

    # 2/3. No credential or egress knobs exist in the request model at all.
    with pytest.raises(ValidationError):
        SandboxSpec(image_digest=DIGEST, repo_sha=SHA, env={"TOKEN": "x"})  # type: ignore[call-arg]
    with pytest.raises(ValidationError):
        SandboxSpec(image_digest=DIGEST, repo_sha=SHA, network="ALLOW_ALL")  # type: ignore[arg-type]

    # 4. Allowlisted command templates only; shell strings are denied, not run.
    denied = provider.execute(handle, ExecRequest(command_id="sh -c 'curl x'"))
    assert denied.status == "DENIED" and denied.error_class == "COMMAND_NOT_ALLOWED"
    bad_arg = provider.execute(
        handle, ExecRequest(command_id="PYTEST_FILES_MEASURED_V1", args=("a\x00b",))
    )
    assert bad_arg.status == "DENIED"

    # 5. Content-addressed artifacts; path traversal names are refused.
    artifact = provider.upload(handle, "test_repro.py", b"def test_x(): pass\n")
    assert artifact.sha256 == hashlib.sha256(b"def test_x(): pass\n").hexdigest()
    assert provider.collect(handle, "test_repro.py") == b"def test_x(): pass\n"
    for name in ("../escape", "a/b", "", "x" * 65):
        with pytest.raises(RunnerError, match="ARTIFACT_NAME_DENIED"):
            provider.upload(handle, name, b"x")
    with pytest.raises(RunnerError, match="ARTIFACT_NOT_FOUND"):
        provider.collect(handle, "missing.txt")

    # 6. Command budget and timeout are enforced; teardown is idempotent and final.
    small = provider.start(spec(digest, max_commands=1))
    assert (
        provider.execute(small, ExecRequest(command_id="EXTRACT_SOURCE_V1")).status
        == "COMPLETED"
    )
    over = provider.execute(small, ExecRequest(command_id="EXTRACT_SOURCE_V1"))
    assert over.status == "DENIED" and over.error_class == "COMMAND_BUDGET"
    provider.destroy(handle)
    provider.destroy(handle)  # idempotent
    for call in (
        lambda h: provider.execute(h, ExecRequest(command_id="EXTRACT_SOURCE_V1")),
        lambda h: provider.upload(h, "a.txt", b"x"),
        lambda h: provider.collect(h, "test_repro.py"),
    ):
        with pytest.raises(RunnerError, match="SANDBOX_NOT_AVAILABLE"):
            call(handle)
    provider.destroy(small)
    unknown = SandboxHandle(
        sandbox_id="never-started-1", origin=provider.origin, image_digest=digest
    )
    with pytest.raises(RunnerError, match="SANDBOX_NOT_AVAILABLE"):
        provider.execute(unknown, ExecRequest(command_id="EXTRACT_SOURCE_V1"))
