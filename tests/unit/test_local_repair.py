"""Local patch check: ordering, early stops, cleanup and the no-authority flags."""

import difflib
import hashlib
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from packages.contracts.repair import ReproductionProposal
from services.orchestrator.local_baseline import LocalBaselineInput
from services.orchestrator.local_repair import run_local_repair_check
from services.runner.baseline import FailureExpectation
from services.runner.provider import Artifact, ExecResult, SandboxHandle

DIGEST = "sha256:" + "a" * 64
OLD = "def total(a, b):\n    return a - b\n"
NEW = "def total(a, b):\n    return a + b\n"
TEST_SOURCE = (
    "from app.calc import total\n\n\n"
    "def test_total_adds():\n"
    "    assert total(1, 2) == 3, 'WRONG_TOTAL_RESULT'\n"
)


def junit(*cases: tuple[str, bool]) -> bytes:
    body = ""
    for name, ok in cases:
        inner = (
            ""
            if ok
            else '<failure message="AssertionError: WRONG_TOTAL_RESULT">x</failure>'
        )
        body += (
            f'<testcase classname="tests.test_calc" name="{name}">{inner}</testcase>'
        )
    failures = sum(not ok for _, ok in cases)
    return (
        f'<testsuites><testsuite name="pytest" errors="0" failures="{failures}" '
        f'skipped="0" tests="{len(cases)}">{body}</testsuite></testsuites>'
    ).encode()


BASE_FAIL = junit(("test_total_adds", False))
PASS1 = junit(("test_total_adds", True))
PASS2 = junit(("test_total_adds", True), ("test_extra", True))


def result(code: int) -> ExecResult:
    return ExecResult(
        status="COMPLETED" if code == 0 else "FAILED",
        exit_code=code,
        output_sha256=hashlib.sha256(b"o").hexdigest(),
        output_bytes=1,
        truncated=False,
        observed_at=datetime.now(UTC),
        origin="TEST_TRANSPORT",
    )


class Provider:
    """Each started sandbox consumes the next scripted (exit_code, junit) outcome."""

    origin = "TEST_TRANSPORT"

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.started = 0
        self.destroyed = 0
        self.archives: list[bytes] = []
        self._cur = None

    def start(self, spec):
        self._cur = self.outcomes[self.started]
        self.started += 1
        return SandboxHandle(
            sandbox_id=f"scripted-{self.started:04d}",
            origin=self.origin,
            image_digest=spec.image_digest,
        )

    def upload(self, handle, name, data):
        self.archives.append(data)
        return Artifact(
            name=name, sha256=hashlib.sha256(data).hexdigest(), size_bytes=len(data)
        )

    def execute(self, handle, request):
        if request.command_id == "EXTRACT_SOURCE_V1":
            return result(0)
        return result(self._cur[0])

    def collect(self, handle, name):
        return self._cur[1]

    def destroy(self, handle):
        self.destroyed += 1


def diff(path="app/calc.py", old=OLD, new=NEW):
    body = "".join(
        difflib.unified_diff(
            old.splitlines(keepends=True),
            new.splitlines(keepends=True),
            f"a/{path}",
            f"b/{path}",
        )
    )
    return f"diff --git a/{path} b/{path}\n{body}"


def item():
    return LocalBaselineInput(
        run_id=uuid4(),
        repository_id=uuid4(),
        source_commit="b" * 40,
        source_files={"app/__init__.py": b"", "app/calc.py": OLD.encode()},
        reproduction=ReproductionProposal(
            target_path="tests/test_calc.py",
            behavior="total must add its operands",
            failure_signature="WRONG_TOTAL_RESULT",
            test_source=TEST_SOURCE,
        ),
        expectation=FailureExpectation(
            test_name="test_total_adds", assertion_marker="WRONG_TOTAL_RESULT"
        ),
        image_digest=DIGEST,
    )


def test_baseline_candidate_and_clean_replay_pass_with_no_authority():
    p = Provider([(1, BASE_FAIL), (0, PASS1), (0, PASS1)])
    obs = run_local_repair_check(p, item(), diff())
    assert obs.status == "PATCH_REPLAY_PASSED"
    assert obs.baseline.status == "BASELINE_FAILURE_OBSERVED"
    assert obs.candidate.passed and obs.clean_replay.passed
    assert obs.candidate.archive_sha256 == obs.clean_replay.archive_sha256
    assert p.started == 3 and p.destroyed == 3
    assert obs.can_authorize_verification is False
    assert obs.can_open_pull_request is False
    assert obs.advances_run_state is False
    assert obs.patch_files == ("app/calc.py",)
    assert "return a + b" not in obs.model_dump_json()


def test_stops_when_baseline_failure_was_not_observed():
    p = Provider([(0, PASS1)])
    obs = run_local_repair_check(p, item(), diff())
    assert obs.status == "BASELINE_NOT_OBSERVED" and p.started == 1
    assert obs.candidate is None


@pytest.mark.parametrize(
    ("bad_diff", "reason"),
    [
        (
            diff("tests/test_calc.py", TEST_SOURCE, TEST_SOURCE + "# x\n"),
            "PATCH_TOUCHES_TESTS",
        ),
        (diff(old="def total(a, b):\n    return a * b\n"), "PATCH_APPLY_MISMATCH"),
        (diff("app/missing.py", OLD, NEW), "PATCH_APPLY_MISSING_FILE"),
        ("not a diff\n", "PATCH_FORMAT"),
    ],
)
def test_invalid_patches_never_reach_a_candidate_sandbox(bad_diff, reason):
    p = Provider([(1, BASE_FAIL)])
    obs = run_local_repair_check(p, item(), bad_diff)
    assert (obs.status, obs.reason) == ("INVALID_PATCH", reason)
    assert p.started == 1  # only the baseline ran


def test_failing_candidate_skips_the_replay():
    p = Provider([(1, BASE_FAIL), (1, BASE_FAIL)])
    obs = run_local_repair_check(p, item(), diff())
    assert (obs.status, obs.reason) == ("CANDIDATE_FAILED", "TESTS_FAILED")
    assert p.started == 2 and obs.clean_replay is None


def test_failing_clean_replay_is_reported():
    p = Provider([(1, BASE_FAIL), (0, PASS1), (1, BASE_FAIL)])
    obs = run_local_repair_check(p, item(), diff())
    assert obs.status == "CLEAN_REPLAY_FAILED"
    assert obs.candidate.passed and not obs.clean_replay.passed


def test_extra_tests_must_all_run_and_pass():
    extra = {"tests/test_extra.py": b"def test_extra():\n    assert True\n"}
    ok = run_local_repair_check(
        Provider([(1, BASE_FAIL), (0, PASS2), (0, PASS2)]),
        item(),
        diff(),
        extra_tests=extra,
    )
    assert ok.status == "PATCH_REPLAY_PASSED"
    short = run_local_repair_check(
        Provider([(1, BASE_FAIL), (0, PASS1)]), item(), diff(), extra_tests=extra
    )
    assert (short.status, short.reason) == ("CANDIDATE_FAILED", "TEST_COUNT_MISMATCH")


def test_passing_exit_with_a_hidden_failure_in_the_report_is_not_a_pass():
    sneaky = junit(("test_total_adds", False))  # exit code 0 but report says failure
    obs = run_local_repair_check(
        Provider([(1, BASE_FAIL), (0, sneaky)]), item(), diff()
    )
    assert (obs.status, obs.reason) == ("CANDIDATE_FAILED", "REPORT_NOT_CLEAN")
