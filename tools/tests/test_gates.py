"""Do the gates find a fault? Each test plants one in a copy of the book.

    python -m pytest -q tools/tests

"0 problems" is only worth something if the check would have seen the problem. The copy
holds the sources only, so the book itself is never touched. The faults are planted in
the first section file of the model chapter: when you delete it, name one of your own
chapters and its files in the constants below (the tests are skipped until then).
"""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LESSON = "chapters/02/_02-a-amplitude.qmd"
CLOSING = "chapters/02/_02-z-closing.qmd"
PARTS = ["_quarto.yml", "_quarto-full.yml", "index.qmd", "references.bib", "chapters",
         "appendices", "companion", "data", "diagrams", "glossary", "outline", "theme", "tools"]

pytestmark = pytest.mark.skipif(not os.path.exists(os.path.join(ROOT, LESSON)),
                                reason="the model chapter was deleted: see the docstring")


@pytest.fixture
def book(tmp_path):
    for part in PARTS:
        src = os.path.join(ROOT, part)
        if os.path.isdir(src):
            shutil.copytree(src, tmp_path / part, ignore=shutil.ignore_patterns(
                "__pycache__", "tests", "*.pdf", "*.svg", "*.png"))
        elif os.path.exists(src):
            shutil.copy2(src, tmp_path / part)
    return tmp_path


