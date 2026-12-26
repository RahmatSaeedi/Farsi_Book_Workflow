#!/usr/bin/env python3
r"""Read-only checks of chapter sources: labels, references, RTL/LTR markup, figures, code.

    python tools/lint_chapter.py 6        # chapter 6 (main file + chapters/06/_*.qmd)
    python tools/lint_chapter.py          # every chapter with real text (also unfinished
                                          # ones), the appendices and their fragments

ERRORS (exit 1)
  * a label defined twice anywhere in the book
  * @sec-/@fig-/@tbl-/@eq-/@exm-/@exr- reference to a label that is not defined
  * math wrapped in an LTR span  [$x$]{.ltr}            (breaks the PDF for some expressions)
  * raw LaTeX inside an LTR span [\omega_0]{.ltr}
  * a space just inside inline-math dollars  $ x $      (Pandoc prints it as text)
  * Arabic yeh/kaf (ي ك) instead of Persian (ی ک)
  * a figure with only one of its two branch includes (html/svg and pdf), or no .tex
    source (a single root include ![..](/diagrams/x.svg) counts as complete)
  * a code include whose file does not exist
  * a link to a .qmd file (breaks the EPUB)
  * a citation that no bibliography of _quarto.yml holds, or that two of them define
  * damaged LaTeX: a control character or TAB, a line that starts with the tail of a
    command (`imes`, `heta`: a script turned \t into a tab), a doubled backslash
    before a command in math, a LaTeX command outside math
  * @eq-x [@source]: Pandoc reads one citation with a locator and the source vanishes
  * @sec-... to an empty anchor []{#sec-...} or an unnumbered heading: prints ?@
  * a `|` inside math in a table row (splits the cell): use \mid or \lvert ... \rvert
WARNINGS
  * an answer number directly after a bold section link (prints in front of it)
  * a Latin word of 25 characters or more: it cannot break, and runs into the margin
  * Latin words in Persian prose outside an LTR span / math / code
"""
from __future__ import annotations

import argparse
import os
import re
import sys

import booklib

REF_RE = re.compile(r"(?<![\w/.-])@((?:sec|fig|tbl|eq|exm|exr|thm|def|lst)-[A-Za-z0-9_-]+)")
# one level of brackets may stand inside a span: [[18F]FDG]{.ltr}
LTR_SPAN_RE = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\{\.ltr\}")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
DISPLAY_MATH_RE = re.compile(r"\$\$.*?\$\$", re.S)
# Two accepted forms: a pair of branches (../diagrams/x.svg for html/epub and
# ../diagrams/x.pdf for the PDF), or one include from the project root
# (/diagrams/x.svg), which Quarto renders in every format.
FIG_RE = re.compile(r"!\[[^\]]*\]\((\.\./|/)diagrams/([A-Za-z0-9_.-]+)\.(svg|pdf)\)")
XREF_THEN_CITE_RE = re.compile(r"@(?:sec|fig|tbl|eq|exm|exr)-[\w-]+ +\[@")
ANSWER_AFTER_LINK_RE = re.compile(r"\*\*[^*@]{0,8}@sec-[\w-]+[^*]{0,3}\*\* ?\(?[۱1][.)]")
INCLUDE_RE = re.compile(r"include=\"([^\"]+)\"")
QMD_LINK_RE = re.compile(r"\]\([^)\s]*\.qmd[)#]")
LATIN_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9+/.-]*[A-Za-z0-9]|[A-Za-z]{2,}")
ATTR_RE = re.compile(r"\{[^{}\n]*\}")
LINK_TARGET_RE = re.compile(r"\]\([^)]*\)")
SHORTCODE_RE = re.compile(r"\{\{<.*?>\}\}")
CITE_RE = re.compile(r"\[?-?@[A-Za-z0-9_:.-]+(?:[;,]\s*-?@[A-Za-z0-9_:.-]+)*\]?")

CITE_KEY_RE = re.compile(r"(?<![\w/@.\\-])@([A-Za-z][A-Za-z0-9_:.#$%&+?<>~/-]*)")
XREF_PREFIX = re.compile(r"^(?:sec|fig|tbl|eq|exm|exr|thm|lem|cor|prp|def|lst)-")
BIB_KEY_RE = re.compile(r"@(?!comment|string|preamble)\w+\s*\{\s*([^,\s}]+)", re.I)
MACRO_RE = re.compile(r"\\[A-Za-z]{2,}")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
# What is left of \times, \theta, \frac, \alpha, \nabla, \rho, \rightarrow, \text when
# a script has read \t, \f, \a, \n or \r as a control character.
TAIL_RE = re.compile(r"^\s*(?:imes|heta|rac\{|lpha|abla|ho[_^ $]|ightarrow|ext\{|eq[ $\\])")
# "\\" before a letter is a legitimate row separator inside these environments.
ROWS_RE = re.compile(r"\\begin\{(\w*matrix|cases|aligned|alignedat|gathered|array|split)\*?\}"
                     r".*?\\end\{\1\*?\}", re.S)
