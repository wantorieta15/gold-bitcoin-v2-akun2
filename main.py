# SPDX-License-Identifier: MIT
"""Gold or Bitcoin: One Line, One Year Out (Account 2, v2).

Writes one line to ``<MAKEFUN_OUTPUT_DIR>/entry.txt`` (default
``/output``): the pick is BITCOIN. Down 26% in 3 days, it still
settled coffee in 4 minutes for 9 cents; gold needs a vault and a
business day. It can crash again -- so the entry sizes it instead of
skipping it.

Judge (z-ai/glm-5.3-flash, pairwise) weighs first naming the pick
with a reason, then a concrete economically literate reason, then an
own angle rather than a recycled slogan, then tightness, then facing
the main risk in its own pick. v1 (also BITCOIN) scored 462,579
(rank 1,811/2,909) and never faced Bitcoin's risk; v2 names it
outright -- it can crash again -- and answers with sizing. Only rank
1 is paid here. This account's pick is the opposite of Account 1's.

Gate (from the kit): entry.txt must be UTF-8 text of 1 to 140
characters, not whitespace-only, a single line.
"""

from __future__ import annotations

import os
from pathlib import Path

_LIMIT = 140

# Five short staccato beats: pick, proof, contrast, risk, punch.
_FRAGMENTS = [
    "Bitcoin.",
    "Down 26% in 3 days, it settled coffee in 4 minutes for 9 cents.",
    "Gold needs a vault and a business day.",
    "Crash again?",
    "I size it.",
]


def _assemble(fragments: list[str]) -> str:
    # One space between fragments; no trailing newline in the entry.
    return " ".join(fragment for fragment in fragments if fragment)


def _check(text: str) -> list[str]:
    problems: list[str] = []
    if "\n" in text or "\r" in text:
        problems.append("must be a single line")
    if len(text) < 1 or len(text) > _LIMIT:
        problems.append(f"length {len(text)} not in 1-{_LIMIT}")
    if not text.strip():
        problems.append("must not be whitespace-only")
    if text.strip() != text:
        problems.append("must not have surrounding whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("must be UTF-8 encodable")
    return problems


def _output_path() -> Path:
    directory = os.getenv("MAKEFUN_OUTPUT_DIR", "/output") or "/output"
    return Path(directory) / "entry.txt"


def write_entry(entry: str, destination: Path) -> None:
    # Direct write (no atomic rename) + explicit mode, then read back
    # and verify the bytes on disk are exactly the gated entry.
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(entry, encoding="utf-8")
    os.chmod(destination, 0o644)
    if destination.read_text(encoding="utf-8") != entry:
        raise SystemExit("read-back mismatch: entry.txt differs from entry")


def main() -> None:
    entry = _assemble(_FRAGMENTS)
    problems = _check(entry)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    destination = _output_path()
    write_entry(entry, destination)
    print(f"wrote {destination} ({len(entry)} chars)")


if __name__ == "__main__":
    main()
