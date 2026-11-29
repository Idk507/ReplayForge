"""NVIDIA OpenShell adapter behind the provider-neutral sandbox port.

Drives the ``openshell`` CLI with argv lists only (never a shell string). The
sandbox's main process is a long-lived ``sleep`` so the sandbox stays ``Ready``;
work arrives through fixed, deployment-supplied command templates. A local or WSL
gateway is a developer machine, so unless the operator declares a designated
remote host the origin is ``TEST_TRANSPORT`` and can never support VERIFIED.
"""

import hashlib
import logging
import os
import re
import subprocess
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PureWindowsPath
from typing import Literal, Protocol
from uuid import uuid4

from packages.contracts.sandbox import RunnerError
from packages.observability.logs import log_event
from services.runner.provider import (
    ALLOWED_COMMANDS,
    Artifact,
    ExecRequest,
    ExecResult,
    Origin,
    SandboxHandle,
    SandboxSpec,
)

# No leading dot: "." and ".." must never name an artifact or argument.
_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}$")
# Bare name with an optional tag; the immutable digest is appended by ``start``.
_IMAGE_REF = re.compile(r"^[a-z0-9][a-z0-9./_-]{0,200}(:[A-Za-z0-9_.-]{1,128})?$")
# Args may only name files under the workdir; a leading "-" can never be an option.
_ARG = re.compile(r"^/sandbox/[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}$")
# Windows needs a few system variables for wsl.exe to start; none carries a secret.
_ENV_ALLOW = (
    "PATH",
    "HOME",
    "LANG",
    "XDG_CONFIG_HOME",
    "XDG_RUNTIME_DIR",
    "SYSTEMROOT",
    "WINDIR",
    "USERPROFILE",
    "LOCALAPPDATA",
    "TEMP",
    "TMP",
)
WORKDIR = "/sandbox"


@dataclass(frozen=True)
class CliResult:
    """Outcome of one CLI call; stdout and stderr are merged and bounded."""

    returncode: int
    output: bytes
    timed_out: bool = False


class CliRunner(Protocol):
    """Runs one CLI call; ``stdin`` (if any) is piped to the remote command."""

    def __call__(
        self, argv: Sequence[str], timeout: float, *, stdin: bytes | None = None
    ) -> CliResult: ...


@dataclass(frozen=True)
class CommandTemplate:
    """Fixed argv plus the only argument shapes the deployment will append."""

    argv: tuple[str, ...]
    workdir: str | None = None
    env: tuple[tuple[str, str], ...] = ()
    arg_ok: Callable[[str], bool] = lambda a: _ARG.fullmatch(a) is not None


def wsl_path(path: Path) -> str:
    """Translate ``C:\\x\\y`` to ``/mnt/c/x/y`` for a CLI running inside WSL."""
    win = PureWindowsPath(path)
    if not win.drive:
        return path.as_posix()
    if win.drive.lower().startswith(("\\\\wsl$", "\\\\wsl.localhost")):
        # A UNC path into the distro's own filesystem: use it directly.
        return "/" + "/".join(win.parts[1:])
    return f"/mnt/{win.drive[0].lower()}/" + "/".join(win.parts[1:])


def _clean_env() -> dict[str, str]:
    """Pass only what the CLI needs; no credential variable crosses over."""
    return {k: os.environ[k] for k in _ENV_ALLOW if k in os.environ}


