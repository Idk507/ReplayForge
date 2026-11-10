"""Provider-neutral sandbox port plus a labelled, in-memory fake.

The port is the replaceable boundary described in docs/sandbox-fallback-plan.md.
It carries no provider SDK types, so Nebius, NVIDIA OpenShell or a managed
microVM can sit behind it. Nothing here starts real compute: the fake never runs
code, and its ``TEST_TRANSPORT`` origin can never support a VERIFIED verdict.
"""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal, Protocol
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.sandbox import RunnerError

Origin = Literal["TEST_TRANSPORT", "REMOTE_SERVICE"]

# Only fixed command templates exist; a model can never compose a shell string.
ALLOWED_COMMANDS = frozenset({"EXTRACT_SOURCE_V1", "PYTEST_FILES_MEASURED_V1"})
_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}$")
_MAX_COMMANDS = 20  # AGENTS.md default sandbox-command budget


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)


class SandboxSpec(_Model):
    """Immutable request. No env/credential field exists by design."""

    image_digest: str = Field(pattern=r"^sha256:[a-f0-9]{64}$")
    repo_sha: str = Field(pattern=r"^[a-f0-9]{40}$")
    network: Literal["DENY_ALL"] = "DENY_ALL"
    timeout_seconds: int = Field(ge=1, le=900, default=300)
    max_output_bytes: int = Field(ge=1, le=1_048_576, default=65_536)
    max_commands: int = Field(ge=1, le=_MAX_COMMANDS, default=_MAX_COMMANDS)


class SandboxHandle(_Model):
    sandbox_id: str = Field(pattern=r"^[A-Za-z0-9_.-]{8,64}$")
    origin: Origin
    image_digest: str


class ExecRequest(_Model):
    command_id: str
    args: tuple[str, ...] = Field(default=(), max_length=8)
    # Name of a previously uploaded artifact whose bytes become the command's stdin.
    stdin_artifact: str | None = Field(default=None, pattern=_NAME.pattern)


class Artifact(_Model):
    name: str = Field(pattern=_NAME.pattern)
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    size_bytes: int = Field(ge=0)


class ExecResult(_Model):
    status: Literal["COMPLETED", "TIMEOUT", "DENIED", "FAILED"]
    exit_code: int | None
    output_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    output_bytes: int = Field(ge=0)
    truncated: bool
    observed_at: datetime
    origin: Origin
    error_class: str | None = None


class SandboxProvider(Protocol):
    """Contract every provider must satisfy (see the six-point list in the plan)."""

    @property
    def origin(self) -> Origin: ...

    def start(self, spec: SandboxSpec) -> SandboxHandle: ...

    def upload(self, handle: SandboxHandle, name: str, data: bytes) -> Artifact: ...

    def execute(self, handle: SandboxHandle, request: ExecRequest) -> ExecResult: ...

    def collect(self, handle: SandboxHandle, name: str) -> bytes: ...

    def destroy(self, handle: SandboxHandle) -> None:
        """Idempotent forced teardown; calls after it must fail closed."""


def can_support_verified(origin: Origin) -> bool:
    """Only a real remote service may back VERIFIED evidence."""
    return origin == "REMOTE_SERVICE"


@dataclass(frozen=True)
class FakeOutcome:
    """Scripted result for one command id; nothing is ever executed."""

    exit_code: int = 0
    output: bytes = b""
    duration_seconds: int = 1


@dataclass
class _Live:
    spec: SandboxSpec
    files: dict[str, bytes]
    commands: int = 0
    destroyed: bool = False


class FakeSandboxProvider:
    """Deterministic test double. Labelled ``TEST_TRANSPORT``; never real compute."""

    origin: Origin = "TEST_TRANSPORT"

    def __init__(self, outcomes: Mapping[str, FakeOutcome] | None = None) -> None:
        self._outcomes = dict(outcomes or {})
        self._live: dict[str, _Live] = {}

    def start(self, spec: SandboxSpec) -> SandboxHandle:
        spec = SandboxSpec.model_validate(spec.model_dump())
        sandbox_id = f"fake-{uuid4().hex[:16]}"
        self._live[sandbox_id] = _Live(spec=spec, files={})
        return SandboxHandle(
            sandbox_id=sandbox_id, origin=self.origin, image_digest=spec.image_digest
        )

    def _get(self, handle: SandboxHandle) -> _Live:
        live = self._live.get(handle.sandbox_id)
        if live is None or live.destroyed:
            raise RunnerError("SANDBOX_NOT_AVAILABLE")
        return live

    def upload(self, handle: SandboxHandle, name: str, data: bytes) -> Artifact:
        live = self._get(handle)
        if not _NAME.fullmatch(name) or not isinstance(data, bytes):
            raise RunnerError("ARTIFACT_NAME_DENIED")
        live.files[name] = data
        return Artifact(
            name=name, sha256=hashlib.sha256(data).hexdigest(), size_bytes=len(data)
        )

    def execute(self, handle: SandboxHandle, request: ExecRequest) -> ExecResult:
        live = self._get(handle)
        now = datetime.now(UTC)
        if request.command_id not in ALLOWED_COMMANDS:
            return self._result("DENIED", None, b"", False, now, "COMMAND_NOT_ALLOWED")
        if any("\x00" in a or len(a) > 256 for a in request.args):
            return self._result("DENIED", None, b"", False, now, "ARGUMENT_DENIED")
        if live.commands >= live.spec.max_commands:
            return self._result("DENIED", None, b"", False, now, "COMMAND_BUDGET")
        if request.stdin_artifact is not None and (
            request.stdin_artifact not in live.files
        ):
            return self._result(
                "DENIED", None, b"", False, now, "STDIN_ARTIFACT_MISSING"
            )
        live.commands += 1
        outcome = self._outcomes.get(request.command_id, FakeOutcome())
        if outcome.duration_seconds > live.spec.timeout_seconds:
            return self._result("TIMEOUT", None, b"", False, now, "TIMEOUT")
        limit = live.spec.max_output_bytes
        truncated = len(outcome.output) > limit
        status: Literal["COMPLETED", "FAILED"] = (
            "COMPLETED" if outcome.exit_code == 0 else "FAILED"
        )
        return self._result(
            status, outcome.exit_code, outcome.output[:limit], truncated, now, None
        )

    def _result(
        self,
        status: Literal["COMPLETED", "TIMEOUT", "DENIED", "FAILED"],
        exit_code: int | None,
        output: bytes,
        truncated: bool,
        observed_at: datetime,
        error_class: str | None,
    ) -> ExecResult:
        return ExecResult(
            status=status,
            exit_code=exit_code,
            output_sha256=hashlib.sha256(output).hexdigest(),
            output_bytes=len(output),
            truncated=truncated,
            observed_at=observed_at,
            origin=self.origin,
            error_class=error_class,
        )

    def collect(self, handle: SandboxHandle, name: str) -> bytes:
        live = self._get(handle)
        if name not in live.files:
            raise RunnerError("ARTIFACT_NOT_FOUND")
        return live.files[name]

    def destroy(self, handle: SandboxHandle) -> None:
        live = self._live.get(handle.sandbox_id)
        if live is not None:
            live.destroyed = True
            live.files.clear()
