#!/usr/bin/env python3
"""Readability report: what makes a lesson hard to read, measured per lesson.

    python tools/check_readability.py               # one line per chapter
    python tools/check_readability.py 3             # chapter 3, lesson by lesson
    python tools/check_readability.py 3 --against DIR
                                                    # DIR = chapters/ of an older copy:
                                                    # both versions, and the labels lost

It counts words per sentence, sentences over 40 words, numbers per 1,000 words,
long paragraphs, cross-references, boxes, raw program output and lessons without a
figure, chart or table. The rules behind it: outline/readability-standard.md.

**It is a report, not a target.** A lesson that passes every line and bores the
reader has failed; whether a lesson TEACHES is decided by a reader. For the same
reason there is no minimum length here, and no search for fixed phrases: both
were tried, and produced padding and chapters that all sounded alike.

Exit code 1 only for what is never right in a lesson: a ledger id (A-012) or a
tick mark left in the reader's text, and a lost label that is still referenced.

A lesson = a heading with a label such as {#sec-ch03-b-damping} (group letter,
then a name), at any heading level, in the chapter file or its section files.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

import booklib

WORD = re.compile(r"(?:(?![۰-۹٠-٩])[\u0600-\u06FF\u200c])+|[A-Za-z]{2,}")
LEDGER = re.compile(r"\b[AUD]-\d{3,4}\b|[✓✔]")
REF = re.compile(r"(?:(?<![\w.])@|\(#)((?:sec|eq|fig|tbl|exm|exr|thm|def|lst)-[\w-]+)")
NUMBER = re.compile(r"(?<![\w])N(?![\w])")
SELF_TEST = "بیازمایید"
# "Look here" values, from 24 chapters that readers found clear. Not targets.
LOOK = {"num": 75, "numpara": 9, "sent": 22, "para": 110, "refs": 6, "boxes": 4}


def plain(text: str) -> str:
    """Running prose only: displays, code, tables and figures out; every number
    becomes the token N, other inline math M, a reference R."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^(```+|~~~+).*?^\1[ \t]*$", "", text, flags=re.S | re.M)
    text = re.sub(r"\$\$.*?\$\$(\s*\{#[^}]*\})?", "", text, flags=re.S)
    text = re.sub(r"!\[(?:[^\[\]]|\[[^\]]*\])*\]\([^)]*\)(\{[^}]*\})?", "", text, flags=re.S)
    text = re.sub(r"^\|.*$", "", text, flags=re.M)
    text = re.sub(r"\[?@[\w:-]+(?:[;,]?\s*@[\w:-]+)*\]?", " R ", text)
    text = re.sub(r"\$(?:\\.|[^$\\])+\$",
                  lambda m: " N " if re.search(r"\d", m.group()) else " M ", text)
    text = re.sub(r"\[([^\]]*)\]\{\.ltr\}",
                  lambda m: " N " if re.search(r"\d", m.group(1)) else " " + m.group(1) + " ", text)
    text = re.sub(r"\{[^{}\n]*\}", " ", text)
    text = re.sub(r"^\s*[۰-۹0-9]+[.)]\s", "- ", text, flags=re.M)        # list numbering
    return re.sub(r"[۰-۹0-9]+(?:[.٫٬,/][۰-۹0-9]+)*", " N ", text)


def measure(body: str) -> dict:
    prose = plain(body)
    words = len(WORD.findall(prose)) or 1
    paras = [p for p in re.split(r"\n\s*\n|\n(?=[ \t]*(?:[-*]|\d+\.) )", prose)
             if len(p.split()) > 8 and not re.match(r"\s*(#|:::)", p)]
    lengths = []
    for p in paras:
        p = re.sub(r"^(?:#+ .*|:::.*)$", "", p, flags=re.M)
        for s in re.split(r"[.؟!](?=[\s»)*]|$)|^\s*[-*] ", p, flags=re.M):
            if len(s.split()) > 3:
                lengths.append(len(s.split()))
    numbers = [len(NUMBER.findall(p)) for p in paras] or [0]
    titles = re.findall(r"^:::+\s*\{[^}]*callout[^}]*\}\s*\n(?:\s*\n)*(?:#+\s*(.*))?", body, flags=re.M)
    return {
        "words": words, "sentences": len(lengths), "sentwords": sum(lengths),
        "long": sum(x > 40 for x in lengths),
        "n": len(NUMBER.findall(prose)), "numpara": max(numbers),
        "para": max([len(p.split()) for p in paras if not re.match(r"\s*[-*] ", p)] or [0]),
        "refs": len(REF.findall(re.sub(r"\{#[^}]*\}", "", body))),
        "figs": len(set(re.findall(r"\{#(fig-[\w-]+)", body))),
        "tbls": len(set(re.findall(r"\{#(tbl-[\w-]+)", body))),
        "boxes": sum(SELF_TEST not in t for t in titles),
        "dump": len(re.findall(r"^\s*```+\s*\{\.text[^}]*include=", body, flags=re.M)),
        "ids": LEDGER.findall(re.sub(r"<!--.*?-->", "", body, flags=re.S)),
    }