def run(book, tool, *args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    p = subprocess.run([sys.executable, str(book / "tools" / tool), *args], cwd=book, env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout + p.stderr


def add(book, path, text):
    with open(book / path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write("\n" + text + "\n")


def swap(book, path, old, new):
    text = (book / path).read_text(encoding="utf-8")
    assert old in text, f"the text to replace is no longer in {path}: {old}"
    (book / path).write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def test_clean_copy_passes(book):
    for tool in ("lint_chapter.py", "check_terms.py", "check_claims.py", "check_ledger.py",
                 "check_handover.py", "check_readability.py", "check_coverage.py"):
        code, out = run(book, tool)
        assert code == 0, f"{tool} fails on the untouched book:\n{out}"


@pytest.mark.parametrize("tool, text", [
    ("lint_chapter.py", "متن @sec-ch02-nowhere متن."),               # undefined label
    ("lint_chapter.py", "## عنوان {#sec-ch02-a-amplitude}"),         # duplicate label
    ("lint_chapter.py", "رابطه $a\times b$ است."),                   # \t of \times became a TAB
    ("lint_chapter.py", "واژه ي عربي."),                             # Arabic letters
    ("lint_chapter.py", "به گزارش [@nobody2020] متن."),              # citation without an entry
    ("lint_chapter.py", "رابطه @sec-ch02-a-amplitude [@example2024] متن."),   # the source vanishes
    ("lint_chapter.py", "[]{#sec-ch02-old} متن.\n\nبخش @sec-ch02-old متن."),   # prints ?@
    ("check_claims.py", "«یک جمله کامل، با اصطلاح دقیق» و [«term»]{.ltr}"),
    ("check_terms.py", "## سرنوشت نوسان {#sec-ch02-c-fate}"),        # nickname in a heading
    ("check_ledger.py", "فرض [A-999]{.ltr} را ببینید."),             # id without an entry
    ("check_readability.py", "نوسان میرا است [A-001]{.ltr}."),       # ledger id in a lesson
])
def test_planted_fault_is_found(book, tool, text):
    add(book, LESSON, text)
    code, out = run(book, tool)
    assert code != 0, f"{tool} did not see: {text}\n{out}"


def test_uncovered_plan_item_is_found(book):
    swap(book, "outline/coverage.yml", "sec-ch02-b-period", "sec-ch02-b-gone")
    assert run(book, "check_coverage.py")[0] != 0


def test_term_never_introduced_is_found(book):
    with open(book / "glossary/terms-fa-en.csv", "a", encoding="utf-8", newline="\n") as fh:
        fh.write("resonance,تشدید,,,2\n")
    code, out = run(book, "check_terms.py")
    assert "تشدید" in out, out


def test_outline_change_without_stubs_is_found(book):
    add(book, "outline/chapters.yml", "  - {n: 3, slug: new, title_fa: \"تازه\", title_en: New}")
    assert run(book, "gen_stubs.py", "--check")[0] != 0


def test_number_nobody_printed_is_reported(book):
    add(book, CLOSING, "مقدار $0.123457$ است.")
    assert "0.123457" in run(book, "check_numbers.py", "2")[1]


def test_lost_character_is_found(book):
    log = book / "x.log"
    log.write_text("Missing character: There is no ⁻ (U+207B) in font Vazirmatn:mode=node!\n",
                   encoding="utf-8")
    assert run(book, "check_glyphs.py", str(log))[0] != 0


def test_missing_figure_is_found(book):
    code, out = run(book, "check_figures.py")   # the copy has no built figures at all
    assert code != 0, out


def test_volume_without_appendices_has_no_empty_key(book):
    """Quarto rejects `appendices:` with nothing under it."""
    (book / "outline/chapters.yml").write_text(
        'parts:\n  - title_fa: "یک"\n    id: I\n    chapters:\n'
        '      - {n: 2, slug: model-chapter, title_fa: "دو"}\n'
        'volumes:\n  - {n: 1, chapters: "2-2", parts: [I]}\n', encoding="utf-8")
    code = "import sys; sys.path.insert(0, 'tools'); import build_volume as b; b.write_profile(1)"
    subprocess.run([sys.executable, "-c", code], cwd=book, check=True)
    profile = (book / "_quarto-vol.yml").read_text(encoding="utf-8")
    assert "02-model-chapter" in profile and "\n  appendices:\n" not in profile


def outline_with_volumes(book):
    (book / "outline/chapters.yml").write_text(
        'parts:\n  - title_fa: "بخش ۱"\n    id: I\n    chapters:\n'
        '      - {n: 1, slug: sample-chapter, title_fa: "یک"}\n'
        '  - title_fa: "بخش ۲"\n    id: II\n    chapters:\n'
        '      - {n: 2, slug: model-chapter, title_fa: "دو", status: written}\n'
        'appendices:\n  - {id: A, slug: words, title_fa: "واژه‌ها"}\n'
        'volumes:\n  - {n: 1, chapters: "1-1", parts: [I]}\n  - {n: 2, chapters: "2-2", parts: [II]}\n'
        '  - {n: 3, chapters: "appendices"}\n', encoding="utf-8")


def test_a_volume_of_appendices_only(book):
    outline_with_volumes(book)
    code = "import sys; sys.path.insert(0, 'tools'); import build_volume as b; b.write_profile(3)"
    subprocess.run([sys.executable, "-c", code], cwd=book, check=True)
    profile = (book / "_quarto-vol.yml").read_text(encoding="utf-8")
    assert "appendices/A-words.qmd" in profile and "chapters/0" not in profile
    assert "پیوست‌ها" in profile and "labels:" in profile


def test_label_numbers_follow_quarto(book):
    assert run(book, "gen_label_numbers.py")[0] == 0
    import json
    table = json.loads((book / "theme/label-numbers.json").read_text(encoding="utf-8"))
    assert table["sec-ch02"] == "2" and table["sec-ch02-b-period"].startswith("2.")


def test_shared_files_keep_the_existing_word(book):
    rows = book / "new.csv"
    rows.write_text("resonance,تشدید,,,2\n", encoding="utf-8")
    assert run(book, "add_shared.py", "glossary", str(rows))[0] == 0
    rows.write_text("resonance,رزونانس,,,2\n", encoding="utf-8")
    assert "CONFLICT" in run(book, "add_shared.py", "glossary", str(rows))[1]
    text = (book / "glossary/terms-fa-en.csv").read_text(encoding="utf-8")
    assert "تشدید" in text and "رزونانس" not in text


def test_places_are_limited_and_released(tmp_path):
    env = dict(os.environ, BOOK_POOL=str(tmp_path))
    code = ("import sys; sys.path.insert(0, 'tools'); import slots\n"
            "with slots.slot('x', 1):\n"
            "    try:\n        with slots.slot('x', 1, wait=0): print('BOTH')\n"
            "    except SystemExit: print('ONE')\n"
            "with slots.slot('x', 1, wait=0): print('FREE')")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True).stdout
    assert "ONE" in out and "FREE" in out and "BOTH" not in out


def test_a_pdf_older_than_the_text_is_refused(book):
    """After a failed render the page checks would pass on the pages of the earlier text."""
    (book / "_drafts").mkdir()
    pdf = book / "_drafts/ch02.pdf"
    pdf.write_bytes(b"")
    os.utime(pdf, (1, 1))
    code, out = run(book, "check_chapter.py", "2")
    assert code != 0 and "old PDF" in out, out
