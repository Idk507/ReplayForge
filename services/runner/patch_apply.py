"""Strict in-memory application of an admitted modify-only unified diff.

Pure function over bytes: no filesystem, shell or ``patch`` binary. The grammar is
already enforced by ``diff_summary`` (the admission parser); this module only
applies hunks and requires every context and removed line to match exactly, with
no fuzz or offset search. Any mismatch is a denial, never a partial result.
"""

import re
from collections.abc import Mapping

from services.runner.patches import PatchDenied, diff_summary

_HUNK = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?: .*)?")
_MAX_FILE = 262144


def _split(text: str) -> list[str]:
    """Lines without their terminating newline; a final unterminated line is kept."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def apply_unified_diff(files: Mapping[str, bytes], diff: str) -> dict[str, bytes]:
    """Return new contents for the files the diff modifies; others are untouched."""
    paths, _ = diff_summary(diff)  # raises PatchDenied on any grammar violation
    lines = diff.split("\n")[:-1]
    result = dict(files)
    i = 0
    for path in paths:
        if path not in files:
            raise PatchDenied("PATCH_APPLY_MISSING_FILE")
        try:
            original_text = files[path].decode("utf-8")
        except UnicodeDecodeError:
            raise PatchDenied("PATCH_APPLY_ENCODING") from None
        if "\r" in original_text or "\0" in original_text:
            raise PatchDenied("PATCH_APPLY_ENCODING")
        old = _split(original_text)
        # Skip the per-file header lines (already validated by diff_summary).
        while not lines[i].startswith("@@ "):
            i += 1
        out: list[str] = []
        pos = 0
        while i < len(lines) and lines[i].startswith("@@ "):
            hunk = _HUNK.fullmatch(lines[i])
            if hunk is None:
                raise PatchDenied("PATCH_HUNK")
            old_start, old_count = int(hunk[1]), int(hunk[2] or "1")
            new_count = int(hunk[4] or "1")
            start = old_start - 1 if old_count else old_start
            if start < pos or start > len(old):
                raise PatchDenied("PATCH_APPLY_MISMATCH")
            out.extend(old[pos:start])
            pos = start
            i += 1
            seen_old = seen_new = 0
            while seen_old < old_count or seen_new < new_count:
                line = lines[i]
                i += 1
                prefix, body = line[0], line[1:]
                if prefix in " -":
                    if pos >= len(old) or old[pos] != body:
                        raise PatchDenied("PATCH_APPLY_MISMATCH")
                    pos += 1
                    seen_old += 1
                if prefix in " +":
                    out.append(body)
                    seen_new += 1
                if i < len(lines) and lines[i] == r"\ No newline at end of file":
                    i += 1
            if (seen_old, seen_new) != (old_count, new_count):
                raise PatchDenied("PATCH_APPLY_MISMATCH")
        out.extend(old[pos:])
        updated = ("\n".join(out) + "\n") if out else ""
        if len(updated) > _MAX_FILE:
            raise PatchDenied("PATCH_APPLY_LIMIT")
        if updated == original_text:
            raise PatchDenied("PATCH_APPLY_NOOP")
        result[path] = updated.encode("utf-8")
    return result
