"""OpenShell adapter against a fake CLI; no process, Docker or network involved."""

import threading
from pathlib import Path

import pytest

from packages.contracts.sandbox import RunnerError
from services.runner.openshell import CliResult, OpenShellProvider, wsl_path
from services.runner.provider import ExecRequest, can_support_verified
from tests.contract.provider_conformance import (
    DIGEST,
    assert_provider_contract,
    spec,
)

TEMPLATES = {
    "EXTRACT_SOURCE_V1": ("true",),
    "PYTEST_FILES_MEASURED_V1": ("pytest-fake",),
}


class FakeCli:
    """Mimics only the observed `openshell sandbox ...` behaviour."""

    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self.sandboxes: dict[str, dict[str, bytes]] = {}
        self.exec_result = CliResult(0, b"ok")
        self.lock = threading.Lock()
        self.never_ready = False
        self.fail_creates = 0
        self.stdins: list[bytes | None] = []

    def __call__(self, argv, timeout, *, stdin=None):  # noqa: ANN001
        if argv[1] == "status":  # health probe: not part of the sandbox call log
            return CliResult(0, b"Status: Connected")
        with self.lock:
            self.calls.append(list(argv))
        verb = argv[2]
        if verb == "create":
            if self.fail_creates > 0:
                self.fail_creates -= 1
                return CliResult(255, b"boom")
            if not self.never_ready:
                with self.lock:
                    self.sandboxes[argv[argv.index("--name") + 1]] = {}
            return CliResult(0, b"")
        if verb == "list":
            with self.lock:
                rows = "".join(f"{n}  now  Ready\n" for n in self.sandboxes)
            return CliResult(0, b"NAME CREATED PHASE\n" + rows.encode())
        if verb == "upload":
            name, local, dest = argv[3], Path(argv[4]), argv[5]
            self.sandboxes[name][dest] = local.read_bytes()
            return CliResult(0, b"")
        if verb == "download":
            name, path, dest = argv[3], argv[4], Path(argv[5])
            if path not in self.sandboxes[name]:
                return CliResult(1, b"missing")
            (dest / Path(path).name).write_bytes(self.sandboxes[name][path])
            return CliResult(0, b"")
        if verb == "exec":
            self.stdins.append(stdin)
            return self.exec_result
        if verb == "delete":
            self.sandboxes.pop(argv[3], None)
            return CliResult(0, b"")
        raise AssertionError(argv)


def provider(cli: FakeCli, **kw) -> OpenShellProvider:  # noqa: ANN003
    return OpenShellProvider(
        image_ref="nvcr.io/nvidia/base/ubuntu",
        templates=TEMPLATES,
        run=cli,
        poll_seconds=0.01,
        ready_timeout_seconds=2.0,
        **kw,
    )


def test_meets_provider_contract():
    cli = FakeCli()
    assert_provider_contract(provider(cli))
    assert cli.sandboxes == {}  # everything destroyed


def test_origin_is_test_unless_remote_declared():
    assert provider(FakeCli()).origin == "TEST_TRANSPORT"
    assert not can_support_verified(provider(FakeCli()).origin)
    assert provider(FakeCli(), designated_remote=True).origin == "REMOTE_SERVICE"


def test_argv_is_pinned_by_digest_and_never_a_shell_string():
    cli = FakeCli()
    p = provider(cli, policy_path="/etc/rf/deny.yaml")
    handle = p.start(spec())
    p.execute(
        handle, ExecRequest(command_id="EXTRACT_SOURCE_V1", args=("/sandbox/a.py",))
    )
    create = next(c for c in cli.calls if c[2] == "create")
    assert f"nvcr.io/nvidia/base/ubuntu@{DIGEST}" in create
    assert "--policy" in create and create[-3] == "--" and create[-2] == "sleep"
    assert "--detach" in create and "--no-tty" in create
    exec_call = next(c for c in cli.calls if c[2] == "exec")
    assert exec_call[-2:] == [
        "true",
        "/sandbox/a.py",
    ]  # template then args, separate argv items
    assert all(isinstance(part, str) for call in cli.calls for part in call)
    p.destroy(handle)


def test_failure_timeout_truncation_and_unconfigured_command():
    cli = FakeCli()
    p = provider(cli)
    handle = p.start(spec(max_output_bytes=4))
    cli.exec_result = CliResult(3, b"123456789")
    failed = p.execute(handle, ExecRequest(command_id="PYTEST_FILES_MEASURED_V1"))
    assert failed.status == "FAILED" and failed.exit_code == 3
    assert failed.truncated and failed.output_bytes == 4
    cli.exec_result = CliResult(-1, b"", timed_out=True)
    timed = p.execute(handle, ExecRequest(command_id="EXTRACT_SOURCE_V1"))
    assert timed.status == "TIMEOUT" and timed.error_class == "TIMEOUT"
    bare = OpenShellProvider(image_ref="x/y", templates={}, run=cli, poll_seconds=0.01)
    h2 = bare.start(spec())
    denied = bare.execute(h2, ExecRequest(command_id="EXTRACT_SOURCE_V1"))
    assert denied.error_class == "COMMAND_NOT_CONFIGURED"
    bare.destroy(h2)
    p.destroy(handle)


def test_start_fails_closed_when_never_ready_and_cleans_up():
    cli = FakeCli()
    cli.never_ready = True
    p = OpenShellProvider(
        image_ref="x/y",
        templates=TEMPLATES,
        run=cli,
        poll_seconds=0.01,
        ready_timeout_seconds=0.2,
    )
    with pytest.raises(RunnerError, match="SANDBOX_NOT_READY"):
        p.start(spec())
    assert any(c[2] == "delete" for c in cli.calls)


