"""Opt-in local baseline of the checkout incident fixture in an OpenShell sandbox.

Runs the repository-owned synthetic checkout fixture (original source, verified by
hash) plus a reproduction test through the real extractor and pytest templates and
prints the unauthenticated observation. Nothing is executed on this host, no
credentials or paid services are involved, and the result never advances a run or
authorizes verification (origin TEST_TRANSPORT unless a designated remote host is
declared, which this script never does).
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from uuid import uuid4

from packages.contracts.repair import ReproductionProposal
from scripts.check_openshell import POLICY_FILE, RUNNER_DIGEST, RUNNER_IMAGE
from services.orchestrator.local_baseline import LocalBaselineInput, run_local_baseline
from services.runner.baseline import FailureExpectation
from services.runner.checkout_benchmark import fixture_source
from services.runner.openshell import OpenShellProvider, subprocess_runner, wsl_path
from services.runner.openshell_templates import real_templates

NL = chr(10)
# Isolated mode (-I) removes the working directory from sys.path, so the test adds
# the repository root itself; a model-written reproduction needs the same.
REPRO_SOURCE = NL.join(
    [
        "import pathlib",
        "import sys",
        "",
        "sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))",
        "from app.checkout import CheckoutGateway, CheckoutService  # noqa: E402",
        "",
        "",
        "def test_retry_does_not_create_a_second_charge():",
        "    gateway = CheckoutGateway()",
        "    service = CheckoutService(gateway)",
        '    service.complete("checkout-42", 1999)',
        '    service.complete("checkout-42", 1999)',
        '    assert len(gateway.charges) == 1, "DUPLICATE_CHARGE_DETECTED"',
        "",
    ]
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="required to run")
    parser.add_argument("--wsl-distro", help="run the CLI inside this WSL distro")
    parser.add_argument(
        "--fixed", action="store_true", help="control: patch the defect first"
    )
    args = parser.parse_args()
    if not args.live:
        print(json.dumps({"status": "NOT_RUN", "reason": "LIVE_OPT_IN_REQUIRED"}))
        return 2
    source = fixture_source()  # raises if the fixture bytes changed
    if args.fixed:
        # Control run: an idempotent gateway must make the same test pass.
        source = source.replace(
            "        self.charges.append(Charge(checkout_id, amount_cents))",
            "        if all(c.checkout_id != checkout_id for c in self.charges):"
            + NL
            + "            self.charges.append(Charge(checkout_id, amount_cents))",
        )
    prefix = ("wsl", "-d", args.wsl_distro, "--") if args.wsl_distro else ()
    stage = None
    if args.wsl_distro:
        stage = Path("//wsl$/" + args.wsl_distro + "/tmp/rf-stage")
        stage.mkdir(exist_ok=True)
    provider = OpenShellProvider(
        image_ref=RUNNER_IMAGE,
        templates=real_templates(),
        run=subprocess_runner(prefix),
        local_path=wsl_path if args.wsl_distro else (lambda p: p.as_posix()),
        stage_dir=stage,
        policy_file=POLICY_FILE,
    )
    proposal = ReproductionProposal(
        target_path="tests/test_checkout_retry.py",
        behavior="Retrying the same checkout must create exactly one charge.",
        failure_signature="DUPLICATE_CHARGE_DETECTED",
        test_source=REPRO_SOURCE,
    )
    try:
        observation = run_local_baseline(
            provider,
            LocalBaselineInput(
                run_id=uuid4(),
                repository_id=uuid4(),
                source_commit=hashlib.sha1(  # noqa: S324 - label only, not security
                    source.encode(), usedforsecurity=False
                ).hexdigest(),
                source_files={
                    "app/__init__.py": b"",
                    "app/checkout.py": source.encode(),
                },
                reproduction=proposal,
                expectation=FailureExpectation(
                    test_name="test_retry_does_not_create_a_second_charge",
                    assertion_marker="DUPLICATE_CHARGE_DETECTED",
                ),
                image_digest=RUNNER_DIGEST,
            ),
        )
    finally:
        provider.close()
    print(observation.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