def chapter_rows(files: list[str], n: int) -> list[tuple[str, dict, dict]]:
    return [(f, les, measure(les["body"])) for f in files if os.path.exists(f)
            for les in booklib.lessons(f, n)]


def summary(rows: list) -> str:
    ms = [m for _, _, m in rows]
    words = sum(m["words"] for m in ms) or 1
    sents = sum(m["sentences"] for m in ms) or 1
    return (f"lessons {len(ms):3d}  words {words:6d}  words/sentence {sum(m['sentwords'] for m in ms) / sents:4.1f}"
            f"  >40w {sum(m['long'] for m in ms):3d}  numbers/1000w {1000 * sum(m['n'] for m in ms) / words:4.0f}"
            f"  refs/lesson {sum(m['refs'] for m in ms) / max(len(ms), 1):4.1f}  figures {sum(m['figs'] for m in ms):3d}"
            f"  no-visual {sum(not m['figs'] and not m['tbls'] for m in ms):3d}"
            f"  raw output {sum(m['dump'] for m in ms):3d}  ids {sum(len(m['ids']) for m in ms):3d}")


def notes(m: dict) -> list[str]:
    density, average = 1000 * m["n"] / m["words"], m["sentwords"] / max(m["sentences"], 1)
    out = []
    if density > LOOK["num"]:
        out.append(f"{density:.0f} numbers per 1,000 words")
    if m["numpara"] > LOOK["numpara"]:
        out.append(f"a paragraph with {m['numpara']} numbers")
    if average > LOOK["sent"]:
        out.append(f"sentences average {average:.0f} words")
    if m["long"]:
        out.append(f"{m['long']} sentence(s) over 40 words")
    if m["para"] > LOOK["para"]:
        out.append(f"a paragraph of {m['para']} words")
    if m["refs"] > LOOK["refs"]:
        out.append(f"{m['refs']} cross-references")
    if m["boxes"] > LOOK["boxes"]:
        out.append(f"{m['boxes']} boxes besides the self-test")
    if not m["figs"] and not m["tbls"]:
        out.append("no figure, chart or table")
    if m["dump"]:
        out.append(f"{m['dump']} raw program output (make it a chart or a small table)")
    return out


def lost_labels(new_files: list[str], old_files: list[str]) -> int:
    def labels(files: list[str]) -> set[str]:
        return {lab for f in files if os.path.exists(f) for lab, _ in booklib.labels_in(f)}
    lost = labels(old_files) - labels(new_files)
    used: dict[str, set[str]] = {}
    for f in booklib.all_source_files():
        for lab in REF.findall(booklib.read(f)):
            if lab in lost:
                used.setdefault(lab, set()).add(booklib.rel(f))
    print(f"\nlabels dropped: {len(lost)}; still referenced somewhere: {len(used)}")
    for lab, where in sorted(used.items()):
        print(f"  ERROR  {lab}  <- {', '.join(sorted(where)[:4])}")
    return len(used)


def main() -> int:
    booklib.utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("chapters", nargs="*", type=int)
    ap.add_argument("--against", help="chapters/ folder of an older copy of the book")
    args = ap.parse_args()
    bad = seen = empty = 0
    for ch in booklib.pick_chapters(args.chapters):
        n = int(ch["n"])
        files = booklib.chapter_files(ch)
        rows = chapter_rows(files, n)
        seen += len(rows)
        if not rows:
            empty += 1
            print(f"ch{n:02d}  NOT MEASURED: no lesson label such as {{#sec-ch{n:02d}-a-name}}")
            continue
        for f, les, m in rows:
            if m["ids"]:
                bad += 1
                print(f"ERROR  {booklib.rel(f)}:{les['line']}: ledger id or tick mark in a lesson: "
                      + ", ".join(sorted(set(m["ids"]))[:6]))
            if args.chapters:
                n_ = notes(m)
                print(f"{'look ' if n_ else 'ok   '} {les['label']:34s} {m['words']:5d}w "
                      f"fig {m['figs']}  " + "; ".join(n_))
        if args.against:
            old = glob.glob(os.path.join(args.against, f"{n:02d}-*.qmd")) + \
                sorted(glob.glob(os.path.join(args.against, f"{n:02d}", "*.qmd")))
            print(f"ch{n:02d} old  {summary(chapter_rows(old, n))}")
            print(f"ch{n:02d} new  {summary(rows)}")
            bad += lost_labels(files, old)
        else:
            print(f"ch{n:02d}  {summary(rows)}")
    print(f"\ncheck_readability: {seen} lesson(s) measured, {empty} chapter(s) without a lesson "
          f"label, {bad} error(s). A report, not a target.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
