# Farsi Technical-Book Workflow

> 🌐 **English** (below) · **[راهنمای فارسی ↓](#farsi-guide)** — همین راهنما به فارسی، در پایینِ فایل.

A ready-to-use **template and build environment** for **Persian/Farsi (right-to-left)
technical and science books** that mix RTL prose with **left-to-right islands** (mathematics,
code, English terms) and carry **vector figures** with Persian labels. One source produces:

| Edition | File | Notes |
|---|---|---|
| Website | `_book/index.html` | published on GitHub Pages, and on GitLab Pages if you want |
| Print PDF | `_book/<title>.pdf` | Persian text **copies, pastes and searches correctly** |
| EPUB 3 | `_book/<title>.epub` | Apple Books, Google Play Books, Kobo; passes epubcheck |
| Kindle | `_book/<ascii>-kindle.epub` + marketing cover | for Amazon KDP; audited against the Kindle guidelines |
| Windows app | `_app/<exe>_<version>.msix` | an offline study guide for the Microsoft Store: [`docs/WINDOWS-APP.md`](docs/WINDOWS-APP.md) |

The aim is a book that **a reader can learn from**, not only one that builds. The toolchain
comes from a 2,900-page book and a 59-chapter one; the writing method comes from a 73-chapter
book whose first draft was correct, passed every check, and was still hard to follow. What was
learned from rewriting it is built in here: a readability standard, a model chapter, three
independent reviews, a pilot before anything else, and checks that run over the whole book.

| To see | Open |
|---|---|
| how a lesson should read | [`chapters/02-model-chapter.qmd`](chapters/02-model-chapter.qmd), then [`outline/readability-standard.md`](outline/readability-standard.md) |
| how to run the writing | [`docs/WORKFLOW.md`](docs/WORKFLOW.md) |
| what an AI assistant is told | [`CLAUDE.md`](CLAUDE.md), [`outline/writer-brief.md`](outline/writer-brief.md), [`outline/review-brief.md`](outline/review-brief.md) |

**See the result first:** [`examples/`](examples/) holds the built sample book (PDF, EPUB,
Kindle edition, cover, page previews).

**Full toolchain and build guide: [`docs/BUILD.md`](docs/BUILD.md)**
(فارسی: [`docs/BUILD.fa.md`](docs/BUILD.fa.md)). **How to write a large book with it -
the process, the checks and the pitfalls: [`docs/WORKFLOW.md`](docs/WORKFLOW.md)**
(فارسی: [`docs/WORKFLOW.fa.md`](docs/WORKFLOW.fa.md)). This README is the overview and
the authoring guide.

---

## Quick start

On a new Windows computer, after installing Git and getting your copy of this folder, one
command installs every tool (it skips what is already there, and is safe to re-run):

```powershell
powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1 -GitName "Your Name" -GitEmail "you@example.com"
# then, in a NEW PowerShell window:
python tools\check_env.py      # every row should be OK
python tools\build_all.py      # every edition + all checks -> _book\   (about 1 minute for the sample)
```

Linux and macOS: the same steps by hand, in [`docs/BUILD.md` §3.3](docs/BUILD.md#33-linux-and-macos).

Then open `_book/index.html` and the PDF. Persian must flow right-to-left in Vazirmatn;
math, code and English must be left-to-right and not mirrored; the figure must be sharp.
Select a Persian sentence in the PDF, copy it and paste it into a text editor: it must come
out as the sentence you see.

While writing, use `quarto preview` for a live HTML preview. **Do not render one format at a
time** (`quarto render --to pdf`): every render empties `_book/` first. Use
`python tools/build_all.py`.

---

## The validated stack

| Concern | Choice | Why (and what failed) |
|---|---|---|
| Publishing engine | **Quarto** 1.11 (`.qmd` → HTML + PDF + EPUB) | one source, citations, cross-references |
| PDF / bidi | **LuaLaTeX + `babel` `bidi=basic`** | robust with `array`/`longtable`. **`xepersian`** breaks on tables; **`polyglossia`** wants extra fonts; the standalone **`bidi`** package mis-orders multi-line nodes |
| Copy/search in the PDF | **`theme/pdf-copytext.lua`** | plain LuaLaTeX output copies Persian reversed, as presentation-form code points, without ZWNJ |
| Body font | **Vazirmatn**, loaded by file from `fonts/` | free, good Persian + Latin; no system install |
| Figures | **LuaLaTeX + babel → PyMuPDF crop → PDF + SVG** | **XeLaTeX + `bidi` + `dvisvgm`** reversed multi-line RTL, and its SVGs were re-mirrored by browsers |
| Persian in HTML math | **MathJax `mtextInheritFont`** | otherwise `\text{...}` shows disconnected Persian |
| EPUB | Pandoc EPUB 3, MathML, embedded Vazirmatn, **`tools/fix_epub.py`** | Pandoc's EPUB writer leaves errors that Apple and KDP reject |
| Kindle | **`tools/build_kindle_epub.py`** | Amazon's converter does not cope with a math-heavy book's MathML or more than 25 SVGs |
| Validation | **epubcheck**, `kindle_audit.py`, Kindle Previewer | the same checks the stores run, before you upload |

Tested versions (Quarto 1.11.9, TeX Live 2026, Python 3.14, Java 25, epubcheck 5.4.0, …)
and how each is installed: [`docs/BUILD.md` §3](docs/BUILD.md#3-the-toolchain).

---

## Project structure

```text
.
├── _quarto.yml                 # book config: title, formats, filters   — EDIT THIS
├── _quarto-full.yml            # the chapter list (profile "full"; written by gen_stubs.py)
├── CLAUDE.md                   # ★ one page: binding rules and pointers for an AI assistant
├── index.qmd                   # preface / first page
├── chapters/                   # one .qmd per chapter
│   ├── 01-sample-chapter.qmd   # markup cheat-sheet: every authoring convention
│   └── 02-model-chapter.qmd, 02/  # ★ model chapter: how a lesson should teach
├── companion/                  # tested programs behind every number (expected/ outputs), bookdata.py
├── data/constants.yml          # constants, each with its source
├── references.bib              # BibTeX bibliography
├── cover/                      # cover.tex -> cover.pdf (print) + cover.png (web, EPUB)
├── diagrams/                   # TikZ figures: _preamble.tex (shared styles), figure-template.tex, sample-figure.tex
├── outline/                    # ★ chapters.yml, coverage.yml (structure, scope); decisions, status, story;
│                               #   contract (for writers working at once), readability-standard, writer-brief, review-brief; ledger, picture-words; plans/
├── templates/                  # chapter-template.qmd; long-chapter/; plans/ (plan, rulings, design studio)
├── glossary/                   # writing conventions + fa–en term list
├── theme/
│   ├── preamble.tex            # LuaLaTeX + babel bidi=basic + Vazirmatn (PDF)
│   ├── pdf-copytext.lua        # ★ makes the PDF's Persian text copy/search correctly
│   ├── ltr.lua                 # Pandoc filter: [..]{.ltr} islands -> correct per format
│   ├── include-code.lua        # code and output printed from the tested files (start/end markers)
│   ├── volume-xref.lua         # multi-volume editions: references into other volumes as text
│   ├── heading-box.lua, chapter-number.lua   # headings stay with their box; chapter numbers in drafts
│   ├── epub.css, epub-math.lua # EPUB: RTL + embedded font; math commands MathML lacks
│   └── custom.scss, mathjax-config.html   # website
├── tools/
│   ├── setup_windows.ps1       # ★ installs the whole toolchain on a new Windows computer
│   ├── check_env.py            # ★ what is installed, and the fix for what is not
│   ├── build_all.py            # ★ every edition, in the right order, with all checks
│   ├── build_diagrams.py       # figures: LuaLaTeX -> PyMuPDF crop -> PDF + SVG
│   ├── draft.py                # ★ one chapter (or a few) into _draft/, with page counts
│   ├── check_chapter.py        # ★ every check for one chapter, before a writer reports
│   ├── check_book.py           # ★ every source check over the whole book, in seconds
│   ├── add_shared.py, slots.py # shared files and renders for many writers at once
│   ├── check_*.py, lint_chapter.py   # the single checks (reading load, terms, figures, overflow, …)
│   ├── build_volume.py         # one volume of a multi-volume edition
│   ├── new_figure.py, check_diagrams.py, fig_words.py, build_cover.py, gen_stubs.py
│   ├── fix_epub.py, build_kindle_epub.py, kindle_math.py, make_kindle_cover.py
│   ├── build_app.py            # the Windows app edition (settings and sources in app/)
│   ├── verify_epub.py, kindle_audit.py, pdf_text_check.py, pdf_to_png.py
│   ├── source-fixes/           # optional repairs for common markup mistakes
│   └── tex-packages.txt        # the TeX package list (setup, check and CI share it)
├── app/                        # the Windows app: app.yml (settings), window, study features
├── fonts/                      # Vazirmatn .ttf + OFL license
├── docs/BUILD.md, BUILD.fa.md  # ★ toolchain, build workflow, pitfalls, git
├── docs/WORKFLOW.md, .fa.md    # ★ how to write a large book: process, checks, lessons
├── examples/                   # ★ the built sample book: what the workflow produces
├── smoke-test.qmd              # one-page toolchain test
├── site/                       # assemble.sh (the website from _book/), privacy.html (Windows app)
├── .gitlab-ci.yml              # GitLab Pages
└── .github/workflows/          # build.yml (render online) or pages.yml (publish a committed _book/; GitLab mirror)
```

What each tool does: [`docs/BUILD.md` §3.4](docs/BUILD.md#34-every-tool-in-tools).

---

## Starting your own book

1. Edit `_quarto.yml`: `title`, `subtitle`, `author`.
2. Edit the three text lines in `cover/cover.tex` (or replace the artwork), run
   `python tools/build_cover.py`, and commit `cover.pdf` and `cover.png`.
3. Settle `outline/decisions.md` with the author: the reader, the depth, the scope, the
   spelling. Then replace `index.qmd`. Keep chapter 1 (markup) and chapter 2 (how a lesson
   teaches) until your own pilot chapter is approved. New chapters start from
   `templates/long-chapter/` or `templates/chapter-template.qmd`.
4. Describe the book in `outline/chapters.yml` (parts, chapters, volumes) and
   `outline/coverage.yml` (every item of your plan), and run `python tools/gen_stubs.py`. It
   creates a stub for every chapter that has no file yet and rewrites only the chapter list
   between the marker comments in `_quarto-full.yml`. The drafts, volumes and all checks read
   this outline. No minimum pages: they produce padding.
   While writing, render one chapter at a time with `python tools/draft.py 3 --to pdf`
   and follow the per-chapter loop of [`docs/WORKFLOW.md`](docs/WORKFLOW.md) §3. **Write one
   pilot chapter and let the author read it in print before writing any other.**
5. Add figures under `diagrams/` and references to `references.bib`.
6. Delete `examples/` (the sample book's committed outputs).
7. Nothing in `theme/`, `tools/` or `fonts/` is subject-specific. If a chapter needs another
   LaTeX package, add it to `theme/preamble.tex` **and** to `tools/tex-packages.txt`.

---

## Mixing RTL prose with LTR islands

In `.qmd` prose, Persian is the base direction. Wrap an English term, an acronym or a Latin
number with its unit in an **LTR island** so it is not mirrored:

```markdown
گذرگاهِ [DC]{.ltr} باید دستِ‌کم [2000 V]{.ltr} فراهم کند، یعنی $V_\text{dc} \ge 2000$.

::: {.ltr}
A whole left-to-right paragraph or an ASCII diagram goes in a div.
:::
```

- `theme/ltr.lua` maps `[..]{.ltr}` / `::: {.ltr}` to `dir="ltr"` (HTML, EPUB) and
  `\babelsublr{..}` / `\begin{otherlanguage}{english}` (PDF).
- **Math** (`$...$`, `$$...$$`) and **code** are left-to-right by themselves. Do **not** wrap
  math in a span: `[$x$]{.ltr}` is redundant and breaks the PDF build for some expressions.
  Do not put raw LaTeX in a span either (`[\omega_0]{.ltr}`): make it math.
- No space just inside the dollar signs: `$x+y$`, not `$ x+y $`.
- Refer to chapters, sections, figures, tables and equations with `@sec-…`, `@fig-…`,
  `@tbl-…`, `@eq-…`. A link to a `.qmd` file breaks in the EPUB.
- Labels that Quarto generates ("شکل 1.1", "جدول", "فهرست", callout titles) are Persian in
  every format through the `language:` block in `_quarto.yml`.
- **Do not set a global `lang:`** in `_quarto.yml`: it makes Pandoc load babel/polyglossia
  for the PDF and clash with `preamble.tex`. `lang`/`dir` belong on the `html` and `epub`
  formats only.

The complete conventions (terminology, digits, units, citations) are in
[`glossary/conventions.md`](glossary/conventions.md).

---

## The figure pipeline (read this before drawing)

Figures carry Persian labels mixed with LTR math and English. The naive route (XeLaTeX +
`standalone` + the `bidi` package, then `dvisvgm`) **silently reverses multi-line Persian**:
the first line of a `text width` box, and the whole of an `align` box, come out
left-to-right. The error is in the PDF layout, so it is not a viewer bug.

What `diagrams/figure-template.tex` and `tools/build_diagrams.py` do instead:

1. Compile each figure with **LuaLaTeX + babel `bidi=basic`**, the same engine as the book
   body.
2. Load the font with `\babelfont{rm}[Renderer=Node, Path=../fonts/, …]{Vazirmatn}` (and
   `{sf}`). **`Renderer=Node` is mandatory**: LuaHBTeX's default HarfBuzz renderer has a
   Persian-shaping assertion bug.
3. Use `\documentclass{article}` on a huge `geometry` page, and wrap the **whole**
   `tikzpicture` in **`\babelsublr{...}`**. Without it the RTL page mirrors the geometry (a
   node at x=6 lands on the left); with it the geometry is LTR while node text is still RTL.
4. **PyMuPDF** crops the page to its content, measured on rendered pixels, and writes a
   tight `<name>.pdf` and a `<name>.svg` with outlined glyphs (no `<text>`, so browsers
   cannot re-order it).

### Add a figure

```bash
python tools/new_figure.py 02-my-diagram        # copies figure-template.tex -> diagrams/02-my-diagram.tex
# ...draw inside diagrams/02-my-diagram.tex...
python tools/build_diagrams.py 02-my-diagram    # -> 02-my-diagram.pdf + .svg
```

Reference it from a chapter with one include per format. The SVG branch also serves the
EPUB, and the Kindle edition takes its PNG from the PDF:

```markdown
::: {.content-visible when-format="html"}
![عنوانِ شکل](../diagrams/02-my-diagram.svg){#fig-mine width=70%}
:::
::: {.content-visible when-format="pdf"}
![عنوانِ شکل](../diagrams/02-my-diagram.pdf){#fig-mine width=70%}
:::
```

`python tools/build_all.py` rebuilds only the figures whose `.tex` changed. The built
PDF/SVG files are git-ignored.

### Figure authoring tips (inside a `.tex`)

- Persian node text just works: no `\setRTL`, no `\RL`, no `Script=Arabic`.
- English and math are LTR automatically; write them plainly. Do **not** use `[..]{.ltr}`
  inside a `.tex` (that is Pandoc markdown, not LaTeX).
- Inline math with a binary relation (`$Y=HX$`) inside an RTL node can render with loose
  gaps. Wrap it: `\mbox{$Y=HX$}` (see `sample-figure.tex`).
- `python tools/check_diagrams.py` flags figures that came out blank or uncropped.

---

## Copy, paste and search in the PDF

This was the main defect of the earlier version of this workflow, and it is fixed in the
PDF itself by `theme/pdf-copytext.lua`: lines are written in visual order, the fonts map to
real letters instead of presentation forms, the ZWNJ («می‌شود») survives, diacritics stay
attached to their letters, spaces are real spaces, and figure and table captions are
included. The page layout does not change.

```bash
python tools/pdf_text_check.py _book/BOOK.pdf --page 3     # what PyMuPDF and PDFium (Chrome/Edge) copy out
```

Known limits, all on the viewer side: Chrome/Edge swap Latin words and digit groups inside a
Persian line ("T2" → "2T"), and Firefox drops the ZWNJ when copying (search still works).
Text inside figures and on the cover, and Persian comments in code blocks, are not covered. Details and the
full list: [`docs/BUILD.md` §5](docs/BUILD.md#5-copy-paste-and-search-in-the-pdf).

---

## Verification (do not trust your eyes on RTL)

- `python tools/build_all.py` ends with epubcheck on both EPUBs, Apple's image-size limit,
  the Kindle guideline audit, and a report of anything the build changed in git.
- `python tools/build_all.py --skip-render --kindle-previewer` adds Amazon's own conversion
  (needs Kindle Previewer; optional).
- `smoke-test.qmd` exercises RTL + math + code + figure + table on one page; render it
  alone to tell a toolchain problem from a content problem.
- Is a figure's Persian in the right order? Extract word coordinates instead of squinting:
  ```python
  import pymupdf
  ws = pymupdf.open("diagrams/NN.pdf")[0].get_text("words")  # (x0, y0, x1, y1, word, ...)
  # in an RTL line the FIRST logical word must have the LARGEST x (rightmost)
  ```
  The Windows console cannot print Persian; write results to a UTF-8 file and read that.
- `python tools/pdf_to_png.py file.pdf out` rasterises any PDF page for a quick look.

---

## Deploy

On every push to `main` the website goes to **GitHub Pages**, one of two ways; the workflows
choose by themselves:

- `_book/` is not committed (this template, small books): `build.yml` renders everything online
  and runs epubcheck as a gate.
- `_book/` is committed (books of thousands of pages): `pages.yml` publishes exactly the files
  you built and checked.

Set *Settings → Pages → Source* to **GitHub Actions** once. With three secrets, `pages.yml` also
copies the repository to **GitLab**, where `.gitlab-ci.yml` publishes the same website. Settings
and limits: [`docs/BUILD.md` §8](docs/BUILD.md#publishing-the-website-github-and-gitlab).

---

## What changed from the first version of this template

| Before | Now |
|---|---|
| HTML + PDF | HTML + PDF + EPUB 3 + Kindle edition + Kindle cover |
| Persian copied from the PDF came out reversed, in presentation forms, without ZWNJ | `theme/pdf-copytext.lua`; checked with `tools/pdf_text_check.py` |
| "Figure 1.1", "Table of contents" in English | Persian labels in every format |
| manual install from a prerequisites list | `tools/setup_windows.ps1`, `tools/check_env.py`, one package list for setup and CI |
| `quarto render` per format (each one deleting the others' output) | `tools/build_all.py` |
| no validation | epubcheck, Apple image limit, Kindle audit, Kindle Previewer |
| mirrored page numbers on pages that break inside a code block | fixed in `theme/preamble.tex` |
| every check needed a full-book render | `tools/draft.py` (one chapter in minutes), `check_overflow.py`, `lint_chapter.py`, `check_coverage.py` |
| an LTR span starting with `+`, `-` or a dash stopped the PDF ("Missing number") | fixed in `theme/ltr.lua` |
| Ω and arrows silently missing from the PDF | glyph fallback to Latin Modern in `theme/preamble.tex` |
| 78-column program output wrapped; ToC page numbers past the margin after page 999 | code at `\scriptsize`; wider page-number box |
| code pasted into the chapter by hand | `theme/include-code.lua` prints the tested file (or a marked part of it) |
| one book, one PDF | multi-volume editions: `tools/build_volume.py` + `theme/volume-xref.lua` |
| a Persian sentence with a Latin word reversed inside a figure node | `\NodeRTL` in `diagrams/_preamble.tex` (shared figure styles) |
| Windows paths broke the Kindle equation step | fixed in `tools/build_kindle_epub.py` |
| page budgets and minimums, one fixed mould for every lesson | no minimum anywhere; `outline/readability-standard.md`, a model chapter, a pilot first |
| one self-check by the writer | three independent reviews and one list of rulings |
| each check run by hand, chapter by chapter | `tools/check_book.py` over the whole book, also in CI and before every full build |
| one writer after another, one render at a time | `outline/contract.md`, `tools/add_shared.py`, isolated renders (`tools/slots.py`), `tools/check_chapter.py` |
| "a figure in Chapter 4, volume 1" in another volume | the exact number: «شکل 4.2، جلدِ ۱»; a numbered cover for each volume |
| one GitHub workflow that renders the book | rendering online or publishing the committed book; a GitLab mirror and GitLab Pages |
| formulas in Kindle text displayed backwards; pages wider than a phone | fixed in `tools/build_kindle_epub.py` and `theme/custom.scss` |
| "µ" and "⁻¹" lost in print without a message | fixed in `theme/preamble.tex`; `tools/check_glyphs.py` reports lost characters |

Moving an existing book to this version: [`docs/BUILD.md` §9](docs/BUILD.md#9-moving-a-book-from-the-old-version-of-this-workflow).

---
---

<a id="farsi-guide"></a>

# گردش‌کارِ کتابِ علمی-فنیِ فارسی

> 🌐 **[English ↑](#farsi-technical-book-workflow)** · این بخش همان راهنمای بالاست، به فارسی.

یک **قالب و محیطِ ساختِ آماده** برای **کتاب‌های علمی-فنیِ فارسی (راست‌به‌چپ)** که نثرِ
راست‌به‌چپ را با **جزیره‌های چپ‌به‌راست** (ریاضی، کد، اصطلاحِ انگلیسی) می‌آمیزند و **نمودارهای
برداری** با برچسبِ فارسی دارند. از یک منبع، این نسخه‌ها ساخته می‌شود:

| نسخه | فایل | توضیح |
|---|---|---|
| وب‌سایت | `_book/index.html` | روی GitHub Pages و اگر بخواهید GitLab Pages منتشر می‌شود |
| PDFِ چاپی | `_book/<عنوان>.pdf` | متنِ فارسی **درست کپی، چسبانده و جست‌وجو می‌شود** |
| EPUB 3 | `_book/<عنوان>.epub` | Apple Books، Google Play Books، Kobo؛ epubcheck را می‌گذراند |
| کیندل | `_book/<ascii>-kindle.epub` و جلدِ تبلیغاتی | برای Amazon KDP؛ با راهنمای کیندل ممیزی می‌شود |
| برنامهٔ ویندوز | `_app/<exe>_<version>.msix` | راهنمای مطالعهٔ آفلاین برای Microsoft Store: [`docs/WINDOWS-APP.fa.md`](docs/WINDOWS-APP.fa.md) |

هدف، کتابی است که **خواننده از آن یاد بگیرد**، نه فقط کتابی که ساخته شود. زنجیرهٔ ابزار از دو
کتاب بزرگ آمده و روش نوشتن از کتابی ۷۳فصلی که پیش‌نویس نخستش درست بود، همهٔ وارسی‌ها را گذراند،
و باز هم دنبال کردنش دشوار بود. درس‌های بازنویسی آن در این قالب است: استاندارد خوانایی
([`outline/readability-standard.md`](outline/readability-standard.md))، یک **فصل الگو**
([`chapters/02-model-chapter.qmd`](chapters/02-model-chapter.qmd))، سه بازبینی مستقل، و یک فصل
آزمایشی پیش از هر فصل دیگر.

**نخست نتیجه را ببینید:** پوشهٔ [`examples/`](examples/) کتابِ نمونهٔ ساخته‌شده را دارد (PDF،
EPUB، نسخهٔ کیندل، جلد و پیش‌نمایشِ صفحه‌ها).

**راهنمای کاملِ زنجیرهٔ ابزار و ساخت: [`docs/BUILD.fa.md`](docs/BUILD.fa.md)**
(انگلیسی: [`docs/BUILD.md`](docs/BUILD.md)). این فایل، مرور و راهنمای نگارش است.

## شروعِ سریع

روی یک رایانهٔ ویندوزیِ تازه، پس از نصبِ گیت و گرفتنِ نسخهٔ خودتان از این پوشه، یک فرمان همهٔ
ابزارها را نصب می‌کند (هر چه نصب باشد رد می‌شود و اجرای دوباره بی‌خطر است):

```powershell
powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1 -GitName "Your Name" -GitEmail "you@example.com"
# سپس در یک پنجرهٔ PowerShellِ تازه:
python tools\check_env.py      # همهٔ سطرها باید OK باشند
python tools\build_all.py      # همهٔ نسخه‌ها و همهٔ بررسی‌ها -> _book\   (برای کتابِ نمونه حدودِ یک دقیقه)
```

لینوکس و مک: همان گام‌ها به‌صورتِ دستی، در [بخشِ ۳٫۳ِ `docs/BUILD.fa.md`](docs/BUILD.fa.md).

سپس `_book/index.html` و PDF را باز کنید. فارسی باید راست‌به‌چپ و با Vazirmatn باشد؛ ریاضی،
کد و انگلیسی چپ‌به‌راست و بدونِ آینه‌شدن؛ و نمودار تیز. یک جملهٔ فارسی را در PDF انتخاب و کپی
کنید و در یک ویرایشگرِ متن بچسبانید: باید همان جمله‌ای باشد که می‌بینید.

هنگامِ نوشتن، `quarto preview` پیش‌نمایشِ زندهٔ HTML می‌دهد. **قالب‌ها را تک‌تک رِندر نکنید**
(`quarto render --to pdf`): هر رِندر نخست `_book/` را خالی می‌کند. از
`python tools/build_all.py` استفاده کنید.

## پشتهٔ آزموده‌شده

| دغدغه | انتخاب | چرا (و چه چیزی شکست خورد) |
|---|---|---|
| موتورِ انتشار | **Quarto** 1.11 (‏`.qmd` ← HTML + PDF + EPUB) | یک منبع، استناد و ارجاعِ متقابل |
| PDF / دوسویه | **LuaLaTeX + `babel` با `bidi=basic`** | با `array`/`longtable` پایدار است. **`xepersian`** روی جدول‌ها می‌شکند؛ **`polyglossia`** فونتِ اضافی می‌خواهد؛ بستهٔ مستقلِ **`bidi`** گره‌های چندخطی را بد می‌چیند |
| کپی/جست‌وجو در PDF | **`theme/pdf-copytext.lua`** | خروجیِ خامِ LuaLaTeX فارسی را وارونه، با کدهای «شکلِ نمایشی» و بدونِ نیم‌فاصله کپی می‌کند |
| فونتِ بدنه | **Vazirmatn**، از پوشهٔ `fonts/` | آزاد، پوششِ خوبِ فارسی و لاتین؛ بدونِ نصبِ سیستمی |
| نمودارها | **LuaLaTeX + babel ← برشِ PyMuPDF ← PDF و SVG** | **XeLaTeX + `bidi` + `dvisvgm`** متنِ چندخطی را وارونه می‌کرد و SVGهایش در مرورگر آینه می‌شد |
| فارسی درونِ ریاضیِ HTML | **‏`mtextInheritFont` در MathJax** | وگرنه `\text{...}` فارسیِ گسسته نشان می‌دهد |
| EPUB | ‏EPUB 3ِ Pandoc، MathML، Vazirmatnِ نهفته، **`tools/fix_epub.py`** | نویسندهٔ EPUBِ Pandoc خطاهایی به‌جا می‌گذارد که اپل و KDP رد می‌کنند |
| کیندل | **`tools/build_kindle_epub.py`** | مبدلِ آمازون از پسِ MathMLِ یک کتابِ پرریاضی یا بیش از ۲۵ SVG برنمی‌آید |
| اعتبارسنجی | **epubcheck**، `kindle_audit.py`، Kindle Previewer | همان بررسی‌های فروشگاه‌ها، پیش از بارگذاری |

نسخه‌های آزموده (Quarto 1.11.9، TeX Live 2026، Python 3.14، Java 25، epubcheck 5.4.0 و …) و
شیوهٔ نصبِ هر کدام: [بخشِ ۳ِ `docs/BUILD.fa.md`](docs/BUILD.fa.md).

## ساختارِ پروژه

همان درختی است که در بخشِ انگلیسی (*Project structure*) آمده. مهم‌ترین‌ها:

- `_quarto.yml` — پیکربندیِ کتاب (عنوان، قالب‌ها، فیلترها)؛ **این را ویرایش کنید**.
- `_quarto-full.yml` — فهرستِ فصل‌ها (نمایهٔ «full»؛ `tools/gen_stubs.py` آن را می‌نویسد).
- `CLAUDE.md` — یک صفحه: قاعده‌های الزام‌آور و نشانی پرونده‌ها برای دستیار هوش مصنوعی.
- `companion/`، `data/` — برنامه‌های آزموده پشت عددها، و ثابت‌ها با منبع.
- `index.qmd`، `chapters/`، `references.bib` — محتوا.
- `cover/` — جلد: `cover.tex` ← `cover.pdf` (چاپ) و `cover.png` (وب و EPUB).
- `diagrams/` — نمودارهای TikZ (`_preamble.tex` با سبک‌های مشترک، `figure-template.tex`، `sample-figure.tex`).
- `outline/` — ساختار و پوشش کتاب، تصمیم‌ها، وضعیت، داستان، **استاندارد خوانایی**، دستور کار نگارنده و بازبین‌ها.
- `templates/` — `chapter-template.qmd` و `long-chapter/` (پروندهٔ اصلی و پرونده‌های بخش).
- `glossary/` — قراردادهای نگارش و واژه‌نامهٔ فا–en.
- `theme/` — `preamble.tex` (PDF)، **`pdf-copytext.lua`** (کپی/جست‌وجوی PDF)، `ltr.lua`
  (جزیره‌های چپ‌به‌راست)، `include-code.lua` (کد و خروجی از پرونده‌های آزموده)،
  `volume-xref.lua` (ارجاع به جلدِ دیگر)، `epub.css` و `epub-math.lua` (EPUB)، `custom.scss`
  و `mathjax-config.html` (وب).
- `tools/` — **`setup_windows.ps1`** (نصبِ همهٔ ابزارها)، **`check_env.py`** (بررسیِ محیط)،
  **`build_all.py`** (ساختِ همهٔ نسخه‌ها با بررسی‌ها)، **`draft.py`** (یک فصل در چند دقیقه)،
  **`check_book.py`** (همهٔ وارسی‌های منبع روی کل کتاب)، **`check_overflow.py`**،
  `build_volume.py` (یک جلد) و ابزارهای نمودار، جلد، EPUB، کیندل و اعتبارسنجی. کارِ هر کدام:
  بخشِ ۳٫۴ِ [`docs/BUILD.fa.md`](docs/BUILD.fa.md).
- `docs/BUILD.fa.md`، `docs/BUILD.md` — زنجیرهٔ ابزار، گردشِ کارِ ساخت، تله‌ها و گیت.
- `docs/WORKFLOW.fa.md`، `docs/WORKFLOW.md` — **روندِ نوشتنِ کتابِ بزرگ**: حلقهٔ هر فصل، وارسی‌ها و درس‌ها.
- `examples/` — کتابِ نمونهٔ ساخته‌شده: آنچه این گردشِ‌کار تولید می‌کند.
- `smoke-test.qmd` — آزمونِ یک‌صفحه‌ایِ زنجیرهٔ ابزار.
- `.github/workflows/`، `.gitlab-ci.yml`، `site/` — ساخت و انتشار روی GitHub Pages و GitLab Pages.

## آغازِ کتابِ خودتان

۱. در `_quarto.yml` مقدارهای `title`، `subtitle` و `author` را بنویسید.
۲. سه سطرِ متن را در `cover/cover.tex` عوض کنید (یا طرحِ خودتان را بگذارید)،
   `python tools/build_cover.py` را اجرا کنید و `cover.pdf` و `cover.png` را commit کنید.
۳. نخست `outline/decisions.md` را با نویسنده پر کنید: خواننده، عمق، دامنه، رسم‌الخط. سپس
   `index.qmd` را عوض کنید. فصل ۱ (برگهٔ نشانه‌گذاری) و فصل ۲ (درس چگونه آموزش می‌دهد) را تا
   تأیید فصل آزمایشی خودتان نگه دارید. فصل تازه از `templates/long-chapter/` یا
   `templates/chapter-template.qmd` آغاز می‌شود.
۴. کتاب را در `outline/chapters.yml` و همهٔ بندهای طرح را در `outline/coverage.yml` توصیف و
   `python tools/gen_stubs.py` را اجرا کنید. این ابزار برای هر فصلی که فایل ندارد اسکلت
   می‌سازد و فهرست فصل‌ها را در `_quarto-full.yml` بازنویسی می‌کند. حداقل صفحه تعیین نکنید.
   هنگام نوشتن، هر فصل را جدا با `python tools/draft.py 3 --to pdf` بسازید و حلقهٔ بخش ۳
   [`docs/WORKFLOW.fa.md`](docs/WORKFLOW.fa.md) را دنبال کنید. **پیش از هر فصل دیگر، یک فصل
   آزمایشی بنویسید تا نویسنده آن را چاپ‌شده بخواند.**
۵. نمودارها را زیرِ `diagrams/` و منابع را در `references.bib` بیفزایید.
۶. پوشهٔ `examples/` را پاک کنید (خروجی‌های commitشدهٔ کتابِ نمونه).
۷. هیچ‌چیز در `theme/`، `tools/` و `fonts/` وابسته به موضوع نیست. اگر فصلی بستهٔ LaTeXِ
   دیگری می‌خواهد، آن را هم به `theme/preamble.tex` و هم به `tools/tex-packages.txt`
   بیفزایید.

## آمیختنِ نثرِ راست‌به‌چپ با جزیره‌های چپ‌به‌راست

در نثرِ `.qmd` جهتِ پایه فارسی است. اصطلاحِ انگلیسی، سرواژه یا عددِ لاتین با یکایش را در یک
«جزیرهٔ چپ‌به‌راست» بپیچید تا آینه نشود:

```markdown
گذرگاهِ [DC]{.ltr} باید دستِ‌کم [2000 V]{.ltr} فراهم کند، یعنی $V_\text{dc} \ge 2000$.

::: {.ltr}
A whole left-to-right paragraph or an ASCII diagram goes in a div.
:::
```

- `theme/ltr.lua` نشانِ `[..]{.ltr}` و `::: {.ltr}` را به `dir="ltr"` (در HTML و EPUB) و
  `\babelsublr{..}` / `\begin{otherlanguage}{english}` (در PDF) نگاشت می‌کند.
- **ریاضی** (`$...$`، `$$...$$`) و **کد** خودشان چپ‌به‌راست‌اند. ریاضی را در اسپن **نپیچید**:
  `[$x$]{.ltr}` زائد است و برای برخی عبارت‌ها ساختِ PDF را می‌شکند. لاتکِ خام هم درونِ اسپن
  ننویسید (`[\omega_0]{.ltr}`): آن را ریاضی کنید.
- درست پس از `$`ِ آغاز و پیش از `$`ِ پایان فاصله نگذارید: `$x+y$`، نه `$ x+y $`.
- برای ارجاع به فصل، بخش، شکل، جدول و معادله از `@sec-…`، `@fig-…`، `@tbl-…` و `@eq-…`
  استفاده کنید. پیوند به فایلِ `.qmd` در EPUB می‌شکند.
- برچسب‌هایی که Quarto می‌سازد («شکل 1.1»، «جدول»، «فهرست»، عنوانِ کادرها) با بلوکِ
  `language:` در `_quarto.yml` در همهٔ قالب‌ها فارسی‌اند.
- **`lang:`ِ سراسری نگذارید:** Pandoc را وادار می‌کند برای PDF بسته‌های babel/polyglossia را
  بار کند و با `preamble.tex` تداخل کند. `lang`/`dir` فقط روی قالب‌های `html` و `epub`.

قراردادهای کامل (اصطلاح‌شناسی، ارقام، یکاها، استناد) در
[`glossary/conventions.md`](glossary/conventions.md) است.

## خط‌لولهٔ نمودار (پیش از کشیدن بخوانید)

نمودارها برچسبِ فارسی را با ریاضی و انگلیسیِ چپ‌به‌راست می‌آمیزند. مسیرِ ساده (XeLaTeX +
`standalone` + بستهٔ `bidi` و سپس `dvisvgm`) **متنِ چندخطیِ فارسی را بی‌سروصدا وارونه
می‌کند**: سطرِ اولِ گره‌های `text width` و کلِ گره‌های `align` چپ‌به‌راست درمی‌آیند. خطا در
چیدمانِ PDF است، نه در نمایشگر.

کاری که `diagrams/figure-template.tex` و `tools/build_diagrams.py` به‌جای آن می‌کنند:

۱. هر نمودار با **LuaLaTeX + babel با `bidi=basic`** کامپایل می‌شود؛ همان موتورِ بدنهٔ کتاب.
۲. فونت با `\babelfont{rm}[Renderer=Node, Path=../fonts/, …]{Vazirmatn}` (و `{sf}`) بار
   می‌شود. **`Renderer=Node` الزامی است:** رِندررِ پیش‌فرضِ HarfBuzz در LuaHBTeX یک باگِ
   شکل‌دهیِ فارسی دارد.
۳. `\documentclass{article}` روی یک صفحهٔ بزرگِ `geometry`، و **کلِ** `tikzpicture` درونِ
   **`\babelsublr{...}`**. بدونِ آن، صفحهٔ راست‌به‌چپ هندسه را آینه می‌کند (گرهی در x=۶ به چپ
   می‌افتد)؛ با آن، هندسه چپ‌به‌راست می‌ماند و متنِ گره‌ها راست‌به‌چپ.
۴. **PyMuPDF** صفحه را بر پایهٔ پیکسل‌های رِندرشده به اندازهٔ محتوا می‌بُرد و یک `<name>.pdf`ِ
   تنگ و یک `<name>.svg` با گلیف‌های مسیرشده می‌نویسد (بدونِ `<text>`، پس مرورگر نمی‌تواند
   ترتیبش را به‌هم بزند).

### افزودنِ یک نمودار

```bash
python tools/new_figure.py 02-my-diagram        # figure-template.tex را به diagrams/02-my-diagram.tex کپی می‌کند
# ...درونِ diagrams/02-my-diagram.tex بکشید...
python tools/build_diagrams.py 02-my-diagram    # -> 02-my-diagram.pdf + .svg
```

در فصل، برای هر قالب یک درج بگذارید. شاخهٔ SVG به EPUB هم می‌رسد و نسخهٔ کیندل PNGِ خود را از
PDF می‌گیرد:

```markdown
::: {.content-visible when-format="html"}
![عنوانِ شکل](../diagrams/02-my-diagram.svg){#fig-mine width=70%}
:::
::: {.content-visible when-format="pdf"}
![عنوانِ شکل](../diagrams/02-my-diagram.pdf){#fig-mine width=70%}
:::
```

`python tools/build_all.py` فقط نمودارهایی را می‌سازد که `.tex`شان عوض شده است. PDF/SVGِ
ساخته‌شده در گیت نادیده گرفته می‌شود.

### نکته‌های نگارشِ نمودار (درونِ `.tex`)

- متنِ فارسیِ گره همین‌طور کار می‌کند: بدونِ `\setRTL`، `\RL` یا `Script=Arabic`.
- انگلیسی و ریاضی خودکار چپ‌به‌راست‌اند؛ ساده بنویسیدشان. درونِ `.tex` از `[..]{.ltr}`
  استفاده **نکنید** (آن نشانه‌گذاریِ Pandoc است، نه LaTeX).
- ریاضیِ درون‌خطیِ دارای رابطهٔ دوتایی (`$Y=HX$`) درونِ گرهِ راست‌به‌چپ ممکن است با فاصلهٔ باز
  رِندر شود. بپیچیدش: `\mbox{$Y=HX$}` (نمونه در `sample-figure.tex`).
- `python tools/check_diagrams.py` نمودارهایی را که سفید یا بریده‌نشده درآمده‌اند نشان می‌دهد.

## کپی، چسباندن و جست‌وجو در PDF

این عیبِ اصلیِ نسخهٔ پیشینِ این گردشِ‌کار بود و اکنون در خودِ PDF با `theme/pdf-copytext.lua`
رفع شده است: سطرها به ترتیبِ دیداری نوشته می‌شوند، فونت‌ها به حروفِ واقعی (نه «شکل‌های
نمایشی») نگاشت می‌شوند، نیم‌فاصله («می‌شود») می‌ماند، اِعراب به حرفِ خود چسبیده می‌ماند،
فاصله‌ها نویسهٔ واقعی‌اند، و زیرنویسِ شکل‌ها و جدول‌ها هم پوشش داده می‌شود. چیدمانِ صفحه
تغییر نمی‌کند.

```bash
python tools/pdf_text_check.py _book/BOOK.pdf --page 3     # آنچه PyMuPDF و PDFium (Chrome/Edge) کپی می‌کنند
```

محدودیت‌های شناخته‌شده، همه از سمتِ نمایشگر: Chrome و Edge درونِ سطرِ فارسی ترتیبِ واژه‌های
لاتین و گروه‌های رقم را جابه‌جا می‌کنند («T2» ← «2T») و Firefox هنگامِ کپی نیم‌فاصله را
می‌اندازد (جست‌وجو کار می‌کند). متنِ درونِ نمودارها و روی جلد و کامنتِ فارسیِ درونِ
بلوکِ کد پوشش داده نمی‌شود. جزئیات: بخشِ ۵ِ [`docs/BUILD.fa.md`](docs/BUILD.fa.md).

## راستی‌آزمایی (روی راست‌به‌چپ به چشم اعتماد نکنید)

- `python tools/build_all.py` با epubcheck روی هر دو EPUB، سقفِ اندازهٔ تصویرِ اپل، ممیزیِ
  راهنمای کیندل و گزارشِ هر تغییری که ساخت در گیت داده پایان می‌یابد.
- `python tools/build_all.py --skip-render --kindle-previewer` تبدیلِ خودِ آمازون را هم
  می‌افزاید (Kindle Previewer می‌خواهد؛ اختیاری).
- `smoke-test.qmd` راست‌به‌چپ + ریاضی + کد + نمودار + جدول را در یک صفحه می‌سنجد؛ برای
  جداکردنِ مشکلِ زنجیرهٔ ابزار از مشکلِ محتوا، آن را جداگانه رِندر کنید.
- آیا ترتیبِ فارسیِ یک نمودار درست است؟ به‌جای خیره‌شدن، مختصاتِ واژه‌ها را بگیرید:
  ```python
  import pymupdf
  ws = pymupdf.open("diagrams/NN.pdf")[0].get_text("words")  # (x0, y0, x1, y1, word, ...)
  # در سطرِ راست‌به‌چپ، نخستین واژهٔ منطقی باید بزرگ‌ترین x را داشته باشد (راست‌ترین)
  ```
  کنسولِ ویندوز فارسی چاپ نمی‌کند؛ نتیجه را در یک فایلِ UTF-8 بنویسید و آن را بخوانید.
- `python tools/pdf_to_png.py file.pdf out` هر صفحهٔ PDF را برای نگاهِ سریع رِستر می‌کند.

## استقرار

در هر push به `main` وب‌سایت روی **GitHub Pages** می‌رود. اگر `_book/` commit نشده باشد،
`build.yml` همه‌چیز را برخط می‌سازد و epubcheck دروازهٔ آن است؛ اگر commit شده باشد (کتاب‌های
چندهزارصفحه‌ای)، `pages.yml` همان پرونده‌ها را منتشر می‌کند. در *Settings → Pages → Source*
یک بار **GitHub Actions** را بگذارید. با سه راز، مخزن به **GitLab** هم کپی و همان وب‌سایت با
`.gitlab-ci.yml` آنجا منتشر می‌شود: [`docs/BUILD.fa.md`](docs/BUILD.fa.md)، بخش ۸.

## چه چیزی نسبت به نسخهٔ نخستِ این قالب عوض شده

| پیش‌تر | اکنون |
|---|---|
| HTML و PDF | HTML، PDF، EPUB 3، نسخهٔ کیندل و جلدِ کیندل |
| فارسیِ کپی‌شده از PDF وارونه، با «شکل‌های نمایشی» و بدونِ نیم‌فاصله بود | `theme/pdf-copytext.lua`؛ سنجش با `tools/pdf_text_check.py` |
| «Figure 1.1» و «Table of contents» به انگلیسی | برچسبِ فارسی در همهٔ قالب‌ها |
| نصبِ دستی از روی فهرستِ پیش‌نیازها | `tools/setup_windows.ps1`، `tools/check_env.py` و یک فهرستِ بستهٔ مشترک برای نصب و CI |
| `quarto render` جدا برای هر قالب (که خروجیِ بقیه را پاک می‌کرد) | `tools/build_all.py` |
| بدونِ اعتبارسنجی | epubcheck، سقفِ تصویرِ اپل، ممیزیِ کیندل، Kindle Previewer |
| شمارهٔ صفحهٔ آینه‌شده در صفحه‌هایی که درونِ بلوکِ کد می‌شکنند | در `theme/preamble.tex` رفع شده |
| هر وارسی رِندرِ کلِ کتاب را می‌خواست | `tools/draft.py` (یک فصل در چند دقیقه)، `check_overflow.py`، `lint_chapter.py`، `check_coverage.py` |
| جزیرهٔ چپ‌به‌راستی که با `+`، `-` یا خط‌تیره آغاز شود PDF را می‌ایستاند («Missing number») | در `theme/ltr.lua` رفع شده |
| Ω و پیکان‌ها بی‌صدا از PDF می‌افتادند | جایگزینیِ قلم با Latin Modern در `theme/preamble.tex` |
| خروجیِ ۷۸ نویسه‌ای می‌شکست؛ شمارهٔ صفحهٔ فهرست پس از صفحهٔ ۹۹۹ بیرون می‌زد | کد با `\scriptsize`؛ جای پهن‌ترِ شمارهٔ صفحه |
| کد دستی در فصل کپی می‌شد | `theme/include-code.lua` پروندهٔ آزموده (یا بخشِ نشان‌دارِ آن) را چاپ می‌کند |
| یک کتاب، یک PDF | نسخه‌های چندجلدی: `tools/build_volume.py` و `theme/volume-xref.lua` |
| جملهٔ فارسیِ دارای واژهٔ لاتین درونِ گرهٔ نمودار وارونه می‌شد | `\NodeRTL` در `diagrams/_preamble.tex` (سبک‌های مشترکِ نمودار) |
| نگارنده‌ها و رِندرها یکی پس از دیگری | `outline/contract.md`، `tools/add_shared.py`، رِندر جداگانه و `tools/check_chapter.py` |
| فرمول‌های متن در کیندل وارونه نمایش داده می‌شد | در `tools/build_kindle_epub.py` رفع شده |
| مسیرهای ویندوز گامِ معادله‌های کیندل را می‌شکستند | در `tools/build_kindle_epub.py` رفع شده |

انتقالِ یک کتابِ موجود به این نسخه: بخشِ ۹ِ [`docs/BUILD.fa.md`](docs/BUILD.fa.md).