def subprocess_runner(prefix: Sequence[str] = ()) -> CliRunner:
    """Real runner: argv list, no shell, bounded time, scrubbed environment."""

    def run(
        argv: Sequence[str], timeout: float, *, stdin: bytes | None = None
    ) -> CliResult:
        try:
            done = subprocess.run(  # noqa: S603 - argv list, fixed binary
                [*prefix, *argv],
                capture_output=True,
                timeout=timeout,
                env=_clean_env(),
                stdin=subprocess.DEVNULL if stdin is None else None,
                input=stdin,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return CliResult(returncode=-1, output=b"", timed_out=True)
        except OSError:
            raise RunnerError("OPENSHELL_CLI_UNAVAILABLE") from None
        return CliResult(done.returncode, done.stdout + done.stderr)

    return run


class OpenShellProvider:
    """One OpenShell sandbox per ``start``; every call goes through the CLI."""

    def __init__(
        self,
        *,
        image_ref: str,
        templates: Mapping[str, tuple[str, ...] | CommandTemplate],
        run: CliRunner | None = None,
        designated_remote: bool = False,
        policy_path: str | None = None,
        policy_file: Path | None = None,
        cpu: str = "1",
        memory: str = "1Gi",
        ready_timeout_seconds: float = 90.0,
        poll_seconds: float = 1.0,
        local_path: Callable[[Path], str] = lambda p: p.as_posix(),
        stage_dir: Path | None = None,
    ) -> None:
        if not _IMAGE_REF.fullmatch(image_ref):
            raise RunnerError("OPENSHELL_IMAGE_REF_INVALID")
        if not set(templates) <= ALLOWED_COMMANDS:
            raise RunnerError("OPENSHELL_TEMPLATE_UNKNOWN")
        self._image_ref = image_ref
        self._templates = {
            k: v if isinstance(v, CommandTemplate) else CommandTemplate(tuple(v))
            for k, v in templates.items()
        }
        self._run = run or subprocess_runner()
        self._origin: Origin = (
            "REMOTE_SERVICE" if designated_remote else "TEST_TRANSPORT"
        )
        self._policy = policy_path
        self._policy_file = policy_file
        self._cpu, self._memory = cpu, memory
        self._ready_timeout = ready_timeout_seconds
        self._poll = poll_seconds
        self._local_path = local_path
        self._stage = stage_dir
        self._live: dict[str, _State] = {}

    @property
    def origin(self) -> Origin:
        return self._origin

    def _state(self, handle: SandboxHandle) -> "_State":
        state = self._live.get(handle.sandbox_id)
        if state is None or state.destroyed:
            raise RunnerError("SANDBOX_NOT_AVAILABLE")
        return state

    def start(self, spec: SandboxSpec) -> SandboxHandle:
        spec = SandboxSpec.model_validate(spec.model_dump())
        self._wait_for_gateway()
        name = f"rf-{uuid4().hex[:16]}"
        keepalive = str(spec.timeout_seconds * spec.max_commands + 120)
        argv = [
            "openshell", "sandbox", "create", "--name", name,
            "--from", f"{self._image_ref}@{spec.image_digest}",
            "--cpu", self._cpu, "--memory", self._memory,
            "--detach", "--no-tty",  # no client attachment to wait for or lose
        ]  # fmt: skip
        # A policy file is staged fresh for every start: a WSL restart wipes /tmp,
        # so a file staged earlier may silently be gone (every create then fails).
        policy_dir = self._tmp()
        remote_policy = self._policy
        if self._policy_file is not None:
            staged = Path(policy_dir.name) / "sandbox-policy.yaml"
            staged.write_bytes(self._policy_file.read_bytes())
            remote_policy = self._local_path(staged)
        if remote_policy:
            argv += ["--policy", remote_policy]
        argv += ["--", "sleep", keepalive]
        # With --detach `create` returns once the sandbox has started. A cold WSL
        # start leaves the gateway/engine refusing creates for several seconds, so
        # a failed create is retried until the ready deadline, but only while no
        # sandbox of this name exists (then nothing was created and retry is safe).
        deadline = time.monotonic() + self._ready_timeout
        attempt = 0
        while True:
            attempt += 1
            created = self._run(argv, self._ready_timeout)
            if created.returncode == 0 and not created.timed_out:
                break
            log_event(
                "openshell.create_failed",
                level=logging.WARNING,
                attempt=attempt,
                error_class=f"CREATE_RC_{created.returncode}",
            )
            if time.monotonic() >= deadline or self._phase(name) != "Absent":
                self._run(["openshell", "sandbox", "delete", name], 60.0)
                policy_dir.cleanup()
                raise RunnerError("SANDBOX_CREATE_FAILED")
            time.sleep(max(self._poll, 0.01) * 2)
        policy_dir.cleanup()
        state = _State(spec=spec)
        self._live[name] = state
        deadline = time.monotonic() + self._ready_timeout
        phase = "Absent"
        while time.monotonic() < deadline:
            phase = self._phase(name)
            if phase == "Ready":
                return SandboxHandle(
                    sandbox_id=name, origin=self._origin, image_digest=spec.image_digest
                )
            if phase in {"Error", "Failed", "Completed"}:
                break  # terminal before Ready; waiting longer cannot help
            time.sleep(self._poll)
        log_event(
            "openshell.not_ready",
            level=logging.WARNING,
            status=phase,
            duration_ms=int(self._ready_timeout * 1000),
        )
        self.destroy(
            SandboxHandle(
                sandbox_id=name, origin=self._origin, image_digest=spec.image_digest
            )
        )
        raise RunnerError("SANDBOX_NOT_READY")

    def _tmp(self) -> "tempfile.TemporaryDirectory[str]":
        """Scratch dir under the stage dir, re-created if a restart wiped it."""
        if self._stage is not None:
            self._stage.mkdir(parents=True, exist_ok=True)
        return tempfile.TemporaryDirectory(dir=self._stage)

    def _wait_for_gateway(self) -> None:
        """A cold WSL/gateway start can leave new sandboxes stuck in Provisioning."""
        deadline = time.monotonic() + self._ready_timeout
        while True:
            status = self._run(["openshell", "status"], 20.0)
            if b"Connected" in status.output:
                return
            if time.monotonic() >= deadline:
                raise RunnerError("OPENSHELL_GATEWAY_UNAVAILABLE")
            time.sleep(self._poll)

    def _phase(self, name: str) -> str:
        result = self._run(["openshell", "sandbox", "list"], 20.0)
        for line in result.output.decode("utf-8", "replace").splitlines():
            parts = line.split()
            if parts and parts[0] == name:
                return parts[-1]
        return "Absent"

    def upload(self, handle: SandboxHandle, name: str, data: bytes) -> Artifact:
        state = self._state(handle)
        if not _NAME.fullmatch(name) or not isinstance(data, bytes):
            raise RunnerError("ARTIFACT_NAME_DENIED")
        with self._tmp() as tmp:
            local = Path(tmp) / name
            local.write_bytes(data)
            result = self._run(
                ["openshell", "sandbox", "upload", handle.sandbox_id,
                 self._local_path(local), f"{WORKDIR}/{name}"],
                60.0,
            )  # fmt: skip
        if result.returncode != 0:
            raise RunnerError("ARTIFACT_UPLOAD_FAILED")
        state.files.add(name)
        state.data[name] = data
        return Artifact(
            name=name, sha256=hashlib.sha256(data).hexdigest(), size_bytes=len(data)
        )

    def execute(self, handle: SandboxHandle, request: ExecRequest) -> ExecResult:
        state = self._state(handle)
        now = datetime.now(UTC)
        template = self._templates.get(request.command_id)
        if request.command_id not in ALLOWED_COMMANDS:
            return self._result("DENIED", None, b"", False, now, "COMMAND_NOT_ALLOWED")
        if template is None:
            return self._result(
                "DENIED", None, b"", False, now, "COMMAND_NOT_CONFIGURED"
            )
        if not all(template.arg_ok(a) for a in request.args):
            return self._result("DENIED", None, b"", False, now, "ARGUMENT_DENIED")
        stdin: bytes | None = None
        if request.stdin_artifact is not None:
            stdin = state.data.get(request.stdin_artifact)
            if stdin is None:
                return self._result(
                    "DENIED", None, b"", False, now, "STDIN_ARTIFACT_MISSING"
                )
        if state.commands >= state.spec.max_commands:
            return self._result("DENIED", None, b"", False, now, "COMMAND_BUDGET")
        state.commands += 1
        timeout = state.spec.timeout_seconds
        argv = ["openshell", "sandbox", "exec", "-n", handle.sandbox_id]
        argv += ["--timeout", str(timeout)]
        if template.workdir is not None:
            argv += ["--workdir", template.workdir]
        for key, value in template.env:
            argv += ["--env", f"{key}={value}"]
        argv += ["--", *template.argv, *request.args]
        done = self._run(argv, timeout + 10.0, stdin=stdin)
        limit = state.spec.max_output_bytes
        output = done.output[:limit]
        truncated = len(done.output) > limit
        status: Literal["COMPLETED", "TIMEOUT", "FAILED"]
        if done.timed_out:
            status, code, error = "TIMEOUT", None, "TIMEOUT"
        elif done.returncode == 0:
            status, code, error = "COMPLETED", 0, None
        else:
            status, code, error = "FAILED", done.returncode, None
        return self._result(status, code, output, truncated, now, error)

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
            origin=self._origin,
            error_class=error_class,
        )

    def collect(self, handle: SandboxHandle, name: str) -> bytes:
        self._state(handle)
        if not _NAME.fullmatch(name):
            raise RunnerError("ARTIFACT_NAME_DENIED")
        with self._tmp() as tmp:
            result = self._run(
                ["openshell", "sandbox", "download", handle.sandbox_id,
                 f"{WORKDIR}/{name}",
                 self._local_path(Path(tmp))],
                60.0,
            )  # fmt: skip
            target = Path(tmp) / name
            if result.returncode != 0 or not target.is_file():
                raise RunnerError("ARTIFACT_NOT_FOUND")
            return target.read_bytes()

    def destroy(self, handle: SandboxHandle) -> None:
        state = self._live.get(handle.sandbox_id)
        if state is None or state.destroyed:
            return  # idempotent
        state.destroyed = True
        self._run(["openshell", "sandbox", "delete", handle.sandbox_id], 60.0)

    def close(self) -> None:
        """Destroy every sandbox this provider started (use in ``finally``)."""
        for sandbox_id, state in list(self._live.items()):
            if not state.destroyed:
                self.destroy(
                    SandboxHandle(
                        sandbox_id=sandbox_id,
                        origin=self._origin,
                        image_digest=state.spec.image_digest,
                    )
                )


@dataclass
class _State:
    spec: SandboxSpec
    commands: int = 0
    destroyed: bool = False

    def __post_init__(self) -> None:
        self.files: set[str] = set()
        self.data: dict[str, bytes] = {}
