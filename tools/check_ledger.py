#!/usr/bin/env python3
"""Check outline/ledger.yml: assumptions (A-), decisions (D-) and open questions (U-).

    python tools/check_ledger.py          # check
    python tools/check_ledger.py --next   # the next free number of each kind

ERRORS (exit 1): the same id twice; an id cited in the project that the ledger does
not define; an entry without a chapter, date or text; an id outside the block that
`blocks:` gives to its chapter (writers who work in parallel each get a block: a
free number is not an owned number).
"""
from __future__ import annotations

import collections
import glob
import os
import re
import sys

import yaml

import booklib

LEDGER = os.path.join(booklib.ROOT, "outline", "ledger.yml")
ID = re.compile(r"(?<![\w-])([ADU])-(\d{3,4})(?![\w-])")


def main() -> int:
    booklib.utf8_console()
    if not os.path.exists(LEDGER):
        print("check_ledger: no outline/ledger.yml; nothing to check")
        return 0
    data = yaml.safe_load(booklib.read(LEDGER)) or {}
    entries = data.get("entries") or []
    blocks = data.get("blocks") or {}
    errors = []
    count = collections.Counter(str(e.get("id")) for e in entries)
    errors += [f"{i} is defined {n} times" for i, n in count.items() if n > 1]
    for e in entries:
        ident = str(e.get("id"))
        m = ID.fullmatch(ident)
        if not m:
            errors.append(f"{ident}: an id is A-, D- or U- and three or four digits")
            continue
        for field in ("chapter", "date", "text"):
            if e.get(field) in (None, ""):
                errors.append(f"{ident}: no `{field}`")
        block = blocks.get(e.get("chapter"))
        if block and not block[0] <= int(m.group(2)) <= block[1]:
            errors.append(f"{ident}: outside the block {block[0]}-{block[1]} of chapter {e['chapter']}")
    looked = 0
    for pattern in ("chapters/**/*.qmd", "appendices/**/*.qmd", "companion/**/*.py", "data/**/*.yml",
                    "outline/plans/*.md", "outline/status.md"):
        for path in glob.glob(os.path.join(booklib.ROOT, pattern), recursive=True):
            looked += 1
            for number, line in enumerate(booklib.read(path).splitlines(), 1):
                for kind, num in ID.findall(line):
                    if f"{kind}-{num}" not in count:
                        errors.append(f"{booklib.rel(path)}:{number}: {kind}-{num} is not in the ledger")
    for line in errors:
        print("ERROR  " + line)
    if "--next" in sys.argv:
        for kind in "ADU":
            used = [int(i[2:]) for i in count if ID.fullmatch(i) and i[0] == kind]
            print(f"next free: {kind}-{max(used, default=0) + 1:03d}")
    print(f"\ncheck_ledger: {len(entries)} entr(ies), {looked} file(s) searched: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
