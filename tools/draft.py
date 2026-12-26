#!/usr/bin/env python3
"""Render a few chapters on their own into _draft/, leaving _book/ alone.

    python tools/draft.py 6              # chapter 6: HTML + PDF + EPUB
    python tools/draft.py 1 6 A          # chapters 1 and 6 and appendix A
    python tools/draft.py 6 --to pdf     # one format only (faster)
    python tools/draft.py 6 --no-render  # only report the page counts of the last draft

Why: `quarto render` always builds the whole book and empties _book/ first.
While a chapter is being written we want a quick PDF of that chapter alone, to
check right-to-left layout, math, tables and code on the printed page. The page
count is information, never a target: a minimum page count produces padding
(docs/WORKFLOW.md, section 2). A copy of the PDF and of LaTeX's log stays in
_drafts/, and characters that no font could print are reported. A lock file
(.render.lock) keeps two renders from running at once. This writes the scratch profile
_quarto-draft.yml (chapter list + output-dir _draft) and runs
`quarto render --profile draft`. Cross-references to chapters that are not in
the draft show as "?@sec-..." -- expected in a draft, not an error.
"""
from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import booklib  # noqa: E402
import check_env  # noqa: E402
import build_all  # noqa: E402  (stale_figures)
import check_glyphs  # noqa: E402
import slots  # noqa: E402

DRAFT = os.path.join(ROOT, "_draft")
PROFILE = os.path.join(ROOT, "_quarto-draft.yml")
LOCK = os.path.join(ROOT, ".render.lock")


def _holder_is_dead(lock_path: str) -> bool:
    """True only when the pid recorded in the lock is DEFINITELY not running.

    Fail-safe by design: any unreadable lock, unparsable pid, or failed
    process query returns False, so we keep waiting rather than risk two
    concurrent renders (they share .quarto/ and the draft profile).
    """
    try:
        with open(lock_path, encoding="utf-8") as fh:
            pid = int(fh.read().split()[0])
    except Exception:
        return False
    if pid <= 0 or pid == os.getpid():
        return False
    if os.name == "nt":
        import subprocess
        try:
            out = subprocess.run(
                ["tasklist", "/FI", "PID eq %d" % pid, "/NH"],
                capture_output=True, text=True, timeout=20,
            ).stdout
        except Exception:
            return False
        if not out.strip():
            return False
        return str(pid) not in out
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except Exception:
        return False
    return False


def acquire_lock(timeout_s: float = 6 * 3600) -> None:
    """Exclusive render lock: several writers may call draft.py, but never
    two renders at once (they share .quarto/ and the draft profile)."""
    import time
    t0 = time.time()
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {time.ctime()}\n".encode())
            os.close(fd)
            return
        except FileExistsError:
            if _holder_is_dead(LOCK):
                print("draft: lock holder is gone; clearing stale lock",
                      flush=True)
                try:
                    os.remove(LOCK)      # crashed/killed render
                except FileNotFoundError:
                    pass                 # someone else cleared it first
                continue
            try:
                stale = time.time() - os.path.getmtime(LOCK) > 3 * 3600
                if stale:
                    os.remove(LOCK)      # stale lock, holder unknown
            except FileNotFoundError:
                continue                 # released between two checks: try again
            if stale:
                continue
            if time.time() - t0 > timeout_s:
                sys.exit("draft: timed out waiting for the render lock")
            print("draft: waiting for another render to finish ...", flush=True)
            time.sleep(30)


def release_lock() -> None:
    try:
        os.remove(LOCK)
    except OSError:
        pass


def resolve(keys: list[str]) -> tuple[list[dict], list[dict]]:
    out = booklib.load_outline()
    chapters = {str(c["n"]): c for c in booklib.chapters(out)}
    appendices = {str(a["id"]).upper(): a for a in booklib.appendices(out)}
    chosen_ch, chosen_ap = [], []
    for key in keys:
        if key.lstrip("0") in chapters or key in chapters:
            chosen_ch.append(chapters.get(key) or chapters[key.lstrip("0")])
        elif key.upper() in appendices:
            chosen_ap.append(appendices[key.upper()])
        else:
            sys.exit(f"draft: '{key}' is neither a chapter number nor an appendix id in the outline")
    return chosen_ch, chosen_ap


