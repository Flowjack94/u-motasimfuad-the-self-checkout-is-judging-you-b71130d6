"""The Self-Checkout Is Judging You — one-line entry for make.fun.

The checkout machine finally says what it thinks. The note is built
from labelled sections in a fixed order, every gate rule is checked
one by one, and the result is delivered to the grader's output
directory and nothing else.
"""

import os
import sys

SECTIONS = {
    "alarm": "Unexpected item in the bagging area, Dave — ",
    "tally": "that's your 47th protein bar this week, ",
    "verdict": "and the scale has filed a formal complaint.",
}
ORDER = ("alarm", "tally", "verdict")

LOWER = 1
UPPER = 200
FORBIDDEN = ("\u200b", "\ufeff", "\u00ad")


def section_text(name):
    """Return one labelled section of the checkout line."""
    return SECTIONS[name]


def assemble_line():
    """Join the labelled sections in their fixed order."""
    return "".join(section_text(name) for name in ORDER)


def _check_length(line):
    if not (LOWER <= len(line) <= UPPER):
        raise ValueError(f"line is {len(line)} chars, gate is {LOWER}-{UPPER}")


def _check_single_line(line):
    if line != line.strip() or "\n" in line or "\r" in line:
        raise ValueError("line must be a single line with no edge whitespace")


def _check_visible(line):
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in line):
        raise ValueError("line must not contain control characters")
    if any(ch in line for ch in FORBIDDEN):
        raise ValueError("line must not contain invisible characters")


def check(line):
    """Run every gate rule and collect nothing — each rule fails loudly."""
    for rule in (_check_length, _check_single_line, _check_visible):
        rule(line)
    return line


def deliver(line):
    """Write the line as UTF-8 bytes to the grader's output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = line.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        written = f.read()
    if written != data:
        raise ValueError("read-back mismatch: entry.txt differs from the line")
    return path


def run():
    line = check(assemble_line())
    deliver(line)
    return 0


if __name__ == "__main__":
    sys.exit(run())