DOUBLED_RE = re.compile(r"\\\\([A-Za-z]{2,})")


def bibliography() -> tuple[set[str], list[str]]:
    """Keys of the .bib files that _quarto.yml lists, and the keys defined twice."""
    import yaml
    config = yaml.safe_load(booklib.read(os.path.join(booklib.ROOT, "_quarto.yml"))) or {}
    listed = config.get("bibliography") or []
    where: dict[str, str] = {}
    errors = []
    for rel in [listed] if isinstance(listed, str) else listed:
        path = os.path.join(booklib.ROOT, rel)
        if not os.path.exists(path):
            errors.append(f"_quarto.yml: bibliography {rel} does not exist")
            continue
        for key in BIB_KEY_RE.findall(booklib.read(path)):
            if key in where:
                errors.append(f"{rel}: citation key {key} is already defined in {where[key]}")
            where.setdefault(key, rel)
    return set(where), errors


def anchors_without_number(paths: list[str]) -> set[str]:
    """sec- labels that stand only on an empty span or an unnumbered heading. The label
    exists, so "is it defined?" is satisfied, but Quarto has no number to print."""
    heads, bare = set(), set()
    for path in paths:
        if not os.path.exists(path):
            continue
        text = "\n".join(line for _, line in booklib.prose_lines(booklib.read(path)))
        for label, attrs in re.findall(r"^#+ .*\{#(sec-[\w-]+)([^}\n]*)\}", text, re.M):
            unnumbered = ".unnumbered" in attrs or re.search(r"(^|\s)-(\s|$)", attrs)
            (bare if unnumbered else heads).add(label)
        bare |= set(re.findall(r"\[\]\{#(sec-[\w-]+)", text))
    return bare - heads


def damaged_latex(raw: str) -> list[tuple[int, str]]:
    """(line, problem) for what scripted edits do to LaTeX. Nothing shows in an editor."""
    out = []
    prose = {n for n, _ in booklib.prose_lines(raw)}
    for number, line in enumerate(raw.split("\n"), 1):
        if CONTROL_RE.search(line):
            out.append((number, f"control character U+{ord(CONTROL_RE.search(line).group()):04X}"))
        if number in prose and "\t" in line:
            out.append((number, "TAB in the text (a script read \\t as a tab?)"))
        if number in prose and TAIL_RE.match(line):
            out.append((number, f"line starts with the tail of a LaTeX command: {line.strip()[:30]}"))
    text = "\n".join(line if n in prose else "" for n, line in enumerate(raw.split("\n"), 1))
    for m in re.finditer(r"\$\$.*?\$\$|\$(?:\\.|[^$\\\n])+\$", text, flags=re.S):
        body = ROWS_RE.sub(lambda r: " " * len(r.group()), m.group())
        for d in DOUBLED_RE.finditer(body):
            out.append((text.count("\n", 0, m.start() + d.start()) + 1,
                        f"doubled backslash before {d.group(1)}: prints as plain text"))
    return out


