"""Templates must not drift from the application-owned argv and must reject options."""

from uuid import uuid4

from packages.contracts.execution import TestCommandRequest, pytest_argv
from services.runner.openshell_templates import (
    PYTEST_PREFIX,
    REPO_ROOT,
    real_templates,
)


def test_pytest_prefix_matches_application_argv():
    request = TestCommandRequest(
        run_id=uuid4(),
        repository_id=uuid4(),
        source_commit="a" * 40,
        source_manifest_ref="sha256:" + "b" * 64,
        reproduction_test_ref="sha256:" + "c" * 64,
        image_digest="sha256:" + "d" * 64,
        phase="BASELINE",
        reproduction_path="tests/test_repro.py",
        test_paths=("tests/test_repro.py",),
    )
    full = pytest_argv(request, no_bytecode=True)
    cut = full.index("--")
    expected = [
        "--junitxml=/sandbox/replayforge-result.xml"
        if part == "--junitxml=/tmp/replayforge-result.xml"
        else part
        for part in full[:cut]
    ]
    # The only deviations from the application argv: the junit location and an
    # added --rootdir (without it `-c /dev/null` makes /dev the rootdir and junit
    # classnames come out empty).
    expected += ["--rootdir=/workspace/repo", "--"]
    assert tuple(expected) == PYTEST_PREFIX
    assert full[cut:] == ("--", "tests/test_repro.py")


def test_extractor_template_takes_no_args_and_runs_in_repo_root():
    templates = real_templates()
    extract = templates["EXTRACT_SOURCE_V1"]
    assert extract.argv[:4] == ("/usr/local/bin/python", "-I", "-S", "-c")
    assert extract.arg_ok("anything") is False
    assert templates["PYTEST_FILES_MEASURED_V1"].workdir == REPO_ROOT


def test_pytest_args_are_repo_relative_python_files_only():
    ok = real_templates()["PYTEST_FILES_MEASURED_V1"].arg_ok
    assert ok("tests/test_a.py") and ok("pkg/tests/test_b.py")
    for bad in (
        "-c",
        "--rootdir=/",
        "/etc/passwd",
        "../x.py",
        "tests/../../x.py",
        ".git/hooks/x.py",
        "tests/a.txt",
        "a b.py",
        "tests/.env.py",
    ):
        assert not ok(bad), bad


def test_pytest_template_carries_the_plan_environment():
    template = real_templates()["PYTEST_FILES_MEASURED_V1"]
    assert template.env == (("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1"),)
