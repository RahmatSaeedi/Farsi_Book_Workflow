#!/usr/bin/env python3
"""An aid: numbers in the text that no program printed and no data file holds.

    python tools/check_numbers.py 3          # list them, chapter 3
    python tools/check_numbers.py            # one line per chapter

It reads Persian digits, Latin digits, mathematics and scientific notation, and
compares them with companion/chNN/expected/* and data/**. (Not with plot data: thousands
of plotted points would match almost any number.) A
number in the text may be ROUNDED: 2.8 matches 2.8332. Only numbers that look like a
result are looked at (a decimal point, or three significant digits).

It never fails a build. Many findings are legitimate (a year, a rounded percentage, a
step done by hand); read the list, and look at the coverage it prints: "0 found" means
nothing when few numbers were looked at. It cannot see a true number with a false
sentence around it. That is where the errors are, and only a reader finds them.
"""
from __future__ import annotations

import glob
import os
import re
import sys

import booklib

NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?:[eE][+-]?\d+)?(?![\w]|\.\d)")
SCI = re.compile(r"(\d+(?:\.\d+)?)\s*(?:\\times|×)\s*10\^\{?\s*([+-]?\d+)\s*\}?")


def numbers(text: str) -> list[str]:
    text = text.translate(booklib.FA_TO_EN).replace("{,}", "").replace("\\,", "").replace("٬", "")
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    text = SCI.sub(r"\1e\2", text.replace("−", "-"))
    return NUM.findall(text)


def reader_text(raw: str) -> str:
    raw = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group().count("\n"), raw, flags=re.S)
    raw = "\n".join(line for _, line in booklib.prose_lines(raw))
    raw = re.sub(r"!?\]\([^)]*\)|\{[^{}\n]*[#.=][^{}\n]*\}|@[\w:-]+|`[^`]*`", " ", raw)
    return raw


def result_shaped(token: str) -> bool:
    if "e" in token.lower() or "." in token:
        return True
    return len(token.strip("0")) >= 3 and not 1200 <= int(token) <= 2100       # years


def matches(token: str, known: list[float]) -> bool:
    """Is a known value equal to this one at the precision it is printed with?"""
    value = float(token)
    mantissa, _, exponent = token.lower().partition("e")
    decimals = len(mantissa.partition(".")[2])
    step = 10.0 ** ((int(exponent) if exponent else 0) - decimals)
    return any(abs(k - value) <= 0.5000001 * step for k in known)


def main() -> int:
    booklib.utf8_console()
    wanted = [int(a) for a in sys.argv[1:] if a.isdigit()]
    for ch in booklib.pick_chapters(wanted):
        nn = f"{int(ch['n']):02d}"
        corpus = ""
        for pattern in (f"companion/ch{nn}/expected/*", "data/**/*.yml"):
            for path in glob.glob(os.path.join(booklib.ROOT, pattern), recursive=True):
                if os.path.isfile(path):
                    corpus += booklib.read(path) + "\n"
        known = [float(t) for t in set(numbers(corpus))]
        known += [100 * k for k in known if 0 < k < 1]                          # 0.37 -> 37 %
        seen, looked, lost = 0, 0, []
        for path in booklib.chapter_files(ch):
            if not os.path.exists(path):
                continue
            for token in numbers(reader_text(booklib.read(path))):
                seen += 1
                if result_shaped(token):
                    looked += 1
                    if not matches(token, known):
                        lost.append((booklib.rel(path), token))
        if wanted:
            for path, token in lost:
                print(f"look   {path}: {token}")
        print(f"ch{nn}: {len(lost)} number(s) not found in {len(known)} known value(s); looked at "
              f"{looked} of {seen} numbers ({100 * looked // max(seen, 1)} %)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