def write_profile(chapters: list[dict], appendices: list[dict]) -> None:
    lines = ["# scratch profile written by tools/draft.py -- safe to delete",
             "project:", "  output-dir: _draft", "book:", "  chapters:", "    - index.qmd"]
    lines += [f"    - chapters/{int(c['n']):02d}-{c['slug']}.qmd" for c in chapters]
    if appendices:
        lines.append("  appendices:")
        lines += [f"    - appendices/{a['id']}-{a['slug']}.qmd" for a in appendices]
    if chapters:   # true chapter number in the EPUB (PDF: theme/chapter-number.lua)
        lines += ["format:", "  epub:", f"    number-offset: [{int(chapters[0]['n']) - 1}]"]
    with open(PROFILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def page_report(chapters: list[dict]) -> None:
    import pymupdf
    pdfs = glob.glob(os.path.join(DRAFT, "*.pdf"))
    if not pdfs:
        print("draft: no PDF in _draft/")
        return
    doc = pymupdf.open(pdfs[0])
    # level-1 bookmarks are the chapters (parts are absent in a draft)
    marks = [(title, page) for level, title, page in doc.get_toc() if level == 1]
    print(f"\n=== pages ({os.path.basename(pdfs[0])}: {doc.page_count} in total) ===")
    estimate = {c["title_fa"]: c.get("pages") for c in chapters}
    for i, (title, page) in enumerate(marks):
        end = marks[i + 1][1] if i + 1 < len(marks) else doc.page_count + 1
        want = next((b for t, b in estimate.items() if t and t[:12] in title), None)
        note = f"   (planning estimate {want})" if want else ""
        print(f"  {end - page:4d} pp  {title}{note}")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("items", nargs="+", help="chapter numbers and/or appendix ids")
    ap.add_argument("--to", help="render one format only: pdf, html or epub")
    ap.add_argument("--no-render", action="store_true", help="only report page counts")
    args = ap.parse_args()

    chapters, appendices = resolve(args.items)
    if args.to == "pdf" and not args.no_render and "BOOK_SLOT" not in os.environ:
        # Stale figures are built here, once; the render runs in a folder of its own
        # (tools/slots.py), so several writers can render at the same time.
        todo = needed_figures(build_all.stale_figures(), chapters, appendices)
        if todo and subprocess.run([sys.executable, "tools/build_diagrams.py", *todo], cwd=ROOT,
                                   env=check_env.tex_env()).returncode:
            sys.exit("draft: a figure failed to build")
        return slots.render(sys.argv[1:], _name(args.items))
    if not args.no_render:
        acquire_lock()
    try:
        return _run(args, chapters, appendices)
    finally:
        if not args.no_render:
            release_lock()


def needed_figures(stale: list[str], chapters: list[dict], appendices: list[dict]) -> list[str]:
    """The stale figures that this draft prints. Figures of other chapters are
    left alone: an unfinished one must not stop every other writer's render."""
    files = []
    for c in chapters:
        n = f"{int(c['n']):02d}"
        files += glob.glob(os.path.join(ROOT, "chapters", n, "*.qmd"))
        files += glob.glob(os.path.join(ROOT, "chapters", f"{n}-*.qmd"))
    for a in appendices:
        files += glob.glob(os.path.join(ROOT, "appendices", f"{a['id']}*.qmd"))
        files += glob.glob(os.path.join(ROOT, "appendices", str(a["id"]), "*.qmd"))
    text = "\n".join(open(p, encoding="utf-8").read() for p in files)
    needed = [b for b in stale if "/" + b + "." in text]
    left = [b for b in stale if b not in needed]
    if left:
        print(f"draft: {len(left)} stale figure(s) of other chapters not built: " + ", ".join(left[:6]))
    return needed


def _run(args, chapters, appendices) -> int:
    if not args.no_render:
        env = check_env.tex_env()
        for base in needed_figures(build_all.stale_figures(), chapters, appendices):
            code = subprocess.run([sys.executable, "tools/build_diagrams.py", base],
                                  cwd=ROOT, env=env).returncode
            if code != 0:
                sys.exit(f"draft: figure '{base}' failed to build")
        write_profile(chapters, appendices)
        quarto = shutil.which("quarto", path=env.get("PATH")) or "quarto"
        cmd = [quarto, "render", "--profile", "draft"] + (["--to", args.to] if args.to else [])
        print("$ " + " ".join(["quarto"] + cmd[1:]), flush=True)
        code = subprocess.run(cmd, cwd=ROOT, env=env).returncode
        if code != 0:
            sys.exit(f"draft: quarto render failed (exit {code})")
    page_report(chapters)
    keep_copy(args.items)
    if not args.no_render and args.to in (None, "pdf"):
        check_glyphs.collect(ROOT, os.path.join(ROOT, "_drafts", _name(args.items) + ".log"))
    return 0


def _name(items: list[str]) -> str:
    return "-".join(f"ch{int(i):02d}" if i.isdigit() else i for i in items)


def keep_copy(items: list[str]) -> None:
    """Copy the PDF to _drafts/<items>.pdf while the lock is still held: the
    next writer's render empties _draft/, so check THIS copy afterwards
    (python tools/check_overflow.py _drafts/ch06.pdf)."""
    pdfs = glob.glob(os.path.join(DRAFT, "*.pdf"))
    if not pdfs:
        return
    name = _name(items) + ".pdf"
    dest = os.path.join(ROOT, "_drafts")
    os.makedirs(dest, exist_ok=True)
    shutil.copyfile(pdfs[0], os.path.join(dest, name))
    print(f"draft: copy kept at _drafts/{name}")


if __name__ == "__main__":
    sys.exit(main())
