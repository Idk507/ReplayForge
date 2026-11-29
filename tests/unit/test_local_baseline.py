"""Local baseline lane: classification, cleanup and the no-authority guarantees."""

import hashlib
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from packages.contracts.repair import ReproductionProposal
from packages.contracts.sandbox import RunnerError
from services.orchestrator.local_baseline import (
    LocalBaselineInput,
    run_local_baseline,
)
from services.runner.baseline import FailureExpectation
from services.runner.provider import (
    Artifact,
    ExecRequest,
    ExecResult,
    Origin,
    SandboxHandle,
    SandboxSpec,
)

DIGEST = "sha256:" + "a" * 64
TEST_SOURCE = (
    "def test_retry_creates_one_charge():\n"
    "    assert 2 == 1, 'DUPLICATE_CHARGE_DETECTED'\n"
)
FAILING = (
    b'<testsuites><testsuite name="pytest" errors="0" failures="1" skipped="0" '
    b'tests="1"><testcase classname="tests.test_checkout_retry" '
    b'name="test_retry_creates_one_charge"><failure message="AssertionError: '
    b'DUPLICATE_CHARGE_DETECTED">assert 2 == 1</failure></testcase></testsuite>'
    b"</testsuites>"
)


def result(status="COMPLETED", code=0, error=None) -> ExecResult:
    return ExecResult(
        status=status,
        exit_code=code,
        output_sha256=hashlib.sha256(b"x").hexdigest(),
        output_bytes=1,
        truncated=False,
        observed_at=datetime.now(UTC),
        origin="TEST_TRANSPORT",
        error_class=error,
    )


class ScriptedProvider:
    """Port implementation with scripted results; runs and executes nothing."""

    def __init__(
        self, extract=None, pytest_result=None, junit=FAILING, origin="TEST_TRANSPORT"
    ):
        self.origin: Origin = origin
        self.extract = extract or result()
        self.pytest_result = pytest_result or result("FAILED", 1)
        self.junit = junit
        self.calls: list[str] = []
        self.destroyed = 0
        self.raise_on = None
        self.uploaded: dict[str, bytes] = {}

    def start(self, spec: SandboxSpec) -> SandboxHandle:
        self.calls.append("start")
        return SandboxHandle(
            sandbox_id="scripted-0001",
            origin=self.origin,
            image_digest=spec.image_digest,
        )

    def upload(self, handle, name, data):
        self.uploaded[name] = data
        return Artifact(
            name=name, sha256=hashlib.sha256(data).hexdigest(), size_bytes=len(data)
        )

    def execute(self, handle, request: ExecRequest) -> ExecResult:
        self.calls.append(request.command_id)
        if self.raise_on == request.command_id:
            raise RunnerError("BOOM")
        return (
            self.extract
            if request.command_id == "EXTRACT_SOURCE_V1"
            else self.pytest_result
        )

    def collect(self, handle, name):
        if self.junit is None:
            raise RunnerError("ARTIFACT_NOT_FOUND")
        return self.junit

    def destroy(self, handle) -> None:
        self.destroyed += 1


def item(**overrides) -> LocalBaselineInput:
    base = dict(
        run_id=uuid4(),
        repository_id=uuid4(),
        source_commit="b" * 40,
        source_files={"app/__init__.py": b"", "app/checkout.py": b"X = 1\n"},
        reproduction=ReproductionProposal(
            target_path="tests/test_checkout_retry.py",
            behavior="A retried checkout must not create a second charge.",
            failure_signature="DUPLICATE_CHARGE_DETECTED",
            test_source=TEST_SOURCE,
        ),
        expectation=FailureExpectation(
            test_name="test_retry_creates_one_charge",
            assertion_marker="DUPLICATE_CHARGE_DETECTED",
        ),
        image_digest=DIGEST,
    )
    base.update(overrides)
    return LocalBaselineInput(**base)


