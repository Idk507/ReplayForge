"""Opt-in live checks of the OpenShell adapter (WSL or Linux gateway).

Default mode runs only the shared contract probes with no-op command templates.
``--pytest`` additionally runs a tiny pytest fixture (one failing, one passing
test) inside the locally built runner image. No repository code, credentials or
paid services are involved. A local gateway is a developer machine, so results
carry origin TEST_TRANSPORT and are never VERIFIED evidence.
"""

import argparse
import json
import sys
from collections.abc import Mapping
from pathlib import Path

from services.runner.openshell import (
    OpenShellProvider,
    subprocess_runner,
    wsl_path,
)
from services.runner.provider import ExecRequest
from tests.contract.provider_conformance import assert_provider_contract, spec

IMAGE = "nvcr.io/nvidia/base/ubuntu"
# Digest observed at pull time, 2026-11-10 (see docs/sandbox-fallback-plan.md).
DIGEST = "sha256:fef8f2708dbb85fbfcba6503d805397d89d9210f375362ff3b9f7888eb297ca5"
# Locally built by images/pytest-runner/build.sh (manifest-list digest, 2026-11-10).
RUNNER_IMAGE = "replayforge/pytest-runner:0.1.0"
RUNNER_DIGEST = (
    "sha256:14b4ac7c9f3fc6178efbdbae63e55529ac8773fbe2c6effd616af2e6f9edf085"
)
PYTEST_TEMPLATE = ("python", "-m", "pytest", "-q", "-p", "no:cacheprovider")


def pytest_probe(provider: OpenShellProvider) -> dict[str, object]:
    """A failing test must fail, a passing one must pass; both inside the sandbox."""
    handle = provider.start(spec(RUNNER_DIGEST, timeout_seconds=60))
    try:
        provider.upload(handle, "test_bad.py", b"def test_bad():\n    assert 1 == 2\n")
        provider.upload(
            handle, "test_ok.py", b"def test_ok():\n    assert 1 + 1 == 2\n"
        )
        bad = provider.execute(
            handle,
            ExecRequest(
                command_id="PYTEST_FILES_MEASURED_V1", args=("/sandbox/test_bad.py",)
            ),
        )
        ok = provider.execute(
            handle,
            ExecRequest(
                command_id="PYTEST_FILES_MEASURED_V1", args=("/sandbox/test_ok.py",)
            ),
        )
    finally:
        provider.destroy(handle)
    assert bad.status == "FAILED" and bad.exit_code == 1, bad
    assert ok.status == "COMPLETED" and ok.exit_code == 0, ok
    return {
        "failing_test": {"status": bad.status, "exit_code": bad.exit_code},
        "passing_test": {"status": ok.status, "exit_code": ok.exit_code},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="required to run")
    parser.add_argument("--wsl-distro", help="run the CLI inside this WSL distro")
    parser.add_argument(
        "--pytest", action="store_true", help="also run the pytest fixture probe"
    )
    args = parser.parse_args()
    if not args.live:
        print(json.dumps({"status": "NOT_RUN", "reason": "LIVE_OPT_IN_REQUIRED"}))
        return 2
    prefix = ("wsl", "-d", args.wsl_distro, "--") if args.wsl_distro else ()
    stage = None
    if args.wsl_distro:
        # Stage through the distro's own filesystem; DrvFs (/mnt/c) corrupted content.
        # Forward slashes avoid backslash-escape mistakes; Windows accepts them in UNC.
        stage = Path("//wsl$/" + args.wsl_distro + "/tmp/rf-stage")
        stage.mkdir(exist_ok=True)

    def build(
        image: str, templates: Mapping[str, tuple[str, ...]]
    ) -> OpenShellProvider:
        return OpenShellProvider(
            image_ref=image,
            templates=templates,
            run=subprocess_runner(prefix),
            local_path=wsl_path if args.wsl_distro else (lambda p: p.as_posix()),
            stage_dir=stage,
        )

    inert = {"EXTRACT_SOURCE_V1": ("true",), "PYTEST_FILES_MEASURED_V1": ("true",)}
    provider = build(IMAGE, inert)
    report: dict[str, object] = {"origin": provider.origin}
    try:
        assert_provider_contract(provider, DIGEST)
        report["contract"] = {"status": "PASSED", "image": f"{IMAGE}@{DIGEST}"}
    finally:
        provider.close()
    if args.pytest:
        runner = build(
            RUNNER_IMAGE,
            {
                "EXTRACT_SOURCE_V1": ("true",),
                "PYTEST_FILES_MEASURED_V1": PYTEST_TEMPLATE,
            },
        )
        try:
            report["pytest"] = pytest_probe(runner)
        finally:
            runner.close()
    report["status"] = "PASSED"
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
