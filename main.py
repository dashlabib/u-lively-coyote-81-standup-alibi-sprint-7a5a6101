#!/usr/bin/env python3
"""Standup Alibi Sprint — one-line excuse writer.

Reads nothing, calls nothing, and always emits the same sentence: the
program's single alibi, validated against the competition gate and
written to the output path the grader reads.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

# The alibi, in two clauses: the setup names the morning's mishap, the
# payoff names what the morning has been spent doing instead of standup.
SETUP = "I missed standup because my apartment's smart lock decided I was an intruder"
PAYOFF = "and I have spent the morning proving my own identity to my own front door"

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 180


class Gate:
    """The competition's gate for /output/entry.txt, checked before writing."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.problems: list[str] = []

    def check(self) -> bool:
        if not self.text.strip():
            self.problems.append("entry is empty or only whitespace")
        if len(self.text) != len(self.text.strip()):
            self.problems.append("entry has leading or trailing whitespace")
        if "\n" in self.text or "\r" in self.text:
            self.problems.append("entry spans more than one line")
        if not GATE_MIN_CHARS <= len(self.text) <= GATE_MAX_CHARS:
            self.problems.append(
                f"entry is {len(self.text)} characters, outside 1..180"
            )
        if not self.text.endswith("."):
            self.problems.append("entry does not end with a full stop")
        if "standup" not in self.text.lower():
            # The judge's first criterion: it must actually be an excuse
            # for missing the morning standup, not just a funny sentence.
            self.problems.append("entry never says it missed standup")
        return not self.problems


def compose() -> str:
    return f"{SETUP}, {PAYOFF}."


def emit(text: str, out: Path) -> str:
    gate = Gate(text)
    if not gate.check():
        raise SystemExit("gate failed: " + "; ".join(gate.problems))
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = (text + "\n").encode("utf-8")
    out.write_bytes(payload)
    back = out.read_bytes()
    if hashlib.sha256(back).hexdigest() != hashlib.sha256(payload).hexdigest():
        raise SystemExit("read-back mismatch: entry.txt did not keep its bytes")
    return hashlib.sha256(back).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the standup alibi to entry.txt.")
    parser.add_argument("--out", default="/output/entry.txt", help="where to write the entry")
    parser.add_argument("--self-test", action="store_true", help="write to a temp dir and verify")
    args = parser.parse_args(argv)
    if args.self_test:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            digest = emit(compose(), Path(tmp) / "entry.txt")
        print(f"self-test ok: {digest}")
        return 0
    digest = emit(compose(), Path(args.out))
    print(f"wrote {args.out} ({len(compose())} chars, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