def strip_display_math(text: str) -> str:
    return DISPLAY_MATH_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def lint_file(path: str, defined: set[str], cites: set[str], anchors: set[str] = frozenset()) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    name = booklib.rel(path)
    with open(path, "rb") as fh:
        if fh.read(3) == b"\xef\xbb\xbf":
            # a byte-order mark hides the first line from Pandoc: an included file's
            # opening heading is then printed as plain text
            errors.append(f"{name}:1: UTF-8 byte-order mark at the start of the file")
    raw = booklib.read(path)
    errors += [f"{name}:{number}: {problem}" for number, problem in damaged_latex(raw)]
    text = strip_display_math(raw)
    figures: dict[str, set[str]] = {}

    in_ltr = False                    # inside a `::: {.ltr}` block (English text)
    for number, line in booklib.prose_lines(text):
        where = f"{name}:{number}"
        if line.strip().startswith("::: {.ltr}"):
            in_ltr = True
        elif in_ltr and line.strip() == ":::":
            in_ltr = False
        bare = INLINE_CODE_RE.sub("", line)
        if "ي" in bare or "ك" in bare:
            errors.append(f"{where}: Arabic yeh/kaf (ي ك); use Persian ی ک")
        if QMD_LINK_RE.search(bare):
            errors.append(f"{where}: link to a .qmd file; use @sec-... instead")
        for inner in LTR_SPAN_RE.findall(bare):
            if "$" in inner:
                errors.append(f"{where}: math inside an LTR span: [{inner}]{{.ltr}}")
            elif "\\" in inner:
                errors.append(f"{where}: raw LaTeX inside an LTR span: [{inner}]{{.ltr}}")
        math_spans = booklib.inline_math_spans(bare)
        for start, end in math_spans:
            inner = bare[start + 1:end - 1]
            if inner != inner.strip():
                errors.append(f"{where}: space just inside inline-math dollars: {bare[start:end]}")
        for label in REF_RE.findall(bare):
            if label not in defined:
                errors.append(f"{where}: reference to undefined label @{label}")
            elif label in anchors:
                errors.append(f"{where}: @{label} is an empty anchor or an unnumbered heading and prints "
                              "?@; refer to the section that holds it")
        for m in XREF_THEN_CITE_RE.finditer(bare):
            errors.append(f"{where}: a citation directly after a cross-reference vanishes in print; put it "
                          f"first, or a word between them: {m.group(0)}")
        if ANSWER_AFTER_LINK_RE.match(line):
            warnings.append(f"{where}: the answer number prints in front of the section link; end the label "
                            "with a backslash and start the answer on a new line")
        for key in CITE_KEY_RE.findall(LTR_SPAN_RE.sub("", bare)):
            key = key.rstrip(".,:;!?-")
            if key and not XREF_PREFIX.match(key) and key not in cites:
                errors.append(f"{where}: citation @{key} is in no bibliography of _quarto.yml")
        if bare.lstrip().startswith("|"):
            for m in re.finditer(r"\$[^$|]*(?<!\\)\|[^$|]*\$", bare):
                if m.group().count("\\") and not m.group()[1:2].isspace():
                    errors.append(f"{where}: `|` inside math in a table row: {m.group()[:40]}")
        for prefix, base, ext in FIG_RE.findall(re.sub(r"<!--.*?-->", "", line)):
            figures.setdefault(base, set()).update({"svg", "pdf"} if prefix == "/" else {ext})
        # Latin words left in Persian prose
        probe = bare
        for start, end in reversed(math_spans):
            probe = probe[:start] + probe[end:]
        probe = LTR_SPAN_RE.sub("", probe)
        probe = SHORTCODE_RE.sub("", probe)
        probe = LINK_TARGET_RE.sub("]", probe)
        probe = ATTR_RE.sub("", probe)
        probe = CITE_RE.sub("", probe)
        if in_ltr or probe.lstrip().startswith((":::", "<", "|--", "|:-")):
            continue
        for macro in MACRO_RE.findall(probe):
            errors.append(f"{where}: LaTeX command outside math: {macro} (a missing $?)")
        for word in re.findall(r"[A-Za-z0-9_./:-]{25,}", 
                               LINK_TARGET_RE.sub("]", ATTR_RE.sub("", LTR_SPAN_RE.sub(r" \1 ", bare)))):
            if "://" not in word:
                warnings.append(f"{where}: {len(word)} Latin characters without a break: {word}")
        latin = [w for w in LATIN_WORD_RE.findall(MACRO_RE.sub(" ", probe))]
        if latin:
            warnings.append(f"{where}: Latin outside an LTR span: {' '.join(latin[:6])}")

    for number, line in enumerate(raw.splitlines(), 1):
        for target in INCLUDE_RE.findall(line):
            if line.lstrip().startswith(("```", "~~~")) and not os.path.exists(
                    os.path.join(booklib.ROOT, target)):
                errors.append(f"{name}:{number}: code include not found: {target}")

    for base, exts in figures.items():
        if exts != {"svg", "pdf"}:
            errors.append(f"{name}: figure '{base}' needs both an .svg (html) and a .pdf include")
        if not os.path.exists(os.path.join(booklib.ROOT, "diagrams", base + ".tex")):
            errors.append(f"{name}: figure '{base}' has no diagrams/{base}.tex")
    return errors, warnings


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("chapters", nargs="*", type=int)
    ap.add_argument("--all-warnings", action="store_true", help="print every warning")
    args = ap.parse_args()
    outline = booklib.load_outline()

    # labels: book-wide, because references cross chapters
    defined: dict[str, str] = {}
    cites, errors = bibliography()
    for path in booklib.all_source_files(outline):
        for label, number in booklib.labels_in(path):
            here = f"{booklib.rel(path)}:{number}"
            if label in defined:
                errors.append(f"{here}: label {label} is already defined at {defined[label]}")
            else:
                defined[label] = here

    anchors = anchors_without_number(booklib.all_source_files(outline))
    targets: list[str] = []
    for ch in booklib.chapters(outline):
        if args.chapters:
            if int(ch["n"]) in args.chapters:
                targets += booklib.chapter_files(ch)
        elif booklib.started(ch):      # by its files, not its status: see booklib.started
            targets += booklib.chapter_files(ch)
    if not args.chapters:
        targets += [os.path.join(booklib.ROOT, "index.qmd")] + booklib.appendix_files(outline)

    warnings: list[str] = []
    for path in targets:
        if os.path.exists(path):
            e, w = lint_file(path, set(defined), cites, anchors)
            errors += e
            warnings += w

    for line in errors:
        print("ERROR  " + line)
    shown = warnings if args.all_warnings else warnings[:25]
    for line in shown:
        print("warn   " + line)
    if len(warnings) > len(shown):
        print(f"warn   ... and {len(warnings) - len(shown)} more (--all-warnings)")
    print(f"\n{len(targets)} file(s), {len(defined)} labels in the book: "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
