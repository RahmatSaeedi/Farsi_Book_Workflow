#!/usr/bin/env python3
"""The only way a chapter writer changes a shared file. Locked, so many can run at once.

    python tools/add_shared.py glossary rows.csv    # en,fa,abbr,notes,first_chapter (no header)
    python tools/add_shared.py constants new.yml    # same six fields as data/constants.yml
    python tools/add_shared.py bib new.bib          # entries whose key does not exist yet
    python tools/add_shared.py ledger new.yml       # list of {kind: A|D|U, chapter, text}; prints ids
    python tools/add_shared.py cover items.yml      # {plan05-1: [sec-ch04-a-x], ...}: adds, never removes
    python tools/add_shared.py status 6 written     # planned | drafting | written | verified

An existing row, constant or entry is never overwritten: a conflict is printed and the
existing one stays. Use it, or report the conflict to the coordinator.
"""
from __future__ import annotations

import csv
import datetime
import io
import os
import re
import sys
import time

import yaml

import booklib
import slots

R = booklib.ROOT
P = {"glossary": "glossary/terms-fa-en.csv", "constants": "data/constants.yml", "bib": "references.bib",
     "ledger": "outline/ledger.yml", "cover": "outline/coverage.yml", "status": "outline/chapters.yml"}


def write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    for left in range(60, -1, -1):          # on Windows a reader blocks the replacement
        try:
            return os.replace(tmp, path)
        except PermissionError:
            if not left:
                raise
            time.sleep(0.5)


def glossary(old, new):
    rows = list(csv.reader(io.StringIO(old)))
    by = {r[0].strip().lower(): r for r in rows[1:] if r}
    fas = {r[1].strip(): r[0] for r in rows[1:] if len(r) > 1}
    for r in csv.reader(io.StringIO(new)):
        if not r or r[0].strip().lower() == "en":
            continue
        if len(r) != 5:
            sys.exit(f"a row needs 5 columns (no comma inside notes): {r}")
        r = [c.strip() for c in r]
        have = by.get(r[0].lower())
        if have is None:
            if r[1] in fas:
                print(f"note: «{r[1]}» already translates '{fas[r[1]]}'; '{r[0]}' added too")
            rows.append(r)
            by[r[0].lower()] = r
            fas[r[1]] = r[0]
            print("added:", r[0])
        elif have[1] != r[1]:
            print(f"CONFLICT: '{r[0]}' is already «{have[1]}», not «{r[1]}»: use the existing word")
        elif not have[4] and r[4]:
            have[4] = r[4]
            print(f"first_chapter {r[4]}:", r[0])
        elif have[4] != r[4]:
            print(f"kept: '{r[0]}' is taught in chapter {have[4]}")
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def constants(old, new):
    sys.path.insert(0, os.path.join(R, "companion"))
    import bookdata
    have, add = yaml.safe_load(old), yaml.safe_load(new) or {}
    good = {}
    for k, rec in add.items():
        if bookdata.problems(rec):
            sys.exit(f"{k}: {bookdata.problems(rec)}")
        if k in have:
            print(f"{'same' if have[k]['value'] == rec['value'] else 'CONFLICT'}: {k} = {have[k]['value']} stays")
        else:
            good[k] = rec
            print("added:", k)
    return old.rstrip() + "\n" + (yaml.safe_dump(good, allow_unicode=True, sort_keys=False, width=110)
                                  if good else "")


def bib(old, new):
    have = set(re.findall(r"^@\w+\{([^,\s]+)", old, re.M))
    for e in re.split(r"(?=^@\w+\{)", new, flags=re.M):
        m = re.match(r"@\w+\{([^,\s]+)", e)
        if not m:
            continue
        if m[1] in have:
            print("kept existing:", m[1])
        else:
            have.add(m[1])
            old = old.rstrip() + "\n" + e.strip() + "\n"
            print("added:", m[1])
    return old


def ledger(old, new):
    for e in yaml.safe_load(new) or []:
        k = e["kind"]
        n = max([int(x) for x in re.findall(rf"\bid: {k}-(\d+)", old)] or [0]) + 1
        text = str(e["text"]).replace("\\", "/").replace('"', "'").replace("\n", " ")
        day = datetime.date.today().isoformat()
        old = old.rstrip() + f'\n  - {{id: {k}-{n:03d}, chapter: {e["chapter"]}, date: "{day}", text: "{text}"}}\n'
        print(f"{k}-{n:03d}: {text[:70]}")
    return old


def cover(old, new):
    for ident, secs in (yaml.safe_load(new) or {}).items():
        def add(m):                         # sections that others wrote stay in the list
            have = [s.strip() for s in m[2].split(",") if s.strip()]
            return m[1] + "[" + ", ".join(dict.fromkeys(have + list(secs))) + "]"
        old, n = re.subn(rf"(\{{id: {re.escape(ident)}, .*sections: )\[([^\]]*)\]", add, old)
        print(f"{ident}: {'ok' if n == 1 else f'ERROR, {n} rows'}")
    return old


def main():
    booklib.utf8_console()
    if len(sys.argv) < 3 or sys.argv[1] not in P:
        sys.exit(__doc__)
    what = sys.argv[1]
    path = os.path.join(R, P[what])
    with slots.slot("shared", 1, 600):
        old = booklib.read(path)
        if what == "status" and (len(sys.argv) < 4 or not sys.argv[2].isdigit()):
            sys.exit("status: usage is `status 6 written`. Only chapters have a status; say in your report "
                     "that an appendix is finished. Nothing was changed.")
        if what == "status":
            text, n = re.subn(rf"(\{{n: {int(sys.argv[2])}, slug: .*status: )\w+", rf"\g<1>{sys.argv[3]}", old)
            if n != 1 or sys.argv[3] not in ("planned", "drafting", "written", "verified"):
                sys.exit("status: no such chapter or status")
            print("ok")
        else:
            text = globals()[what](old, booklib.read(sys.argv[2]))
        if what in ("constants", "ledger", "cover", "status"):
            yaml.safe_load(text)
        write(path, text)


if __name__ == "__main__":
    main()
