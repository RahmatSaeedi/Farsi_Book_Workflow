"""Shared helpers for the book's own checkers and drafts (check_coverage.py,
lint_chapter.py, check_readability.py, check_terms.py, ..., draft.py).

File layout they assume (written by tools/gen_stubs.py):
    chapters/NN-slug.qmd          a chapter; long chapters include section files
    chapters/NN/_NN-x-name.qmd    its section files (the leading _ keeps Quarto
                                  from rendering them as pages of their own)
    appendices/X-slug.qmd         an appendix
"""
from __future__ import annotations

import glob
import os
import re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LABEL_RE = re.compile(r"\{#((?:sec|fig|tbl|eq|exm|exr|thm|def|lst)-[A-Za-z0-9_-]+)")
FENCE_RE = re.compile(r"^\s*(```+|~~~+)")


def load_outline() -> dict:
    with open(os.path.join(ROOT, "outline", "chapters.yml"), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def chapters(outline: dict | None = None) -> list[dict]:
    """Every chapter of the outline: a flat `chapters:` list, `parts:`, or both."""
    outline = outline or load_outline()
    out = list(outline.get("chapters") or [])
    for part in outline.get("parts") or []:
        out += part.get("chapters") or []
    return out


def appendices(outline: dict | None = None) -> list[dict]:
    outline = outline or load_outline()
    return list(outline.get("appendices") or [])


def chapter_files(ch: dict) -> list[str]:
    """The chapter's main .qmd followed by its included section files."""
    n = int(ch["n"])
    main = os.path.join(ROOT, "chapters", f"{n:02d}-{ch['slug']}.qmd")
    parts = sorted(glob.glob(os.path.join(ROOT, "chapters", f"{n:02d}", "_*.qmd")))
    return [main] + parts


def appendix_files(outline: dict | None = None) -> list[str]:
    """Each appendix's main .qmd AND the fragments it includes (appendices/X/*.qmd):
    generated answer keys live there, and nobody checked them while they were
    left out of this list."""
    files = [os.path.join(ROOT, "appendices", f"{a['id']}-{a['slug']}.qmd")
             for a in appendices(outline)]
    return files + sorted(glob.glob(os.path.join(ROOT, "appendices", "*", "*.qmd")))


def all_source_files(outline: dict | None = None) -> list[str]:
    outline = outline or load_outline()
    files = [os.path.join(ROOT, "index.qmd")]
    for ch in chapters(outline):
        files += chapter_files(ch)
    files += appendix_files(outline)
    return [f for f in files if os.path.exists(f)]


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def prose_lines(text: str):
    """Yield (line_number, line) for lines outside fenced code blocks and HTML comments."""
    in_fence, fence, in_comment = False, "", False
    for number, line in enumerate(text.splitlines(), 1):
        m = FENCE_RE.match(line)
        if m and not in_comment:
            mark = m.group(1)[0] * 3
            if not in_fence:
                in_fence, fence = True, mark
            elif mark == fence:
                in_fence = False
            continue
        if in_fence:
            continue
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if "<!--" in line and "-->" not in line:
            in_comment = True
            continue
        yield number, line


def labels_in(path: str) -> list[tuple[str, int]]:
    """Every {#sec-..}/{#fig-..}/... label defined in a file, with its line number.

    A figure is included twice (an .svg branch for html/epub and a .pdf branch
    for the PDF) with the same label, so a fig- label repeated inside ONE file
    counts once; the same label in two files is still a duplicate.
    """
    out, seen_fig = [], set()
    for number, line in prose_lines(read(path)):
        for label in LABEL_RE.findall(line):
            if label.startswith("fig-"):
                if label in seen_fig:
                    continue
                seen_fig.add(label)
            out.append((label, number))
    return out


def inline_math_spans(line: str) -> list[tuple[int, int]]:
    """(start, end) of every inline $...$ on a line, found left to right.

    Skips escaped dollars and display-math delimiters; an unmatched opening
    dollar is ignored.
    """
    spans, i, n = [], 0, len(line)
    while i < n:
        if line[i] == "$" and (i == 0 or line[i - 1] != "\\") and not line.startswith("$$", i):
            j = i + 1
            while j < n:
                if line[j] == "$" and line[j - 1] != "\\":
                    break
                j += 1
            if j >= n:
                break
            spans.append((i, j + 1))
            i = j + 1
        else:
            i += 1
    return spans


def rel(path: str) -> str:
    return os.path.relpath(path, ROOT).replace("\\", "/")


# ---- lessons and reader text (check_readability.py, check_terms.py, ...) --------

# A lesson is a heading whose label has a group letter and a name:
# {#sec-ch07-b-damping}. The group heading itself is {#sec-ch07-b}; the fixed
# sections (map, summary, data, ...) have no letter: {#sec-ch07-summary}.
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*(?:\{([^}]*)\})?\s*$")
FA_TO_EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹٫", "0123456789.")


def started(ch: dict) -> bool:
    """Has this chapter real text on disk? Decided from the files, not from
    `status`: a chapter being written is still `planned`, and it is exactly the
    one that needs checking. A stub written by gen_stubs.py does not count."""
    files = [f for f in chapter_files(ch) if os.path.exists(f)]
    return len(files) > 1 or any("STUB. PLANNING METADATA" not in read(f) for f in files)


def pick_chapters(numbers: list[int], outline: dict | None = None) -> list[dict]:
    """The chapters named on the command line, or every chapter with real text."""
    every = chapters(outline)
    if numbers:
        known = {int(c["n"]) for c in every}
        unknown = [n for n in numbers if n not in known]
        if unknown:
            raise SystemExit(f"no such chapter in outline/chapters.yml: {unknown}")
        return [c for c in every if int(c["n"]) in numbers]
    return [c for c in every if started(c)]


def lessons(path: str, n: int) -> list[dict]:
    """[{title, label, line, body}] of every lesson in one file. The body runs to
    the next heading of the same or a higher level; headings inside ::: boxes and
    code are ignored."""
    want = re.compile(rf"#sec-ch{n:02d}-[a-z]\d?-[\w-]+")
    text = read(path)
    lines = text.splitlines()
    heads, depth = [], 0
    for number, line in prose_lines(text):
        if line.startswith(":::"):
            depth = max(depth - 1, 0) if line.strip(": ") == "" else depth + 1
            continue
        m = HEADING_RE.match(line)
        if m and depth == 0:
            heads.append((number, len(m.group(1)), m.group(2), m.group(3) or ""))
    out = []
    for i, (number, level, title, attrs) in enumerate(heads):
        found = want.search(attrs)
        if not found:
            continue
        end = next((h[0] - 1 for h in heads[i + 1:] if h[1] <= level), len(lines))
        out.append({"title": title, "label": found.group(0)[1:], "line": number,
                    "body": "\n".join(lines[number:end])})
    return out


def utf8_console() -> None:
    """The Windows console cannot print Persian unless told to."""
    import sys
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
