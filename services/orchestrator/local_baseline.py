"""Local baseline lane over the provider-neutral sandbox port.

Runs the reproduction test on the original source and classifies the JUnit result
with the existing ``inspect_baseline`` rules. This lane is deliberately NOT the
durable baseline pipeline: that pipeline requires signed ``REMOTE_SERVICE``
receipts before a run may reach PATCHING, and a laptop OpenShell gateway cannot
provide them. The observation produced here is unauthenticated development
evidence: it never advances run state and never authorizes verification.
"""

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from packages.contracts.execution import (
    TestCommandPlan,
    TestCommandRequest,
    pytest_argv,
)
from packages.contracts.repair import ReproductionProposal
from packages.contracts.sandbox import RunnerError
from packages.observability.logs import log_event, timed
from packages.policies.repository import safe_tree_path
from services.runner.baseline import FailureExpectation, inspect_baseline
from services.runner.provider import (
    ExecRequest,
    ExecResult,
    Origin,
    SandboxProvider,
    SandboxSpec,
)
from services.runner.source_archive import pack_files

_ARCHIVE_LIMIT = 65536
_JUNIT = "replayforge-result.xml"


@dataclass(frozen=True)
class LocalBaselineInput:
    """Trusted caller input; ``source_files`` are the original, unmodified bytes."""

    run_id: UUID
    repository_id: UUID
    source_commit: str
    source_files: Mapping[str, bytes]
    reproduction: ReproductionProposal
    expectation: FailureExpectation
    image_digest: str


