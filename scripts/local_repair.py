"""Opt-in local patch check of the checkout fixture in OpenShell sandboxes.

Baseline failure on the original source, then a candidate patch and a clean replay
in fresh sandboxes, with the fixture's oracle test as an extra check. The patch is
the repository-owned candidate fix (no model, no paid inference). ``--bad-patch``
uses a plausible but wrong fix that only the oracle can catch. Nothing runs on this
host; the result never advances a run, authorizes verification or opens a PR.
"""

import argparse
import difflib
import hashlib
import json
import sys
from pathlib import Path
from uuid import uuid4

from packages.contracts.repair import ReproductionProposal
from scripts.check_openshell import POLICY_FILE, RUNNER_DIGEST, RUNNER_IMAGE
from scripts.local_baseline import REPRO_SOURCE
from services.orchestrator.local_baseline import LocalBaselineInput
from services.orchestrator.local_repair import run_local_repair_check
from services.runner.baseline import FailureExpectation
from services.runner.checkout_benchmark import fixture_source
from services.runner.openshell import OpenShellProvider, subprocess_runner, wsl_path
from services.runner.openshell_templates import real_templates

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "benchmarks/candidates/checkout_retry/app/checkout.py"
ORACLE = ROOT / "benchmarks/fixtures/checkout_retry/oracle/test_checkout_oracle.py"
NL = chr(10)
# Dedupes by amount instead of checkout id: passes the retry test, breaks the oracle.
BAD_FIX = (
    "        if any(c.amount_cents == amount_cents for c in self.gateway.charges):"
    + NL
    + "            return"
    + NL
)
PATH_HEADER = NL.join(
    [
        "import pathlib",
        "import sys",
        "",
        "sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))",
        "",
    ]
)


def unified(path: str, old: str, new: str) -> str:
    body = "".join(
        difflib.unified_diff(
            old.splitlines(keepends=True),
            new.splitlines(keepends=True),
            f"a/{path}",
            f"b/{path}",
        )
    )
    return f"diff --git a/{path} b/{path}{NL}{body}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="required to run")
    parser.add_argument("--wsl-distro", help="run the CLI inside this WSL distro")
    parser.add_argument("--bad-patch", action="store_true", help="use a wrong fix")
    args = parser.parse_args()
    if not args.live:
        print(json.dumps({"status": "NOT_RUN", "reason": "LIVE_OPT_IN_REQUIRED"}))
        return 2
    source = fixture_source()
    if args.bad_patch:
        marker = "        self.gateway.charge(checkout_id, amount_cents)"
        fixed = source.replace(marker, BAD_FIX + marker)
    else:
        fixed = CANDIDATE.read_text(encoding="utf-8")
    diff = unified("app/checkout.py", source, fixed)
    oracle = (PATH_HEADER + ORACLE.read_text(encoding="utf-8")).encode()
    prefix = ("wsl", "-d", args.wsl_distro, "--") if args.wsl_distro else ()
    stage = (
        Path("//wsl$/" + args.wsl_distro + "/tmp/rf-stage") if args.wsl_distro else None
    )
    provider = OpenShellProvider(
        image_ref=RUNNER_IMAGE,
        templates=real_templates(),
        run=subprocess_runner(prefix),
        local_path=wsl_path if args.wsl_distro else (lambda p: p.as_posix()),
        stage_dir=stage,
        policy_file=POLICY_FILE,
    )
    item = LocalBaselineInput(
        run_id=uuid4(),
        repository_id=uuid4(),
        source_commit=hashlib.sha1(  # noqa: S324 - label only, not security
            source.encode(), usedforsecurity=False
        ).hexdigest(),
        source_files={"app/__init__.py": b"", "app/checkout.py": source.encode()},
        reproduction=ReproductionProposal(
            target_path="tests/test_checkout_retry.py",
            behavior="Retrying the same checkout must create exactly one charge.",
            failure_signature="DUPLICATE_CHARGE_DETECTED",
            test_source=REPRO_SOURCE,
        ),
        expectation=FailureExpectation(
            test_name="test_retry_does_not_create_a_second_charge",
            assertion_marker="DUPLICATE_CHARGE_DETECTED",
        ),
        image_digest=RUNNER_DIGEST,
    )
    try:
        observation = run_local_repair_check(
            provider,
            item,
            diff,
            extra_tests={"tests/test_checkout_oracle.py": oracle},
        )
    finally:
        provider.close()
    print(observation.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
