#!/usr/bin/env python3
"""The exact word: picture words in key sentences, traps, and terms never taught.

    python tools/check_terms.py              # every chapter with real text
    python tools/check_terms.py 3            # chapter 3, every finding listed
    python tools/check_terms.py 3 --all      # + picture words in running text
    python tools/check_terms.py 3 --against DIR   # DIR = chapters/ of an older copy:
                                                  # glossary terms that disappeared

Three questions (outline/readability-standard.md, "The exact word"):

  KEY    a nickname from outline/picture-words.yml stands where the technical term
         belongs, in a sentence that is read alone: a heading, a key-idea box, a
         question, a caption, a table, the summary. Always replace it. In running
         text it is listed only with --all: a marked comparison may stay there.
  trap   an expression a Persian reader can misread («چهار برابر کمتر», «نه درصد»).
  term   a glossary term whose `first_chapter` is this chapter but which the text
         never uses, or never introduces in bold with its English name.

Exit code 1 for KEY findings and for terms the chapter never uses. The tool knows
only the words in its lists: a clean run does not prove that a chapter is clear.
Only the language review can say that; add the nicknames it finds to the list.
"""
from __future__ import annotations

import argparse
import csv
import glob
import os
import re
import sys

import yaml

import booklib

GLOSSARY = os.path.join(booklib.ROOT, "glossary", "terms-fa-en.csv")
WORDS = os.path.join(booklib.ROOT, "outline", "picture-words.yml")
KEY_BOX = ("ایده اصلی", "ایدهٔ اصلی", "خودتان را بیازمایید", "پیش از ادامه")
KEY_SECTION = re.compile(r"#sec-(?:ch\d\d-)?(?:summary|assess|exercises|solutions|vocab)\b")
KEY_DIV = re.compile(r"\{[^}]*#ex[mr]-")
LETTER = r"[\u0600-\u06FF]"


def strip(line: str) -> str:
    """Reader text only: no math, link targets, attributes, comments or labels."""
    line = re.sub(r"`[^`]*`|\$[^$]*\$", " ", line)
    return re.sub(r"\]\([^)]*\)|\{[^}]*\}|<!--.*?-->|@[\w-]+", " ", line)


def norm(text: str) -> str:
    """Spelling variants count as one: half-space = space, no vowel or ezafe marks."""
    text = re.sub(r"[\u064b-\u0652\u0654]", "", text.replace("ۀ", "ه"))
    return re.sub(r"[\u200c\s]+", " ", text)


def scan(path: str, words: list[dict], traps: list[dict]):
    """(kind, line, match, better, context) for every listed word in one file."""
    boxes: list[str] = []
    section_level, caption = 0, False
    for number, raw in booklib.prose_lines(booklib.read(path)):
        if raw.startswith(":::"):
            if raw.strip(": ") == "":
                if boxes:
                    boxes.pop()
            else:
                boxes.append("KEY" if KEY_DIV.search(raw) else "")
            continue
        head = booklib.HEADING_RE.match(raw)
        if head and boxes:
            if head.group(2).startswith(KEY_BOX):
                boxes[-1] = "KEY"
        elif head:
            level = len(head.group(1))
            if KEY_SECTION.search(raw):
                section_level = level
            elif section_level and level <= section_level:
                section_level = 0
        if raw.startswith("!["):
            caption = True
        key = bool(head or section_level or caption or "KEY" in boxes or raw.startswith(("|", ": ")))
        if caption and "](" in raw:
            caption = False
        text = strip(raw)
        for entry, always in [(w, False) for w in words] + [(t, True) for t in traps]:
            for m in re.finditer(rf"(?<!{LETTER})(?:{entry['word']})", text):
                near = text[max(0, m.start() - 45): m.end() + 45]
                if entry.get("ok") and re.search(entry["ok"], near):
                    continue
                yield ("trap" if always else "KEY" if key else "text", number,
                       m[0].strip(), entry["term"], " ".join(near.split()))