@pytest.mark.parametrize(
    "bad", ["x@sha256:" + "a" * 64, "UP/Case", "a b", "x:", "x:a:b"]
)
def test_image_ref_must_be_a_bare_reference(bad):
    with pytest.raises(RunnerError, match="OPENSHELL_IMAGE_REF_INVALID"):
        OpenShellProvider(image_ref=bad, templates={})


def test_unknown_template_name_rejected():
    with pytest.raises(RunnerError, match="OPENSHELL_TEMPLATE_UNKNOWN"):
        OpenShellProvider(image_ref="x/y", templates={"RM_RF": ("rm",)})


def test_wsl_path_translation():
    assert wsl_path(Path("C:/Users/dhanu/x.txt")) == "/mnt/c/Users/dhanu/x.txt"
    assert wsl_path(Path("/tmp/a")) == "/tmp/a"


def test_wsl_unc_path_maps_to_distro_filesystem():
    assert wsl_path(Path("//wsl$/Ubuntu/tmp/rf-stage/a.py")) == "/tmp/rf-stage/a.py"


def test_tagged_image_ref_is_accepted_and_args_cannot_be_options():
    cli = FakeCli()
    p = OpenShellProvider(
        image_ref="replayforge/pytest-runner:0.1.0",
        templates=TEMPLATES,
        run=cli,
        poll_seconds=0.01,
    )
    handle = p.start(spec())
    create = next(c for c in cli.calls if c[2] == "create")
    assert f"replayforge/pytest-runner:0.1.0@{DIGEST}" in create
    for bad in (
        "-c",
        "--rootdir=/",
        "/etc/passwd",
        "/sandbox/..",
        "/sandbox/.x",
        "x y",
    ):
        denied = p.execute(
            handle, ExecRequest(command_id="PYTEST_FILES_MEASURED_V1", args=(bad,))
        )
        assert denied.status == "DENIED" and denied.error_class == "ARGUMENT_DENIED"
    with pytest.raises(RunnerError, match="ARTIFACT_NAME_DENIED"):
        p.upload(handle, "..", b"x")
    p.destroy(handle)


def test_real_style_template_uses_workdir_stdin_and_output_path():
    from services.runner.openshell import CommandTemplate

    cli = FakeCli()
    template = CommandTemplate(
        argv=(
            "py",
            "--",
        ),
        workdir="/workspace/repo",
        arg_ok=lambda a: a.endswith(".py"),
    )
    p = OpenShellProvider(
        image_ref="x/y",
        templates={
            "PYTEST_FILES_MEASURED_V1": template,
            "EXTRACT_SOURCE_V1": ("true",),
        },
        run=cli,
        poll_seconds=0.01,
    )
    handle = p.start(spec())
    missing = p.execute(
        handle, ExecRequest(command_id="EXTRACT_SOURCE_V1", stdin_artifact="src.tar")
    )
    assert missing.error_class == "STDIN_ARTIFACT_MISSING"
    p.upload(handle, "src.tar", b"TARBYTES")
    p.execute(
        handle, ExecRequest(command_id="EXTRACT_SOURCE_V1", stdin_artifact="src.tar")
    )
    assert cli.stdins[-1] == b"TARBYTES"
    p.execute(
        handle, ExecRequest(command_id="PYTEST_FILES_MEASURED_V1", args=("t/a.py",))
    )
    call = [c for c in cli.calls if c[2] == "exec"][-1]
    assert (
        "--workdir" in call and call[call.index("--workdir") + 1] == "/workspace/repo"
    )
    assert call[-3:] == ["py", "--", "t/a.py"]
    denied = p.execute(
        handle, ExecRequest(command_id="PYTEST_FILES_MEASURED_V1", args=("-c",))
    )
    assert denied.error_class == "ARGUMENT_DENIED"
    cli.sandboxes[handle.sandbox_id]["/sandbox/replayforge-result.xml"] = b"<xml/>"
    assert p.collect(handle, "replayforge-result.xml") == b"<xml/>"
    p.destroy(handle)


def test_start_waits_for_a_connected_gateway_and_fails_closed():
    class Down(FakeCli):
        def __call__(self, argv, timeout, *, stdin=None):  # noqa: ANN001
            if argv[1] == "status":
                return CliResult(1, b"connection refused")
            return super().__call__(argv, timeout, stdin=stdin)

    cli = Down()
    p = OpenShellProvider(
        image_ref="x/y",
        templates=TEMPLATES,
        run=cli,
        poll_seconds=0.01,
        ready_timeout_seconds=0.1,
    )
    with pytest.raises(RunnerError, match="OPENSHELL_GATEWAY_UNAVAILABLE"):
        p.start(spec())
    assert not any(c[2] == "create" for c in cli.calls)


def test_failed_create_is_retried_until_it_works_while_nothing_exists():
    cli = FakeCli()
    cli.fail_creates = 3
    p = provider(cli)
    handle = p.start(spec())
    assert sum(1 for c in cli.calls if c[2] == "create") == 4
    p.destroy(handle)


def test_create_that_never_works_fails_with_a_stable_code_and_cleans_up():
    cli = FakeCli()
    cli.fail_creates = 10**6
    p = OpenShellProvider(
        image_ref="x/y",
        templates=TEMPLATES,
        run=cli,
        poll_seconds=0.01,
        ready_timeout_seconds=0.3,
    )
    with pytest.raises(RunnerError, match="SANDBOX_CREATE_FAILED"):
        p.start(spec())
    assert any(c[2] == "delete" for c in cli.calls)
