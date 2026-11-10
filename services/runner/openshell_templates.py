"""Real command templates for the OpenShell adapter, reusing application-owned argv.

The extractor is the same fixed program the Nebius materializer runs, and the
pytest argv prefix is the one ``pytest_argv`` produces. Tests pin both against
drift. Nothing here measures the workspace or signs receipts; that trust layer
(workspace measurement, signed receipts, collector binding) is not provided by
the OpenShell path yet, so results stay unsigned observations.
"""

from packages.policies.repository import safe_tree_path
from services.runner.materialization import EXTRACT_PROGRAM
from services.runner.openshell import CommandTemplate

REPO_ROOT = "/workspace/repo"

# Mirrors packages.contracts.execution.pytest_argv(no_bytecode=True) up to "--",
# except the junit path (/tmp there; /sandbox here so it can be collected) and an
# added --rootdir (see the note below).
PYTEST_PREFIX = (
    "/usr/local/bin/python",
    "-B",
    "-I",
    "-m",
    "pytest",
    "-c",
    "/dev/null",
    "-o",
    "addopts=",
    "-q",
    "-p",
    "no:cacheprovider",
    "--import-mode=importlib",
    # Written under /sandbox because the CLI can only download from there.
    "--junitxml=/sandbox/replayforge-result.xml",
    # `-c /dev/null` makes pytest use /dev as rootdir, which leaves junit classnames
    # empty and breaks inspect_baseline; pin the real repo root (see the docs).
    f"--rootdir={REPO_ROOT}",
    "--",
)


def _no_args(arg: str) -> bool:
    return False


def _repo_relative_test_path(arg: str) -> bool:
    """Same path policy as command planning; never an option, never absolute."""
    return safe_tree_path(arg) and not arg.startswith("-") and arg.endswith(".py")


def real_templates() -> dict[str, CommandTemplate]:
    """Extractor reads the source tar on stdin; pytest runs in the extracted repo."""
    return {
        "EXTRACT_SOURCE_V1": CommandTemplate(
            argv=("/usr/local/bin/python", "-I", "-S", "-c", EXTRACT_PROGRAM),
            arg_ok=_no_args,
        ),
        "PYTEST_FILES_MEASURED_V1": CommandTemplate(
            argv=PYTEST_PREFIX,
            workdir=REPO_ROOT,
            # Same environment as the application plan (TestCommandPlan.env).
            env=(("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1"),),
            arg_ok=_repo_relative_test_path,
        ),
    }