def test_matching_failure_is_observed_but_grants_no_authority():
    provider = ScriptedProvider()
    observation = run_local_baseline(provider, item())
    assert observation.status == "BASELINE_FAILURE_OBSERVED"
    assert observation.evidence_origin == "TEST_TRANSPORT"
    assert observation.can_authorize_verification is False
    assert observation.advances_run_state is False
    assert [s.name for s in observation.steps] == ["EXTRACT", "PYTEST"]
    assert provider.calls == ["start", "EXTRACT_SOURCE_V1", "PYTEST_FILES_MEASURED_V1"]
    assert provider.destroyed == 1
    dumped = observation.model_dump_json()
    assert TEST_SOURCE not in dumped and "assert 2 == 1" not in dumped


def test_remote_origin_still_cannot_authorize_or_advance():
    observation = run_local_baseline(ScriptedProvider(origin="REMOTE_SERVICE"), item())
    assert observation.evidence_origin == "REMOTE_SERVICE"
    assert observation.can_authorize_verification is False
    assert observation.advances_run_state is False


@pytest.mark.parametrize(
    ("provider", "status", "reason"),
    [
        (
            ScriptedProvider(pytest_result=result("COMPLETED", 0)),
            "INVALID_REPRODUCTION",
            "TEST_PASSED_ON_BASELINE",
        ),
        (
            ScriptedProvider(pytest_result=result("FAILED", 4), junit=None),
            "INVALID_REPRODUCTION",
            "NO_JUNIT_REPORT",
        ),
        (
            ScriptedProvider(
                junit=FAILING.replace(b"DUPLICATE_CHARGE_DETECTED", b"OTHER_THING")
            ),
            "INVALID_REPRODUCTION",
            "NO_EXPECTED_ASSERTION",
        ),
        (ScriptedProvider(junit=b"<not xml"), "INCONCLUSIVE", "INVALID_XML"),
        (
            ScriptedProvider(extract=result("FAILED", 1)),
            "INCONCLUSIVE",
            "EXTRACT_FAILED",
        ),
        (
            ScriptedProvider(pytest_result=result("TIMEOUT", None, "TIMEOUT")),
            "INCONCLUSIVE",
            "PYTEST_NOT_COMPLETED",
        ),
    ],
)
def test_classification_never_overclaims(provider, status, reason):
    observation = run_local_baseline(provider, item())
    assert (observation.status, observation.reason) == (status, reason)
    assert provider.destroyed == 1


def test_failed_extract_does_not_run_pytest():
    provider = ScriptedProvider(extract=result("FAILED", 1))
    run_local_baseline(provider, item())
    assert "PYTEST_FILES_MEASURED_V1" not in provider.calls


def test_sandbox_is_destroyed_when_a_step_raises():
    provider = ScriptedProvider()
    provider.raise_on = "PYTEST_FILES_MEASURED_V1"
    with pytest.raises(RunnerError, match="BOOM"):
        run_local_baseline(provider, item())
    assert provider.destroyed == 1


def test_test_file_is_added_unchanged_and_collisions_are_refused():
    provider = ScriptedProvider()
    run_local_baseline(provider, item())
    assert len(provider.uploaded["source.tar"]) > 0
    with pytest.raises(RunnerError, match="BASELINE_TEST_PATH_COLLISION"):
        run_local_baseline(
            ScriptedProvider(),
            item(source_files={"tests/test_checkout_retry.py": b"x"}),
        )
    with pytest.raises(RunnerError, match="BASELINE_SOURCE_PATH_DENIED"):
        run_local_baseline(ScriptedProvider(), item(source_files={"../x.py": b"x"}))
    with pytest.raises(
        RunnerError, match="S_SOURCE_ARCHIVE_LIMIT|BASELINE_SOURCE_TOO_LARGE"
    ):
        run_local_baseline(
            ScriptedProvider(), item(source_files={"big.py": b"x" * 70000})
        )
