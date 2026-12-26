#!/usr/bin/env python3
"""Every check for ONE chapter, so that other writers' unfinished chapters do not disturb it.

    python tools/check_chapter.py 6        # chapter 6
    python tools/check_chapter.py G        # appendix G (lint, ledger, handover, figures, tests, page)
"""
from __future__ import annotations

import glob
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import booklib
from check_book import run

T = os.path.join(booklib.ROOT, "tools")


def main():
    booklib.utf8_console()
    if len(sys.argv) != 2:
        sys.exit("usage: python tools/check_chapter.py NN   (a chapter number or an appendix id)")
    key = sys.argv[1]
    num = key.isdigit()
    key = key if num else key.upper()
    if not num and not glob.glob(os.path.join(booklib.ROOT, "appendices", key + "-*.qmd")):
        sys.exit(f"check_chapter: no chapter or appendix {key}")
    tag = f"ch{int(key):02d}" if num else key           # name of the draft PDF
    code_tag = tag if num else f"app{key}"              # companion folder and figure names
    py = lambda s, *a: [sys.executable, os.path.join(T, s), *a]          # noqa: E731
    jobs = [("lint_chapter", py("lint_chapter.py", *([key] if num else [])))]
    if num:
        jobs += [(n, py(n + ".py", str(int(key)))) for n in
                 ("check_coverage", "check_terms", "check_readability", "check_claims", "check_numbers", "check_code_width")]
    jobs += [("check_handover", py("check_handover.py")), ("check_ledger", py("check_ledger.py")),
             ("check_figures", py("check_figures.py", code_tag))]
    if glob.glob(os.path.join(booklib.ROOT, "companion", code_tag, "test_*.py")):
        jobs.append(("pytest", [sys.executable, "-m", "pytest", "-q", "-x", f"companion/{code_tag}"]))
    pdf = os.path.join(booklib.ROOT, "_drafts", tag + ".pdf")
    if os.path.exists(pdf):
        jobs.append(("check_overflow", py("check_overflow.py", pdf)))
        log = pdf[:-4] + ".log"
        if os.path.exists(log):
            jobs.append(("check_glyphs", py("check_glyphs.py", log)))
        home, name = ("chapters", tag[2:]) if num else ("appendices", key)
        old = [booklib.rel(f) for pat in (f"{home}/{name}/*.qmd", f"{home}/{name}-*.qmd", f"diagrams/{code_tag}-*.pdf")
               for f in glob.glob(os.path.join(booklib.ROOT, pat)) if os.path.getmtime(f) > os.path.getmtime(pdf)]
    else:
        print(f"NOTE  no _drafts/{tag}.pdf yet")
        old = []
    whole = {"check_handover", "check_ledger"} | (set() if num else {"lint_chapter"})
    mine = (code_tag, *((f"chapters/{tag[2:]}", f"chapters\\{tag[2:]}") if num else
                        (f"appendices/{key}", f"appendices\\{key}")))
    bad = 0
    if old:            # a render that failed leaves the PDF of an earlier text: the page checks would pass on it
        bad = 1
        print(f"FAIL  old PDF: newer than _drafts/{tag}.pdf are {', '.join(old[:6])}; render again")
    with ThreadPoolExecutor(6) as pool:
        for (name, _), (code, out) in zip(jobs, pool.map(run, [c for _, c in jobs])):
            lines = out.splitlines()
            if name in whole:
                lines = [s for s in lines if "ERROR" in s and any(m in s for m in mine)]
                code = 1 if lines else 0
            report = name == "check_numbers"        # an aid, never a reason to stop
            print(f"{('note' if report else 'FAIL') if code else ' ok '}  {name}")
            print("\n".join("      " + s for s in lines[-60:]))
            bad += bool(code) and not report
    print(f"\ncheck_chapter {key}: {len(jobs)} checks, {bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
