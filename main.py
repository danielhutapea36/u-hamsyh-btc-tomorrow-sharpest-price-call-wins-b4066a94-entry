"""BTC Tomorrow: Sharpest Price Call Wins — entry program.

Writes one two-sentence BTC call for tomorrow (9 Dec 2026) to
``/output/entry.txt`` and validates it against the bounty gate before
and after writing: UTF-8, 1-400 characters, not only whitespace, one
line, no control characters, and one or two sentences as the brief
requires.

The call is a fixed thesis built on the live BTC price at build time
($47,467, CoinGecko, 8 Dec 2026 ~07:09 WIB): BTC pins near $47,900
while traders wait out the Fed decision, with a concrete invalidation
on a 4-hour close above $48,767 or below $46,400.

Deterministic and stdlib only: the same input always produces the
same bytes, so the two grading runs match byte for byte.
"""

import hashlib
import os
import re
import sys

SENTENCE_END = re.compile(r"[.!?](\s|$)")

CALL = (
    "Tomorrow BTC pins near $47,900: with the Fed decision hours away, "
    "traders sit on their hands and the snapback from $40,800 stalls "
    "inside the $46,500\u2013$48,000 range instead of chasing $50,000. "
    "Dead on any 4-hour close above $48,767 or below $46,400."
)

MIN_CHARS = 1
MAX_CHARS = 400


def check_gate(text):
    """Return a list of gate failures; empty means the call passes."""
    failures = []
    if not text:
        failures.append("empty")
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        failures.append("length %d outside %d-%d" % (len(text), MIN_CHARS, MAX_CHARS))
    if text.strip() == "":
        failures.append("only whitespace")
    if "\n" in text or "\r" in text:
        failures.append("not a single line")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        failures.append("control character")
    if text != text.strip():
        failures.append("leading or trailing whitespace")
    if not any(ch.isalpha() for ch in text):
        failures.append("no letters")
    sentences = len(SENTENCE_END.findall(text))
    if text.strip() and sentences == 0:
        sentences = 1  # a fragment with no terminator is one sentence
    if sentences < 1 or sentences > 2:
        failures.append("must be one or two sentences, found %d" % sentences)
    return failures


def entry_bytes():
    """Encode the call exactly as it must land in entry.txt."""
    return CALL.encode("utf-8")


def write_entry(output_dir):
    """Write entry.txt, then read it back and compare byte for byte."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    data = entry_bytes()
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        back = handle.read()
    if back != data:
        raise SystemExit("read-back mismatch: wrote %d bytes, read %d" % (len(data), len(back)))
    return path, data


def self_test():
    """Run the gate against the call and a set of bad inputs."""
    cases = [
        (CALL, True),
        ("", False),
        ("   ", False),
        ("x" * 401, False),
        ("one line\ntwo lines", False),
        ("trailing space ", False),
        ("tab\tinside", True),
        ("12345", False),
        ("A" * 400, True),
        ("B", True),
        ("One sentence only.", True),
        ("One. Two. Three.", False),
    ]
    passed = 0
    for text, should_pass in cases:
        ok = check_gate(text) == []
        if ok == should_pass:
            passed += 1
        else:
            print("self-test mismatch for %r: gate=%r expected pass=%s" % (text[:40], check_gate(text), should_pass))
    return passed, len(cases)


def main():
    failures = check_gate(CALL)
    if failures:
        print("gate FAILED: %s" % "; ".join(failures))
        return 1
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path, data = write_entry(output_dir)
    passed, total = self_test()
    print("wrote %s (%d chars, %d bytes)" % (path, len(CALL), len(data)))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())
    print("self-test: %d/%d" % (passed, total))
    if passed != total:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
