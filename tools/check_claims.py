#!/usr/bin/env python3
"""List the sentences that say something is ABSENT: "nobody has measured this",
"the book does not compute it", "no other chapter ...".

    python tools/check_claims.py            # every chapter with real text
    python tools/check_claims.py 3

Such a sentence goes stale without one digit changing: another chapter publishes
the number, or a paper is found. No tool can decide whether it is still true, so
this one only makes sure that nobody has to remember where they are. Read each
one again when the chapter is closed and once more before the book is built.

  scope   the claim covers "every chapter" or "everybody": name what was searched
  claim   an ordinary absence claim
  ERROR   a placeholder left in the reader's text («…», TODO, XXX): exit code 1

When a claim has been checked, say so beside it, and it is no longer listed for 90
days:   <!-- claim-verified: 2027-01-31 searched: glossary, chapters 2-9 -->
"""
from __future__ import annotations

import datetime
import re
import sys

import booklib

UNSCOPED = re.compile(r"هیچ فصل دیگر|هیچ فصلی|هیچ[\s‌]?جای این کتاب|این کتاب ندارد|در این کتاب نیامده|"
                      r"هیچ[\s‌]?کس (?:تاکنون|هنوز|آن را|این را)|تاکنون کسی|هیچ منبعی")
CLAIM = re.compile(r"(?:تاکنون|هنوز) [^.؟!]{0,60}(?:نشده|نکرده|نداریم|ندارد|نیست)|"
                   r"(?:منتشر|اندازه‌گیری|گزارش|مقایسه|محاسبه) (?:نشده|نکرده)|در دست نداریم|موجود نیست|"
                   r"نخوانده‌ایم|نمی‌دانیم")
# «…» with words inside is the templates' placeholder form: «نام فصل», «عدد ۱».
PLACEHOLDER = re.compile(r"\b(?:TODO|FIXME|XXX)\b|«\s*(?:\.\.\.|…)\s*»|\[«")
MARKER = re.compile(r"<!--\s*claim-verified:\s*(\d{4}-\d\d-\d\d)")
FRESH_DAYS = 90


def verified_lines(text: str) -> set[int]:
    """Lines covered by a fresh marker: the marker's own line and the next three."""
    out, today = set(), datetime.date.today()
    for number, line in enumerate(text.splitlines(), 1):
        m = MARKER.search(line)
        if m and (today - datetime.date.fromisoformat(m.group(1))).days <= FRESH_DAYS:
            out.update(range(number, number + 4))
    return out


def main() -> int:
    booklib.utf8_console()
    chosen = booklib.pick_chapters([int(a) for a in sys.argv[1:] if a.isdigit()])
    count = {"ERROR": 0, "scope": 0, "claim": 0}
    files = [f for ch in chosen for f in booklib.chapter_files(ch)]
    for path in files:
        try:
            text = booklib.read(path)
        except FileNotFoundError:
            continue
        checked = verified_lines(text)
        for number, line in booklib.prose_lines(text):
            line = re.sub(r"<!--.*?-->|`[^`]*`", "", line)
            if PLACEHOLDER.search(line):
                kind, m = "ERROR", PLACEHOLDER.search(line)
            elif number in checked:
                continue
            elif UNSCOPED.search(line):
                kind, m = "scope", UNSCOPED.search(line)
            elif CLAIM.search(line):
                kind, m = "claim", CLAIM.search(line)
            else:
                continue
            count[kind] += 1
            near = line[max(0, m.start() - 50): m.end() + 50].strip()
            print(f"{kind:5s}  {booklib.rel(path)}:{number}: … {near} …")
    print(f"\ncheck_claims: {len(chosen)} chapter(s): {count['ERROR']} placeholder(s), "
          f"{count['scope']} claim(s) without a scope, {count['claim']} other claim(s) to read again")
    return 1 if count["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
