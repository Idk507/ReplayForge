"""Local patch check: baseline, candidate and clean replay over the sandbox port.

Continues the local lane in ``local_baseline``. Three fresh sandboxes: (1) the
baseline failure on original source, (2) the candidate patch passes the unchanged
reproduction test (plus optional extra tests), (3) a clean replay rebuilt
independently reproduces the candidate archive byte for byte and passes again.

This is unauthenticated development evidence. It never advances a run, never
authorizes verification and can never support opening a pull request: the durable
pipeline requires signed ``REMOTE_SERVICE`` receipts, and this lane has none.
"""

import hashlib
from collections.abc import Mapping
from dataclasses import replace
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID, uuid4
from xml.etree import ElementTree as ET

from pydantic import AwareDatetime, BaseModel, ConfigDict

from packages.contracts.sandbox import RunnerError
from packages.observability.logs import log_event
from services.orchestrator.local_baseline import (
    LocalBaselineInput,
    LocalBaselineObservation,
    SandboxRun,
    StepRecord,
    run_local_baseline,
    run_tests_in_fresh_sandbox,
)
from services.runner.baseline import ReportInvalid, junit_cases
from services.runner.patch_apply import apply_unified_diff
from services.runner.patches import PatchDenied, diff_summary
from services.runner.provider import Origin, SandboxProvider
from services.runner.source_archive import pack_files

Status = Literal[
    "PATCH_REPLAY_PASSED",
    "INVALID_PATCH",
    "BASELINE_NOT_OBSERVED",
    "CANDIDATE_FAILED",
    "CLEAN_REPLAY_FAILED",
    "INCONCLUSIVE",
]


