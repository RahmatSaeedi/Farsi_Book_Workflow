#!/usr/bin/env python3
"""Is every built figure the figure its source describes, and is it really there?

    python tools/check_figures.py           # every figure
    python tools/check_figures.py ch03      # figures whose name contains ch03

ERRORS (exit 1)
  * the .tex, or a data file it reads (diagrams/data/), is newer than the built
    PDF or SVG: the book would carry the OLD picture, and the build stays green
  * the SVG draws nothing (a stub): blank on the website and in the EPUB, while the
    PDF looks right -- so a PDF draft never shows it
  * the PDF prints as white space
  * a figure used in a chapter has no .tex source
NOTES
  * the figure is so wide that its small text prints below 6 pt
  * a figure source that no chapter uses

Build what is stale with: python tools/build_diagrams.py NAME
"""
from __future__ import annotations

import glob
import os
import re
import sys

import booklib
from build_all import figure_data

DIAGRAMS = os.path.join(booklib.ROOT, "diagrams")
DRAW = re.compile(r"<(?:path|text|rect|line|circle|polygon|polyline|ellipse|image|use)[ />]")
MIN_DRAW = 2                 # an empty stub holds one element, its clip path
SKEW_S = 1.0                 # file-copy rounding, not an edit
COLUMN_PT, SMALL_PT, FLOOR_PT = 446.0, 8.0, 6.0      # text width; \footnotesize; legible
NOT_FIGURES = {"figure-template", "sample-figure"}


def used_figures() -> set[str]:
    text = "\n".join(booklib.read(f) for f in booklib.all_source_files())
    return set(re.findall(r"\]\((?:\.\./|/)diagrams/([\w.-]+)\.(?:svg|pdf)\)", text))


def svg_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def has_ink(path: str) -> bool:
    """One of 1,307 figures printed as white space: right file, right date, no error."""
    import pymupdf
    try:
        with pymupdf.open(path) as doc:
            return min(doc[0].get_pixmap(matrix=pymupdf.Matrix(0.6, 0.6), colorspace=pymupdf.csGRAY).samples) <= 200
    except (RuntimeError, ValueError):
        return False


def main() -> int:
    booklib.utf8_console()
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    used = used_figures()
    sources = {os.path.splitext(os.path.basename(p))[0]: p
               for p in glob.glob(os.path.join(DIAGRAMS, "*.tex"))
               if not os.path.basename(p).startswith("_")}
    errors, notes, looked = [], [], 0
    for name in sorted(used - set(sources)):
        if want in name:
            errors.append(f"{name}: used in the book, but there is no diagrams/{name}.tex")
    for name, tex in sorted(sources.items()):
        if want not in name:
            continue
        looked += 1
        if name not in used:
            if name not in NOT_FIGURES:
                notes.append(f"{name}: no chapter uses this figure")
            continue
        inputs = [tex] + figure_data(tex)
        newest = max(inputs, key=os.path.getmtime)
        for ext in (".pdf", ".svg"):
            built = os.path.join(DIAGRAMS, name + ext)
            if not os.path.exists(built):
                errors.append(f"{name}{ext}: not built")
            elif os.path.getmtime(newest) > os.path.getmtime(built) + SKEW_S:
                errors.append(f"{name}{ext}: older than {booklib.rel(newest)}")
        svg = os.path.join(DIAGRAMS, name + ".svg")
        if os.path.exists(svg):
            text = svg_text(svg)
            if len(DRAW.findall(text)) < MIN_DRAW:
                errors.append(f"{name}.svg: draws nothing (blank on the site and in the EPUB)")
            m = re.search(r'<svg[^>]*\swidth="([0-9.]+)', text)
            if m and SMALL_PT * COLUMN_PT / float(m.group(1)) < FLOOR_PT:
                notes.append(f"{name}: {float(m.group(1)):.0f} pt wide; its small text prints at "
                             f"{SMALL_PT * COLUMN_PT / float(m.group(1)):.1f} pt")
        pdf = os.path.join(DIAGRAMS, name + ".pdf")
        if os.path.exists(pdf) and not has_ink(pdf):
            errors.append(f"{name}.pdf: prints as white space (crop box in the wrong place?); build it again")
    for line in errors:
        print("ERROR  " + line)
    for line in notes:
        print("note   " + line)
    print(f"\ncheck_figures: {looked} source(s), {len(used)} figure(s) used in the book: "
          f"{len(errors)} error(s), {len(notes)} note(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
