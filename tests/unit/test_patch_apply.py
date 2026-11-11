"""Strict in-memory diff application: exact matches only, no fuzz, no partial result."""

import difflib

import pytest

from services.runner.patch_apply import apply_unified_diff
from services.runner.patches import PatchDenied

OLD = "a = 1\nb = 2\nc = 3\nd = 4\ne = 5\n"
NEW = "a = 1\nb = 20\nc = 3\nd = 4\ne = 5\nf = 6\n"


def make_diff(path: str, old: str, new: str) -> str:
    body = "".join(
        difflib.unified_diff(
            old.splitlines(keepends=True),
            new.splitlines(keepends=True),
            f"a/{path}",
            f"b/{path}",
        )
    )
    return f"diff --git a/{path} b/{path}\n{body}"


def test_applies_exactly_and_leaves_other_files_alone():
    files = {"app/x.py": OLD.encode(), "app/y.py": b"y\n"}
    out = apply_unified_diff(files, make_diff("app/x.py", OLD, NEW))
    assert out["app/x.py"] == NEW.encode()
    assert out["app/y.py"] == b"y\n"
    assert files["app/x.py"] == OLD.encode()  # input mapping is not mutated


def test_insert_only_and_delete_only_hunks():
    out = apply_unified_diff(
        {"m.py": b"one\ntwo\n"}, make_diff("m.py", "one\ntwo\n", "one\nINS\ntwo\n")
    )
    assert out["m.py"] == b"one\nINS\ntwo\n"
    out = apply_unified_diff(
        {"m.py": b"one\ntwo\n"}, make_diff("m.py", "one\ntwo\n", "two\n")
    )
    assert out["m.py"] == b"two\n"


@pytest.mark.parametrize(
    "mutate",
    [
        lambda s: s.replace("b = 2", "b = 9", 1),  # context/removed line mismatch
        lambda s: s.replace("@@ -1,", "@@ -2,", 1),  # shifted: no offset search
    ],
)
def test_mismatch_is_denied_without_fuzz(mutate):
    diff = mutate(make_diff("app/x.py", OLD, NEW))
    with pytest.raises(PatchDenied):
        apply_unified_diff({"app/x.py": OLD.encode()}, diff)


def test_denies_missing_file_new_file_and_noop_and_bad_grammar():
    diff = make_diff("app/x.py", OLD, NEW)
    with pytest.raises(PatchDenied, match="PATCH_APPLY_MISSING_FILE"):
        apply_unified_diff({}, diff)
    with pytest.raises(PatchDenied):
        apply_unified_diff(
            {"app/x.py": OLD.encode()}, diff.replace("diff --git", "diff -x")
        )
    with pytest.raises(PatchDenied):
        apply_unified_diff({"app/x.py": OLD.encode()}, "")
    with pytest.raises(PatchDenied, match="PATCH_APPLY_ENCODING"):
        apply_unified_diff({"app/x.py": b"\xff\xfe"}, diff)
