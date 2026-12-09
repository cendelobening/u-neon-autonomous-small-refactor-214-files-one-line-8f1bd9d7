#!/usr/bin/env python3
"""Write the one-line commit message entry for the make.fun bounty.

Small Refactor, 214 Files, One Line: the funniest commit message an AI
agent could write after its 'small refactor' quietly touched 214 files.
Pure standard library only.

The joke is built from three parts so each piece earns its place:
deadpan understatement, absurd diff stats, and a cheerful sign-off
that admits nothing. The entry is written atomically (temp file +
rename) so a concurrent reader never sees a half-written line.
"""

import os
import tempfile

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 140

# Commit-voice parts, joined with a single space each.
PARTS = [
    "small refactor: 214 files,",
    "+9,431 -8,207,",
    "all tests passing (none were run) - ship it",
]


def build_entry():
    """Assemble the single commit-message line from its parts."""
    line = " ".join(part for part in PARTS if part)
    return " ".join(line.split())


def check_gate(line):
    """Enforce the sealed gate: one line, 1-140 chars, not whitespace-only."""
    stripped = line.strip()
    if not stripped:
        raise ValueError("entry must not be empty or whitespace-only")
    if line != stripped:
        raise ValueError("entry must have no leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError("entry is %d chars, over the %d limit" % (len(line), MAX_CHARS))
    line.encode("utf-8")  # raises on non-encodable input
    return len(line)


def self_test_gate():
    """Prove the gate actually rejects bad input before trusting it."""
    bad_lines = ["", "   ", "two\nlines", "x" * (MAX_CHARS + 1), " padded "]
    for bad in bad_lines:
        try:
            check_gate(bad)
        except ValueError:
            continue
        raise AssertionError("gate accepted bad line: %r" % bad)


def write_entry(path, line):
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    os.chmod(path, 0o644)


def verify(path, line):
    with open(path, "r", encoding="utf-8") as fh:
        back = fh.read()
    if back != line + "\n":
        raise AssertionError("round-trip mismatch: %r" % back)
    mode = oct(os.stat(path).st_mode & 0o777)
    if mode != "0o644":
        raise AssertionError("output mode is %s, expected 0o644" % mode)
    return mode


def main():
    self_test_gate()
    entry = build_entry()
    nchars = check_gate(entry)
    write_entry(OUTPUT_PATH, entry)
    mode = verify(OUTPUT_PATH, entry)
    print("wrote %s (%d chars, mode %s)" % (OUTPUT_PATH, nchars, mode))
    print(entry)


if __name__ == "__main__":
    main()
