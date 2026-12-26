#!/usr/bin/env python3
"""Write theme/label-numbers.json: the printed number of every label in the chapters.

    python tools/gen_label_numbers.py            # write the file
    python tools/gen_label_numbers.py --check    # compare with the built volumes in _volumes/

A volume holds only some chapters. theme/volume-xref.lua uses this table to name the exact
section, figure, table, equation, example or exercise that stands in ANOTHER volume.
The numbers follow Quarto's rule: chapter number, then the order of appearance.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = re.compile(r"^\s*\{\{<\s*include\s+(\S+)\s*>\}\}\s*$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
HEAD = re.compile(r"^(#{1,6})\s+(.*)$")
SPAN = re.compile(r"\{#(sec-[\w.-]+)[^}]*\}")
ITEM = re.compile(r"\{[^{}]*#((fig|tbl|eq|exm|exr)-[\w.-]+)[^{}]*\}")


def lines_of(path):
    base = os.path.dirname(path)
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = INC.match(line)
            if m:
                p = m.group(1).strip("\"'")
                p = os.path.join(ROOT, p.lstrip("/")) if p.startswith("/") else os.path.join(base, p)
                if p.endswith((".qmd", ".md")):
                    yield from lines_of(p)
                    continue
            yield line.rstrip("\n")


def chapter_labels(n, path, depth):
    out, titles = {}, []
    lev = [0] * 7
    count = dict.fromkeys(("fig", "tbl", "eq", "exm", "exr"), 0)
    current, fence, comment = str(n), None, False
    for line in lines_of(path):
        f = FENCE.match(line)
        if fence:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not line.strip().strip(fence[0]):
                fence = None
            continue
        if f:
            fence = f.group(1)
            continue
        if comment:
            comment = "-->" not in line
            continue
        if line.lstrip().startswith("<!--"):
            comment = "-->" not in line
            continue
        h = HEAD.match(line)
        if h:
            d, text = len(h.group(1)), h.group(2)
            numbered = d <= depth and ".unnumbered" not in text and "{-}" not in text
            in_div = chapter_labels.div > 0
            if numbered and not in_div:
                if d > 1:
                    lev[d] += 1
                    for k in range(d + 1, 7):
                        lev[k] = 0
                    current = ".".join([str(n)] + [str(x) for x in lev[2:d + 1]])
                    titles.append((current, re.sub(r"\s*\{#.*$", "", text)))
        s = line.strip()
        if s.startswith(":::"):
            if re.match(r":::+\s*$", s):
                chapter_labels.div = max(0, chapter_labels.div - 1)
            else:
                chapter_labels.div += 1
        for m in SPAN.finditer(line):
            out[m.group(1)] = current
        for m in ITEM.finditer(line):
            lab, kind = m.group(1), m.group(2)
            if lab not in out:
                count[kind] += 1
                out[lab] = f"{n}.{count[kind]}"
    return out, titles


chapter_labels.div = 0


def table():
    import yaml
    with open(os.path.join(ROOT, "_quarto.yml"), encoding="utf-8") as fh:
        depth = yaml.safe_load(fh).get("number-depth", 6)
    out, titles = {}, {}
    folder = os.path.join(ROOT, "chapters")
    for name in sorted(os.listdir(folder)):
        m = re.match(r"(\d\d)-.*\.qmd$", name)
        if m:
            chapter_labels.div = 0
            labs, t = chapter_labels(int(m.group(1)), os.path.join(folder, name), depth)
            out.update(labs)
            titles[int(m.group(1))] = t
            if chapter_labels.div:
                print(f"warning: chapter {m.group(1)}: {chapter_labels.div} open div(s) at the end")
    folder = os.path.join(ROOT, "appendices")
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        m = re.match(r"([A-Z])-.*\.qmd$", name)
        if m:
            chapter_labels.div = 0
            out.update(chapter_labels(m.group(1), os.path.join(folder, name), depth)[0])
    return out, titles


def check(out, titles):
    """Compare section numbers and the highest item numbers with the built PDFs."""
    import glob
    import pymupdf
    words = {"fig": "شکل", "tbl": "جدول", "exm": "مثال", "exr": "تمرین"}
    bad = 0
    for pdf in sorted(glob.glob(os.path.join(ROOT, "_volumes", "*-vol*.pdf"))):
        doc = pymupdf.open(pdf)
        text = "\n".join(p.get_text() for p in doc)
        text = text.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
        heads = set(re.findall(r"(?<![\d.])(\d{1,2}(?:\.\d{1,2}){1,4})(?![\d.])", text))
        for ch in titles:
            if not re.search(rf"(?<![\d.]){ch}\.1(?![\d.])", text) or f"{ch}.2.1" not in heads:
                continue
            miss = [n for n, _ in titles[ch] if n not in heads]
            row = []
            for kind, word in words.items():
                top = max([int(v.split(".")[1]) for k, v in out.items() if k.startswith(f"{kind}-ch{ch:02d}")] or [0])
                got = [int(x) for x in re.findall(rf"{word}\s*{ch}\.(\d+)", text)]
                got += [int(x) for x in re.findall(rf"{ch}\.(\d+)\s*{word}", text)]
                row.append(f"{kind} {top}/{max(got or [0])}")
                bad += top != max(got or [0])
            bad += len(miss)
            print(os.path.basename(pdf)[-9:-4], ch, " ".join(row), "missing sections:", miss[:6])
    print("differences:", bad)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out, titles = table()
    if "--check" in sys.argv:
        check(out, titles)
        return 0
    path = os.path.join(ROOT, "theme", "label-numbers.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=0, sort_keys=True)
    print(f"gen_label_numbers: {len(out)} labels -> theme/label-numbers.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
