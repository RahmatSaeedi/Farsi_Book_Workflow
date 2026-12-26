#!/usr/bin/env python3
"""Check that every code segment the book PRINTS is at most 79 columns and
every included program output at most 78 (characters, not bytes).

    python tools/check_code_width.py 1        # chapter 1 sources
    python tools/check_code_width.py          # every chapter directory
"""
from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = re.compile(r'include="([^"]+)"(?: start="([^"]+)" end="([^"]+)")?(?: function="([^"]+)")?')


def segment(path, st, en, fn):
    lines = open(os.path.join(ROOT, path), encoding="utf-8").read().split("\n")
    if st:
        i = next(k for k, l in enumerate(lines) if l.strip() == st)
        j = next(k for k, l in enumerate(lines) if l.strip() == en)
        return lines[i + 1:j]
    if fn:
        i = next(k for k, l in enumerate(lines) if re.match(rf"^(def|class) {fn}\b", l))
        j = i + 1
        while j < len(lines) and (not lines[j] or lines[j].startswith((" ", ")"))):
            j += 1
        return lines[i:j]
    return lines


def main() -> int:
    chs = [f"{int(a):02d}" for a in sys.argv[1:]] or None
    files = []
    for d in sorted(glob.glob(os.path.join(ROOT, "chapters", "[0-9][0-9]"))):
        if chs is None or os.path.basename(d) in chs:
            files += glob.glob(os.path.join(d, "*.qmd"))
    bad = 0
    for q in files:
        for line in open(q, encoding="utf-8"):
            m = INC.search(line)
            if not m or not line.lstrip().startswith("```"):
                continue
            path, st, en, fn = m.groups()
            limit = 78 if path.endswith(".txt") else 79
            for l in segment(path, st, en, fn):
                if len(l) > limit:
                    print(f"{path}: {len(l)} > {limit}: {l[:60]}")
                    bad += 1
    print(f"check_code_width: {bad} line(s) too long")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
