#!/usr/bin/env python3
"""Run every source check over the WHOLE book. Needs no render; takes seconds.

    python tools/check_book.py            # a summary line per check
    python tools/check_book.py -v         # everything the checks print

A gate that nobody runs in its widest form is not a gate: in one book every chapter
passed its own check while the book as a whole held 32 errors. So this runs with no
chapter filter, on work in progress and generated files too, and tools/build_all.py
and CI call it. Run it before a chapter is closed, not only the chapter's own checks.

GATE    fails the run.   report   information for the author: never a target.
A clean run says the FORM is right. Whether the book is true and teaches is decided
by the three reviews (outline/review-brief.md) and by the author reading pages.
"""
from __future__ import annotations

import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import booklib

TOOLS = os.path.join(booklib.ROOT, "tools")
GATE, REPORT = "GATE", "report"
CHECKS = [
    (GATE, ["gen_stubs.py", "--check"], "chapter list matches the outline"),
    (GATE, ["lint_chapter.py"], "markup, labels, citations, damaged LaTeX"),
    (GATE, ["check_coverage.py"], "every plan item has its section"),
    (GATE, ["check_terms.py"], "exact words; the glossary terms are taught"),
    (GATE, ["check_readability.py"], "reviewers' notes left in lessons; reading load"),
    (GATE, ["check_claims.py"], "placeholders; claims of absence to read again"),
    (GATE, ["check_handover.py"], "values read by name exist and have a source"),
    (GATE, ["check_ledger.py"], "assumption, decision and question numbers"),
    (GATE, ["check_code_width.py"], "printed code and output fit the page"),
    (REPORT, ["check_numbers.py"], "numbers that no program printed"),
    (REPORT, ["check_volumes.py"], "built volumes older than their chapters"),
]


def run(cmd: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    p = subprocess.run(cmd, cwd=booklib.ROOT, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def main() -> int:
    booklib.utf8_console()
    verbose = "-v" in sys.argv
    checks = [(kind, [sys.executable, os.path.join(TOOLS, c[0])] + c[1:], c[0], what)
              for kind, c, what in CHECKS]
    if glob.glob(os.path.join(booklib.ROOT, "companion", "**", "test_*.py"), recursive=True):
        checks.append((GATE, [sys.executable, "-m", "pytest", "-q", "companion"],
                       "pytest companion", "the programs behind the numbers"))
    failed = []
    # The checks only read the sources and do not depend on each other: run them side by side.
    with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 2)) as pool:
        results = list(pool.map(run, [c[1] for c in checks]))
    for (kind, cmd, name, what), (code, out) in zip(checks, results):
        bad = kind == GATE and code != 0
        lines = out.splitlines() or ["(no output)"]
        last = next((s for s in reversed(lines) if s.strip()), "")
        if name == "check_terms.py" and len(lines) > 1:
            last = next((s for s in reversed(lines) if s.startswith("check_terms:")), last)
        print(f"{'FAIL' if bad else ' ok '}  {kind:6s}  {name:22s} {what}")
        if verbose or bad:
            shown = lines if verbose else [s for s in lines if "ERROR" in s or "KEY" in s or "FAIL" in s][:15]
            print("\n".join("        " + s for s in shown + ([last] if last not in shown else [])))
        else:
            print(f"        {last}")
        if bad:
            failed.append(name)
    print(f"\ncheck_book: {len(checks)} check(s) over the whole book, {len(failed)} failed"
          + (": " + ", ".join(failed) if failed else ""))
    print("Not covered here: figures (tools/check_figures.py), printed pages "
          "(check_overflow.py, check_glyphs.py), truth and teaching (the reviews).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