class PhaseObservation(BaseModel):
    """One test phase; counts come from a strictly parsed JUnit report."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    name: Literal["CANDIDATE", "CLEAN_REPLAY"]
    passed: bool
    reason: str
    archive_sha256: str
    junit_sha256: str | None
    tests: int
    steps: tuple[StepRecord, ...]


class LocalRepairObservation(BaseModel):
    """Unauthenticated development observation; never evidence for VERIFIED or a PR."""

    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)
    schema_version: Literal["1.0"] = "1.0"
    status: Status
    reason: str
    evidence_origin: Origin
    can_authorize_verification: Literal[False] = False
    can_open_pull_request: Literal[False] = False
    advances_run_state: Literal[False] = False
    run_id: UUID
    source_commit: str
    image_digest: str
    patch_sha256: str
    patch_files: tuple[str, ...]
    baseline: LocalBaselineObservation
    candidate: PhaseObservation | None
    clean_replay: PhaseObservation | None
    observed_at: AwareDatetime
    trace_id: UUID


def _phase(
    name: Literal["CANDIDATE", "CLEAN_REPLAY"],
    ran: SandboxRun,
    archive: bytes,
    expected_tests: int,
) -> PhaseObservation:
    """Pass only on exit 0 and a strict report with exactly the expected clean cases."""
    reason, passed, tests = "OK", False, 0
    result = ran.pytest_result
    if ran.steps[0].status != "COMPLETED":
        reason = "EXTRACT_FAILED"
    elif result is None or result.status in {"TIMEOUT", "DENIED"}:
        reason = "PYTEST_NOT_COMPLETED"
    elif result.exit_code != 0:
        reason = "TESTS_FAILED"
    elif ran.junit is None:
        reason = "NO_JUNIT_REPORT"
    else:
        try:
            text = ran.junit.decode("utf-8-sig")
            if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
                raise ReportInvalid
            cases = junit_cases(ET.fromstring(text))
        except (UnicodeError, ET.ParseError, ReportInvalid):
            cases = []
            reason = "REPORT_INVALID"
        tests = len(cases)
        if cases:
            clean = all(
                c.find("failure") is None
                and c.find("error") is None
                and c.find("skipped") is None
                for c in cases
            )
            passed = clean and tests == expected_tests
            if not passed:
                reason = "REPORT_NOT_CLEAN" if not clean else "TEST_COUNT_MISMATCH"
    return PhaseObservation(
        name=name,
        passed=passed,
        reason=reason,
        archive_sha256=hashlib.sha256(archive).hexdigest(),
        junit_sha256=None
        if ran.junit is None
        else hashlib.sha256(ran.junit).hexdigest(),
        tests=tests,
        steps=ran.steps,
    )


def _patched_archive(
    item: LocalBaselineInput,
    diff: str,
    extra_tests: Mapping[str, bytes],
) -> bytes:
    """Rebuild from original files each time so replay shares nothing with candidate."""
    patched = apply_unified_diff(item.source_files, diff)
    patched[item.reproduction.target_path] = item.reproduction.test_source.encode()
    for path, body in extra_tests.items():
        if path in patched:
            raise RunnerError("REPAIR_EXTRA_TEST_COLLISION")
        patched[path] = body
    return pack_files(patched)


def run_local_repair_check(
    provider: SandboxProvider,
    item: LocalBaselineInput,
    diff: str,
    *,
    extra_tests: Mapping[str, bytes] | None = None,
) -> LocalRepairObservation:
    """Baseline -> candidate -> clean replay; stop at the first unmet condition."""
    extra = dict(extra_tests or {})
    trace_id = uuid4()
    baseline = run_local_baseline(provider, item)
    patch_sha = hashlib.sha256(diff.encode()).hexdigest()
    files: tuple[str, ...] = ()

    def done(
        status: Status,
        reason: str,
        candidate: PhaseObservation | None = None,
        replay: PhaseObservation | None = None,
    ) -> LocalRepairObservation:
        log_event("repair.local.done", run_id=item.run_id, trace_id=trace_id)
        return LocalRepairObservation(
            status=status,
            reason=reason,
            evidence_origin=provider.origin,
            run_id=item.run_id,
            source_commit=item.source_commit,
            image_digest=item.image_digest,
            patch_sha256=patch_sha,
            patch_files=files,
            baseline=baseline,
            candidate=candidate,
            clean_replay=replay,
            observed_at=datetime.now(UTC),
            trace_id=trace_id,
        )

    if baseline.status != "BASELINE_FAILURE_OBSERVED":
        return done("BASELINE_NOT_OBSERVED", baseline.reason)
    try:
        files, _ = diff_summary(diff)
        target = item.reproduction.target_path
        # The reproduction test must stay unchanged: no patch may touch tests at all.
        if any(p == target or p.startswith("tests/") for p in files):
            return done("INVALID_PATCH", "PATCH_TOUCHES_TESTS")
        candidate_archive = _patched_archive(item, diff, extra)
    except PatchDenied as error:
        return done("INVALID_PATCH", str(error))
    test_paths = (item.reproduction.target_path, *sorted(extra))
    candidate = _phase(
        "CANDIDATE",
        run_tests_in_fresh_sandbox(
            provider,
            image_digest=item.image_digest,
            source_commit=item.source_commit,
            archive=candidate_archive,
            test_paths=test_paths,
            run_id=item.run_id,
            trace_id=trace_id,
        ),
        candidate_archive,
        len(test_paths),
    )
    if not candidate.passed:
        return done("CANDIDATE_FAILED", candidate.reason, candidate)
    replay_archive = _patched_archive(replace(item), diff, extra)
    if replay_archive != candidate_archive:
        return done("INCONCLUSIVE", "ARCHIVE_NOT_REPRODUCIBLE", candidate)
    replay = _phase(
        "CLEAN_REPLAY",
        run_tests_in_fresh_sandbox(
            provider,
            image_digest=item.image_digest,
            source_commit=item.source_commit,
            archive=replay_archive,
            test_paths=test_paths,
            run_id=item.run_id,
            trace_id=trace_id,
        ),
        replay_archive,
        len(test_paths),
    )
    if not replay.passed:
        return done("CLEAN_REPLAY_FAILED", replay.reason, candidate, replay)
    return done(
        "PATCH_REPLAY_PASSED",
        "BASELINE_FAILED_THEN_PATCH_PASSED_TWICE",
        candidate,
        replay,
    )
