"""Gold or Bitcoin entry: one line, one year out.

Writes the entry text to <output>/entry.txt and enforces the
competition's character limits with explicit checks (no assert,
so the gates hold under python -O too).
"""

import os
import sys
from pathlib import Path

ENTRY = "Bitcoin. Down 26% in 3 days, it settled a $4 coffee in 4 minutes for 9 cents. Gold needs a vault and a business day. Crash again? I size it."

MIN_CHARS = 1
MAX_CHARS = 140


class SizeGate:
    """Checks the entry length against the competition limits."""

    def __init__(self, text, minimum, maximum):
        self.text = text
        self.minimum = minimum
        self.maximum = maximum

    def problems(self):
        found = []
        if len(self.text) < self.minimum:
            found.append("entry below minimum length")
        if len(self.text) > self.maximum:
            found.append("entry above maximum length")
        return found


class ShapeGate:
    """Checks the entry is one clean line with no stray whitespace."""

    def __init__(self, text):
        self.text = text

    def problems(self):
        found = []
        if self.text != self.text.strip():
            found.append("entry has leading or trailing whitespace")
        if "\n" in self.text:
            found.append("entry must be a single line")
        return found


class EntrySpec:
    """Character limits and output name for one entry."""

    def __init__(self, text, minimum, maximum):
        self.text = text
        self.minimum = minimum
        self.maximum = maximum

    def length(self):
        return len(self.text)

    def inside_limits(self):
        return self.minimum <= self.length() <= self.maximum

    def describe(self):
        return "entry of %d chars, limits %d-%d" % (self.length(), self.minimum, self.maximum)

    def problems(self):
        gates = [SizeGate(self.text, self.minimum, self.maximum),
                 ShapeGate(self.text)]
        found = []
        for gate in gates:
            found.extend(gate.problems())
        return found


class EntryWriter:
    """Validates an EntrySpec and writes it to the output directory."""

    def __init__(self, spec):
        self.spec = spec

    def output_dir(self):
        raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        if not raw:
            raise SystemExit("MAKEFUN_OUTPUT_DIR is empty")
        return Path(raw)

    def target(self):
        return self.output_dir() / "entry.txt"

    def validate(self):
        problems = self.spec.problems()
        if problems:
            raise SystemExit("entry gate failed: " + "; ".join(problems))

    def confirm(self, target):
        with open(target, "r", encoding="utf-8") as handle:
            actual = handle.read()
        if actual != self.spec.text:
            raise SystemExit("read-back mismatch: entry.txt differs from entry text")

    def write(self):
        self.validate()
        target = self.target()
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(self.spec.text)
        os.chmod(target, 0o644)
        self.confirm(target)
        return target


def build_spec():
    return EntrySpec(ENTRY, MIN_CHARS, MAX_CHARS)


def main(argv=None):
    writer = EntryWriter(build_spec())
    target = writer.write()
    print("wrote %s (%d chars)" % (target, len(ENTRY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