class StepRecord(BaseModel):
    """Outcome of one sandbox step; output is represented by its hash only."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    name: Literal["EXTRACT", "PYTEST"]
    status: Literal["COMPLETED", "TIMEOUT", "DENIED", "FAILED"]
    exit_code: int | None
    output_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    error_class: str | None = None


class LocalBaselineObservation(BaseModel):
    """Unauthenticated development observation; never evidence for VERIFIED."""

    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)
    schema_version: Literal["1.0"] = "1.0"
    status: Literal["BASELINE_FAILURE_OBSERVED", "INVALID_REPRODUCTION", "INCONCLUSIVE"]
    reason: str
    evidence_origin: Origin
    can_authorize_verification: Literal[False] = False
    advances_run_state: Literal[False] = False
    run_id: UUID
    source_commit: str
    image_digest: str
    source_archive_sha256: str
    test_sha256: str
    junit_sha256: str | None
    steps: tuple[StepRecord, ...]
    observed_at: AwareDatetime
    trace_id: UUID


def _record(name: Literal["EXTRACT", "PYTEST"], result: ExecResult) -> StepRecord:
    return StepRecord(
        name=name,
        status=result.status,
        exit_code=result.exit_code,
        output_sha256=result.output_sha256,
        error_class=result.error_class,
    )


def _archive(item: LocalBaselineInput) -> bytes:
    """Original source plus the unchanged reproduction test; bounded and checked."""
    files = dict(item.source_files)
    target = item.reproduction.target_path
    if target in files:
        raise RunnerError("BASELINE_TEST_PATH_COLLISION")
    if any(
        not safe_tree_path(path) or not isinstance(body, bytes)
        for path, body in files.items()
    ):
        raise RunnerError("BASELINE_SOURCE_PATH_DENIED")
    files[target] = item.reproduction.test_source.encode("utf-8")
    archive = pack_files(files)
    if len(archive) > _ARCHIVE_LIMIT:
        raise RunnerError("BASELINE_SOURCE_TOO_LARGE")
    return archive


@dataclass(frozen=True)
class SandboxRun:
    """What one fresh sandbox produced; raw output is never retained."""

    steps: tuple[StepRecord, ...]
    pytest_result: ExecResult | None
    junit: bytes | None


def run_tests_in_fresh_sandbox(
    provider: SandboxProvider,
    *,
    image_digest: str,
    source_commit: str,
    archive: bytes,
    test_paths: tuple[str, ...],
    run_id: UUID,
    trace_id: UUID,
    timeout_seconds: int = 60,
) -> SandboxRun:
    """Extract the archive and run pytest on ``test_paths``; always destroy."""
    steps: list[StepRecord] = []
    junit: bytes | None = None
    pytest_result: ExecResult | None = None
    spec = SandboxSpec(
        image_digest=image_digest,
        repo_sha=source_commit,
        timeout_seconds=timeout_seconds,
        max_commands=2,
    )
    handle = provider.start(spec)
    try:
        with timed("baseline.local.run", run_id=run_id, trace_id=trace_id):
            provider.upload(handle, "source.tar", archive)
            extract = provider.execute(
                handle,
                ExecRequest(
                    command_id="EXTRACT_SOURCE_V1", stdin_artifact="source.tar"
                ),
            )
            steps.append(_record("EXTRACT", extract))
            if extract.status == "COMPLETED":
                pytest_result = provider.execute(
                    handle,
                    ExecRequest(command_id="PYTEST_FILES_MEASURED_V1", args=test_paths),
                )
                steps.append(_record("PYTEST", pytest_result))
                if pytest_result.exit_code in {0, 1}:
                    try:
                        junit = provider.collect(handle, _JUNIT)
                    except RunnerError:
                        junit = None
    finally:
        provider.destroy(handle)
    return SandboxRun(tuple(steps), pytest_result, junit)


def run_local_baseline(
    provider: SandboxProvider, item: LocalBaselineInput
) -> LocalBaselineObservation:
    """Extract, run the one reproduction test, classify; always destroy the sandbox."""
    archive = _archive(item)
    test_digest = "sha256:" + item.reproduction.test_source_sha256()
    request = TestCommandRequest(
        run_id=item.run_id,
        repository_id=item.repository_id,
        source_commit=item.source_commit,
        source_manifest_ref="sha256:" + hashlib.sha256(archive).hexdigest(),
        reproduction_test_ref=test_digest,
        image_digest=item.image_digest,
        phase="BASELINE",
        reproduction_path=item.reproduction.target_path,
        test_paths=(item.reproduction.target_path,),
    )
    trace_id = uuid4()
    plan = TestCommandPlan(
        command_id="PYTEST_FILES_MEASURED_V1",
        request=request,
        argv=pytest_argv(request, no_bytecode=True),
        observed_at=datetime.now(UTC),
        trace_id=trace_id,
    )
    log_event("baseline.local.start", run_id=item.run_id, trace_id=trace_id)
    ran = run_tests_in_fresh_sandbox(
        provider,
        image_digest=item.image_digest,
        source_commit=item.source_commit,
        archive=archive,
        test_paths=(item.reproduction.target_path,),
        run_id=item.run_id,
        trace_id=trace_id,
        timeout_seconds=plan.timeout_seconds,
    )
    steps, junit, pytest_result = list(ran.steps), ran.junit, ran.pytest_result
    extract_status = ran.steps[0].status
    status, reason = _classify(plan, extract_status, pytest_result, junit, item)
    log_event(
        "baseline.local.done", run_id=item.run_id, trace_id=trace_id, status=status
    )
    return LocalBaselineObservation(
        status=status,
        reason=reason,
        evidence_origin=provider.origin,
        run_id=item.run_id,
        source_commit=item.source_commit,
        image_digest=item.image_digest,
        source_archive_sha256=hashlib.sha256(archive).hexdigest(),
        test_sha256=item.reproduction.test_source_sha256(),
        junit_sha256=None if junit is None else hashlib.sha256(junit).hexdigest(),
        steps=tuple(steps),
        observed_at=datetime.now(UTC),
        trace_id=trace_id,
    )


def _classify(
    plan: TestCommandPlan,
    extract_status: str,
    pytest_result: ExecResult | None,
    junit: bytes | None,
    item: LocalBaselineInput,
) -> tuple[
    Literal["BASELINE_FAILURE_OBSERVED", "INVALID_REPRODUCTION", "INCONCLUSIVE"], str
]:
    """Never claim a baseline failure unless the report matches the expectation."""
    if extract_status != "COMPLETED":
        return "INCONCLUSIVE", "EXTRACT_FAILED"
    if pytest_result is None or pytest_result.status in {"TIMEOUT", "DENIED"}:
        return "INCONCLUSIVE", "PYTEST_NOT_COMPLETED"
    if pytest_result.exit_code == 0:
        return "INVALID_REPRODUCTION", "TEST_PASSED_ON_BASELINE"
    if junit is None:
        return "INVALID_REPRODUCTION", "NO_JUNIT_REPORT"
    inspected = inspect_baseline(
        plan,
        junit,
        "sha256:" + hashlib.sha256(junit).hexdigest(),
        exit_code=pytest_result.exit_code
        if pytest_result.exit_code is not None
        else -1,
        expected=item.expectation,
    )
    if inspected.status == "MATCHED_ASSERTION":
        return "BASELINE_FAILURE_OBSERVED", inspected.reason
    if inspected.status == "INVALID_REPRODUCTION":
        return "INVALID_REPRODUCTION", inspected.reason
    return "INCONCLUSIVE", inspected.reason
