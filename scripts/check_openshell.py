"""Opt-in inert conformance run of the OpenShell adapter (WSL or Linux gateway).

Runs only the contract probes with no-op command templates: no repository code,
credentials or paid services. A local gateway is a developer machine, so results
carry origin TEST_TRANSPORT and are never VERIFIED evidence.
"""

import argparse
import json
import sys
from pathlib import Path

from services.runner.openshell import OpenShellProvider, subprocess_runner, wsl_path
from tests.contract.provider_conformance import assert_provider_contract

IMAGE = "nvcr.io/nvidia/base/ubuntu"
# Digest observed at pull time, 2026-11-10 (see docs/sandbox-fallback-plan.md).
DIGEST = "sha256:fef8f2708dbb85fbfcba6503d805397d89d9210f375362ff3b9f7888eb297ca5"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="required to run")
    parser.add_argument("--wsl-distro", help="run the CLI inside this WSL distro")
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
    provider = OpenShellProvider(
        image_ref=IMAGE,
        templates={
            "EXTRACT_SOURCE_V1": ("true",),
            "PYTEST_FILES_MEASURED_V1": ("true",),
        },
        run=subprocess_runner(prefix),
        local_path=wsl_path if args.wsl_distro else (lambda p: p.as_posix()),
        stage_dir=stage,
    )
    try:
        assert_provider_contract(provider, DIGEST)
    finally:
        provider.close()
    print(
        json.dumps(
            {
                "status": "PASSED",
                "origin": provider.origin,
                "image": f"{IMAGE}@{DIGEST}",
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
