#!/usr/bin/env python3
"""Repair the finished PDF: the preface link, and font files stored many times.

1. Point the preface's contents link and bookmark at the preface, not at the cover.

The unnumbered preface chapter gets no link anchor of its own, so hyperref sends its contents
entry and its bookmark to "Doc-Start" (page 1). The first unnumbered section ("section*.1") stands
on the preface's first page, so both links are redirected to the top of that page.

2. Every figure brings its own copy of the same font files. Identical copies are replaced by one:
one 8,000-page book shrank from 101 MiB to about 85 MiB, below the 100 MiB that GitHub and GitLab
accept per file. Nothing is recompressed or left out.

Pages are not touched. Runs after every render (Quarto post-render hook); safe to run twice.

    python tools/fix_pdf_links.py [FILE.pdf ...]     # default: the PDFs of the output folder
"""
import glob
import hashlib
import os
import sys

import pymupdf


def fix(path):
    doc = pymupdf.open(path)
    toc = doc.get_toc(False)
    first = doc.resolve_names().get("section*.1")
    if not toc or not first or first["page"] < 1:
        doc.close()
        return 0
    page = first["page"]
    top = doc[page].rect.height
    act = f"<</S/GoTo/D[{doc[page].xref} 0 R/XYZ 0 {top:g} null]>>"
    todo = []
    if toc[0][3].get("nameddest") == "Doc-Start":
        todo.append(toc[0][3]["xref"])
    for i in range(1, page):
        todo += [l["xref"] for l in doc[i].get_links() if l.get("nameddest") == "Doc-Start"]
    for xref in todo:
        doc.xref_set_key(xref, "A", act)
    if todo:
        doc.saveIncr()
    doc.close()
    return len(todo)


def share_fonts(path):
    """Keep one copy of every identical font file; return the number of bytes saved."""
    doc = pymupdf.open(path)
    first, again = {}, 0
    for xref in range(1, doc.xref_length()):
        if doc.xref_get_key(xref, "Type")[1] != "/FontDescriptor":
            continue
        for key in ("FontFile", "FontFile2", "FontFile3"):
            kind, value = doc.xref_get_key(xref, key)
            if kind != "xref":
                continue
            target = int(value.split()[0])
            # the dictionary is part of the identity: same bytes AND same filter, lengths, subtype
            digest = hashlib.sha256(doc.xref_object(target, compressed=True).encode()
                                    + b"\0" + doc.xref_stream_raw(target)).digest()
            keep = first.setdefault(digest, target)
            if keep != target:
                doc.xref_set_key(xref, key, f"{keep} 0 R")
                again += 1
    saved = 0
    if again:
        small = path + ".tmp"
        doc.save(small, garbage=1, use_objstms=1)
        doc.close()
        saved = os.path.getsize(path) - os.path.getsize(small)
        os.replace(small, path)
    else:
        doc.close()
    return saved


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book")
    for path in sys.argv[1:] or sorted(glob.glob(os.path.join(out, "*.pdf"))):
        print(f"fix_pdf_links: {os.path.basename(path)}: {fix(path)} link(s) corrected, "
              f"{share_fonts(path) / 1e6:.1f} MB of repeated fonts removed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