def forms(fa: str) -> list[str]:
    return [norm(f).strip() for f in re.split(r"[;؛/]| یا ", fa) if f.strip()]


def chapter_terms(n: int) -> list[dict]:
    if not os.path.exists(GLOSSARY):
        return []
    with open(GLOSSARY, encoding="utf-8-sig") as fh:
        return [r for r in csv.DictReader(fh) if str(r.get("first_chapter") or "").strip() == str(n)]


def taught(n: int, raw: str) -> tuple[list[str], list[str]]:
    """(terms never used, terms used but never introduced in bold + English)."""
    text = norm(strip(raw.replace("\n", " ")))
    bold = [norm(b) for b in re.findall(r"\*\*(.+?)\*\*", raw, flags=re.S)]
    english = " ".join(re.findall(r"\[([^\]]*)\]\{\.ltr\}", raw)).lower()
    missing, unnamed = [], []
    for row in chapter_terms(n):
        name = f"«{row['fa']}» ({row['en']})"
        if not any(f in text for f in forms(row["fa"])):
            missing.append(name)
        elif not any(f in b for f in forms(row["fa"]) for b in bold) \
                or re.sub(r"\s*\([^)]*\)", "", row["en"]).strip().lower() not in english:
            unnamed.append(name)
    return missing, unnamed


def read_all(files: list[str]) -> str:
    return "\n".join(booklib.read(f) for f in files if os.path.exists(f))


def main() -> int:
    booklib.utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("chapters", nargs="*", type=int)
    ap.add_argument("--all", action="store_true", help="also list picture words in running text")
    ap.add_argument("--against", help="chapters/ folder of an older copy of the book")
    args = ap.parse_args()
    data = {}
    if os.path.exists(WORDS):
        with open(WORDS, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
    words, traps = data.get("words") or [], data.get("traps") or []

    total = {"KEY": 0, "text": 0, "trap": 0, "missing": 0, "unnamed": 0, "terms": 0}
    chosen = booklib.pick_chapters(args.chapters)
    for ch in chosen:
        n, files = int(ch["n"]), booklib.chapter_files(ch)
        for path in files:
            if not os.path.exists(path):
                continue
            for kind, line, word, better, near in scan(path, words, traps):
                total[kind] += 1
                if kind != "text" or args.all:
                    print(f"{kind:5s}  {booklib.rel(path)}:{line}: «{word}» -> {better}\n         … {near} …")
        raw = read_all(files)
        missing, unnamed = taught(n, raw)
        total["terms"] += len(chapter_terms(n))
        total["missing"] += len(missing)
        total["unnamed"] += len(unnamed)
        for name in missing:
            print(f"ERROR  ch{n:02d}: glossary term of this chapter is never used: {name}")
        for name in unnamed:
            print(f"term   ch{n:02d}: never introduced in bold with its English name: {name}")
        if args.against:
            old = norm(strip(read_all(
                glob.glob(os.path.join(args.against, f"{n:02d}-*.qmd")) +
                glob.glob(os.path.join(args.against, f"{n:02d}", "*.qmd"))).replace("\n", " ")))
            new = norm(strip(raw.replace("\n", " ")))
            with open(GLOSSARY, encoding="utf-8-sig") as fh:
                for row in csv.DictReader(fh):
                    before = sum(old.count(f) for f in forms(row["fa"]))
                    if before and not any(f in new for f in forms(row["fa"])):
                        print(f"gone   ch{n:02d}: «{row['fa']}» ({row['en']}), {before} use(s) before")

    print(f"\ncheck_terms: {len(chosen)} chapter(s) against {len(words)} picture word(s), {len(traps)} trap(s) "
          f"and {total['terms']} glossary term(s) with a first_chapter: "
          f"{total['KEY']} in key sentences, {total['text']} in running text, {total['trap']} trap(s), "
          f"{total['missing']} term(s) never used, {total['unnamed']} never introduced.")
    print("Known words only: a clean run does not replace the language review.")
    return 1 if total["KEY"] or total["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
