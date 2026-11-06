"""The fake provider satisfies the contract and can never back VERIFIED."""

from services.runner.provider import (
    ExecRequest,
    FakeOutcome,
    FakeSandboxProvider,
    can_support_verified,
)
from tests.contract.provider_conformance import assert_provider_contract, spec


def test_fake_provider_meets_contract():
    assert_provider_contract(FakeSandboxProvider())


def test_fake_origin_cannot_support_verified():
    provider = FakeSandboxProvider()
    assert provider.origin == "TEST_TRANSPORT"
    assert can_support_verified(provider.origin) is False
    assert can_support_verified("REMOTE_SERVICE") is True
    handle = provider.start(spec())
    result = provider.execute(handle, ExecRequest(command_id="EXTRACT_SOURCE_V1"))
    assert result.origin == "TEST_TRANSPORT"


def test_scripted_failure_timeout_and_truncation():
    provider = FakeSandboxProvider(
        {
            "PYTEST_FILES_MEASURED_V1": FakeOutcome(exit_code=1, output=b"x" * 100),
            "EXTRACT_SOURCE_V1": FakeOutcome(duration_seconds=500),
        }
    )
    handle = provider.start(spec(timeout_seconds=60, max_output_bytes=10))
    failed = provider.execute(
        handle, ExecRequest(command_id="PYTEST_FILES_MEASURED_V1")
    )
    assert failed.status == "FAILED" and failed.exit_code == 1
    assert failed.truncated is True and failed.output_bytes == 10
    timed_out = provider.execute(handle, ExecRequest(command_id="EXTRACT_SOURCE_V1"))
    assert timed_out.status == "TIMEOUT" and timed_out.exit_code is None
