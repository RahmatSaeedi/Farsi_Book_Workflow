# Writing a Persian science book that people can learn from

*[فارسی](WORKFLOW.fa.md)*

`docs/BUILD.md` explains the toolchain. This document explains how to **write** the book:
the process, the evidence for it, the checks, and the pitfalls.

It rests on four finished books made with this template by an author and an AI coding agent
(Claude Code); it suits a human team just as well. All four are engineering textbooks:

| Book | Size | What it gave |
|---|---|---|
| one | 59 chapters, 24 appendices, about 5,500 pages, 9 volumes; later rewritten | the toolchain, the coverage matrix, most pitfalls of section 6, two editions of one book |
| two | 73 chapters, about 8,000 pages, 14 volumes | drafted, found hard to follow by its author, rewritten completely: the readability standard, the three reviews, the joint reading of a Part |
| three | 45 chapters, about 3,050 pages, 6 volumes | written with the method from the first chapter on, by many writers at once: the contract, isolated renders |
| four | 45 chapters, about 2,750 pages, 5 volumes | the same, with a book-wide consistency round at the end |

Books three and four needed no second writing. The long version, with the examples and the
lessons Part by Part, is [`FARSI-SCIENCE-BOOK-WORKFLOW.md`](../FARSI-SCIENCE-BOOK-WORKFLOW.md).

---

## 1. The process in one page

1. **Decisions.** With the author: the reader, the depth, the scope, what the book must not
   contain, spelling, cast. Word for word, with dates, in `outline/decisions.md`.
2. **Outline and coverage.** `outline/chapters.yml` holds the structure
   (`python tools/gen_stubs.py` writes the stubs), `outline/coverage.yml` maps every item of
   the book plan to the section that covers it. **No minimum pages or words.**
3. **Words.** The glossary of the first Part. Settle competing words now: one settled late
   had to be changed in many chapters.
4. **Standard, story and two model lessons.** Put examples from your field into
   `outline/readability-standard.md`, fill in `outline/story.md`, and write one lesson from
   an easy chapter and one from a hard one. The author reads both.
5. **One pilot chapter** through the whole loop of section 3: three reviews, rulings, round
   two.
6. **The author reads the pilot in print, as a reader.** Change the standard now. No other
   chapter is written before this.
7. **The contract** (`outline/contract.md`): symbols, units, who builds which idea, the
   numbers of the running project, who may touch which file. Without it, only one writer at a
   time.
8. **Part by Part**, in order of dependence. After each Part: the joint reading of section
   4.5; all its programs run again and compared; a design studio; build the volume and **read samples
   of it**; add the faults that returned to `outline/writer-brief.md`.
9. **The end.** The consistency round of section 5.4, appendices, all volumes, then
   `tools/build_all.py` once. The preface comes last: count every number it claims, and test
   its reading paths against `prereqs`.

If you take only one thing: do the pilot, the three reviews and the exact-word rule from
the first chapter on. In book two they came after the whole book had been drafted once,
and that is why it was written twice.

## 2. Why: what went wrong in a correct first draft

| Fault | What the reader met | What had caused it |
|---|---|---|
| Walls of numbers | sentences that read a table aloud | "carry every number" was rewarded |
| Padding | the same formula or table explained twice | a minimum of words per lesson and of pages per chapter |
| Template feel | every lesson with the same bold labels, the argument invisible | a checker that searched for fixed phrases |
| Missing pictures | late chapters with no lesson figure | no check ever asked for one |
| Workshop dust | ledger codes, tick marks, raw program output in the text | notes for reviewers left in the reader's text |
| Slow start | three to five pages of lists before the first idea | a fixed chapter skeleton |
| Inexact words | «قرص» for «سطح مقطع»: misread even by the author | "prefer the everyday word" |

None of these is a mistake in science. All of them hide the science.

The change in Chapters 1 to 24 (first draft, then rewritten):

| Measure | First draft | Rewritten |
|---|---|---|
| Words, all 24 chapters | 867,658 | 452,733 |
| Lessons | 565 | 601 |
| Words per sentence (median chapter) | 21.2 | 12.6 |
| Sentences longer than 40 words | 2,375 | 6 |
| Cross-references per lesson (median chapter) | 19.7 | 3.7 |
| Figures | 260 | 666 |
| Lessons with no visual | 304 | 0 |

**Do not turn these into targets.** You get what you reward: every fault above was
rewarded by some rule. The measures show where to look. (`tools/check_readability.py` of this
template counts Persian digits too, so its density of numbers is higher than in older
reports: clear chapters lie near 50 to 70 per 1,000 words, the unread draft near 110.)

## 3. The loop for one chapter

| Role | Does | Does not |
|---|---|---|
| Author | decides style, words, scope, cast; reads the pilot and the PDFs | need to answer before each next step |
| Coordinator (main agent) | briefs, reruns checks, recalculates disputes, writes rulings, owns shared files | trust a report without checking it |
| Writer (one per chapter) | plans, writes, draws, programs, corrects | hand lessons to helpers, or edit other chapters |
| Student reviewer | reads the printed chapter once, as a learner | see the plan or the old text |
| Subject expert | recalculates by an independent route; checks meaning and lost knowledge | use the chapter's own programs |
| Persian editor | tests every sentence, caption, label and answer | flatten the scenes and good comparisons |

1. **Brief** the writer: `outline/writer-brief.md`, the standard, the model lessons, the
   story file, the neighbouring chapters.
2. **Plan** in `outline/plans/chNN-plan.md` (`templates/plans/chapter-plan.md`): for each
   lesson the question, the idea, the natural wrong guess and the picture. Search the
   earlier chapters and the glossary first: lessons had been written twice with different
   numbers. **Try the opening puzzle in a one-page program before writing around it:** several
   puzzles turned over when an input moved by 10 %. An older version gets a knowledge inventory.
3. **Programs and tests first** (section 5.2), then the figures, then **write new** from the
   plan, in `chapters/NN/_NN-x-name.qmd` (`templates/long-chapter/`).
4. **Check**: `draft.py NN --to pdf`, then `check_chapter.py NN` (every check for one chapter,
   with its figures and printed pages; an old PDF fails), then look at every changed page as an image. A
   reference to another chapter prints as `?@sec-…` in a draft; lint knows whether the label
   exists.
5. **The coordinator reruns the checks** and recalculates three or four main numbers by
   another route. "All clean" is a claim until then.
6. **Three independent reviews** in parallel (`outline/review-brief.md`).
7. **Rulings.** One numbered list, not three reports that may conflict
   (`templates/plans/rulings.md`).
8. **Round two** by the writer, with a log of old and new values. Search for every copy of a
   corrected claim: in Persian digits, Latin digits, scientific notation, rounded forms and
   words; and for old inputs, not only old results.
   Then a **second language reading**: corrections bring new sentences, and it still found 40
   to 50 real faults per chapter in book two.
9. **Close.** Rerun the checks, look at the pages, update glossary, `status: verified` and
   `outline/status.md` (with the carry list), send the PDF to the author.

A chapter that had passed every automatic check usually still came back with between 3 and
16 faults marked WRONG from a reviewer. The arithmetic was usually right. **The sentence that says what a
number means is where the errors are.** The faults that return are listed in
`outline/writer-brief.md`.

## 4. Managing a long project

### 4.1 Working in parallel

- **Without a contract: at most four or five writers**, because the coordinator catches every
  clash by hand. **With `outline/contract.md`, `tools/add_shared.py` and isolated renders**,
  books three and four had many chapters in work at once. The limit is then how much the
  coordinator can check, and the computer.
- Write first the chapter that others depend on. A quantity has one owner chapter.
- Glossary, constants, sources, ledger, coverage and status change only through
  `python tools/add_shared.py`: it locks, refuses a second word for a known term and gives out
  the ledger numbers. Outline, story, standard, contract, theme and tools: the coordinator only.
- `draft.py NN --to pdf` renders in a folder of its own and waits for a free place
  (`tools/slots.py`; `BOOK_RENDERS`, `BOOK_FIGURES`). Everything else renders in the project
  folder, one at a time (`.render.lock`). `quarto render` and `quarto preview` do not know the
  lock. Never run `gen_stubs.py` during a render.
- A changed value has readers: list them at once (file, line, old, new) in the carry list.
- Before blaming a program for being slow, look at the free memory and at what else runs. Stop
  only what you started.
- An agent's final message: under 400 words. The details go into its file.
- When lessons are added or reordered, recheck the bridge sentences, the map and the summary.
- "The book does not contain X" goes stale within hours: `tools/check_claims.py`, at the end.

### 4.2 Surviving interruptions

What is not in a file is lost. `outline/status.md` holds the state of each chapter, what is
running, the carry list, and the exact next step, written so that an agent with no memory
can continue. One log per chapter. Keep both `status.md` and `CLAUDE.md` short: one project
memory grew to 1.6 MB and could no longer be read.

### 4.3 Gates, and what they cannot do

1. A gate nobody runs in its widest form is not a gate: every chapter passed its own check
   while the whole book held 32 errors. `python tools/check_book.py` runs everything.
2. Include work in progress and generated files; both were once skipped silently.
3. "0 problems" means nothing without the coverage. One number checker saw 2.5 % of the
   numbers. Every tool here prints what it looked at.
4. False alarms kill a gate. Test every new rule on the whole book.
5. Check the output, not the generator.
6. A rule broken several times needs a gate; saying it again does not work.
7. A check that reads an old file passes on the old text: `check_chapter.py` compares the dates.
8. A gate checks form, not truth or teaching. Reviewers do that.

### 4.4 Safety

- Keep the approved first draft as a separate, read-only copy; compare against it
  (`check_readability.py NN --against DIR`, `check_terms.py NN --against DIR`).
- Version control; without it, copy files aside before any bulk edit.
- The scope limits stand in every brief. Name what a technical book must not contain, such
  as operating procedures or claims of safety.
- Keep private details out of web searches and outside services.

### 4.5 The joint reading of a Part

Single reviews, however careful, cannot see what lies between chapters. After the last chapter
of a Part, one reader takes two or three neighbours together (`outline/review-brief.md`). In
every Part of book two this found:

- pointers that promise what the other chapter does not hold ("Chapter 22 shows…");
- one quantity with two values, each right on its own basis, and no sentence saying so;
- a correction that arrived late in one chapter and never in its neighbour;
- tables "used in chapters …" that had gone false; a task given to the wrong person;
- one symbol for three things, and three symbols for one.

Start with the numbers and pointers (a search finds them), then read. Say in the report what
was read and what was only searched. Run every program of the Part again and compare with the
stored output: a library update had changed some.

## 5. Conventions, numbers and language

### 5.1 Conventions that paid off

- **Labels carry their chapter.** `sec-chNN-x-name`, `fig-chNN-name`,
  `tbl-chNN-name`, `eq-chNN-name`, `exm-chNN-name`, `exr-chNN-N`; appendices use
  `sec-app-x-…` and `exr-appx-N`. Lint finds duplicates book-wide, and the volume
  filter knows each label's chapter without an index.
- **A lesson label has a group letter and a name** (`sec-ch07-b-damping`); a fixed section
  has none (`sec-ch07-summary`). The readability report finds the lessons by this rule.
- **A worked example** has «پرسش», «پاسخ» (with units, from the output) and, where it adds
  something, «تفسیر» (what the number changes, and its limits). Examples fade: complete,
  then one step left to the reader, then only plan and answer.
- **Ledgers.** Assumptions (`A-nnn`), decisions (`D-nnn`) and open questions (`U-nnn`) stand
  in `outline/ledger.yml`. An id appears in a chapter's data section, never in a lesson.
- **One running example** (a fictional project) through the whole book, with a
  versioned data pack and SHA-256 checksums. A chapter cites the pack release it
  used. A changed value means a new release with the dependent results listed.
- **Glossary columns:** `en, fa, abbr, notes, first_chapter`. `first_chapter` is the chapter
  that teaches the term; `tools/check_terms.py` reports a term its chapter never uses. Notes never
  contain a comma (use `;`): one comma shifted a row's columns and broke the
  generated glossary appendix.
- **Specialist boundaries** stated in a callout where the reader could be tempted
  to act: no live-work procedures, licensed design, legal or tax conclusions, or
  universal fire prescriptions.
- **Country or legal content** (if any): every statement labelled
  «تأییدشده» (with source and access date), «وابسته به پروژه» or
  «نیازمندِ تأیید». Secondary sources are leads, not evidence. A pre-dated text
  whose current application is unknown is labelled "to confirm". The chapter
  carries a notice that local specialists must review it before publication.
- **Standards:** a register with nine fields (designation, title, body, edition
  with amendments, adoption/legal status, official source, discipline,
  applicability, date verified). Editions are checked in the publisher's
  catalogue, not from memory. In one check, 2 of 6 editions were wrong as first
  written, and one standard had been replaced months earlier. Never quote a
  standard's text. Grep the register before adding a row: three duplicate pairs
  had crept in.

### 5.2 Numbers, data and honest checks

- **One source of truth.** Constants stand in `data/constants.yml`, each with its source and
  date. A chapter publishes results for others by name (`companion/bookdata.py`: value,
  unit, note, tag, source, retrieved). `tools/check_handover.py` finds a name that broke.
- **Programs first.** Each prints its result to `companion/chNN/expected/<name>.txt` (78
  columns at most; code lines 79) and plot data to `diagrams/data/chNN-*.csv`. Tests check
  every formula against a hand calculation. Never edit an `expected/` file to match the text.
- **Tags say where a value comes from:** `data`, `document` (was it actually opened?),
  `assumed`, `computed`. A result computed from a teaching assumption never becomes
  reference data. Cite what you read; if a report quotes an older paper, cite the report.
- **Verdicts are computed, never remembered.** "A fifth" was written for 77 %, "often missed"
  for a guarantee that never was. Every verdict (largest, cheapest, critical) is a value or a
  comparison in the output.
- **Beside every agreement, say what differs between the two routes.** Agreement to fourteen
  digits usually means one route used twice. A check that cannot fail is not a check.
- Before naming a cause, change that input alone and see whether the result moves.
- For random sampling, print the statistical error and the number of samples.
- **How strong is the finding?** Move the inputs one at a time, then all together, by 10, 25
  and 50 %, and print how often the answer survives and the value where it turns over. Ask
  also which *rule* would break it. A result that follows from your own rule is not a discovery.
- **The same unit is not the same quantity.** Per year, per demand and "given that it
  happened"; gross and net; first year and average. Say the basis on both sides of a comparison.
- Two opposite errors are not a bound. A factor may already be inside a carried number. A
  correction factor belongs to its own model. A spread needs its law.
- "We saw nothing" needs the smallest effect that would have been seen. A mean hides the bad day.
- Run a simulation until the event is over.
- A limit of a formula is not a limit of nature. A bound is not a value. A simple model
  cannot decide what lies inside its own error.
- An honest negative result is a good lesson. Keep it.

### 5.3 Language while writing

The rules are in `outline/readability-standard.md`, section 4; they outrank every other rule
of style. In addition:

- Look up every term in the glossary before using it
  (`grep -i "^term" glossary/terms-fa-en.csv`), not only at the end. Each
  chapter that skipped this drifted to a second word for an existing term
  («فلیکر» for «سوسو», «فیلتر» for «صافی», «رزونانس» for «تشدید»).
- Latin words, units with Latin letters, codes and identifiers go in
  `[…]{.ltr}` spans. Never put math or raw LaTeX inside a span: lint fails on
  both. Use Persian digits in prose, and Latin digits inside spans, math and code.
- Persian ی and ک, never Arabic ي and ك (lint checks). Use ZWNJ where Persian
  orthography needs it (`می‌شود`, `پیش‌بینی`).
- Watch for near-synonyms with different meanings. «ایمن» means safe (safety)
  and «امن» means secure. «تکرارپذیری» is repeatability and «بازتولیدپذیری» is
  reproducibility. «کمپینِ اندازه‌گیری» is a measurement campaign, while a crane
  or erection campaign was «کارزار». «روزِ بعد» is day-ahead; «روزِ پیش» reads as
  "the previous day".
- **Choose the spelling once** (`outline/decisions.md`): ezafe marks («فصلِ» or «فصل»,
  «هستهٔ» or «هسته»), digits, transliteration.
- **Never replace a word blindly.** A scripted change of «جابه‌جایی» broke three sentences:
  it means both displacement and convection. When two words compete, count their use, choose,
  change the glossary row, record the decision, list the chapters that must follow.
- Every language review ends with the nicknames it found: add them to
  `outline/picture-words.yml`.

Exercise lists, glossary appendices and item sheets are generated by scripts.
A generator that stores Persian with `repr()` keeps the ZWNJ as `‌`, so a
plain-text find and replace of a word with a ZWNJ silently misses it. After every
scripted replacement, assert the number of replacements, regenerate, and grep the
output.

### 5.4 The final consistency round

First the content, in this order: every program built again from an empty folder; readers take
runs of chapters and report (`outline/plans/carry-runN.md`); the coordinator rules by theme, and
a second agent tries to **refute** each ruling before it is carried out; then the values are
searched book-wide by value, not by sentence. When the project's design changed on the way,
the book tells the first and the revised value (`outline/contract.md`, section 8).

Then the words. Before the final builds, scan the text against the glossary for pairs of forms
of one concept. The first book had, for example, «عدم‌قطعیت» about 350 times
beside the glossary's «عدمِ قطعیت». Then:

1. Back up `chapters/`, `appendices/`, `glossary/` and `diagrams/*.tex`.
2. Apply one scripted rule per pair, limited to the chapters where that sense is
   meant, and print the count per rule. A word can have another meaning
   elsewhere: «روزِ پیش‌بینی» must not become «روزِ بعد‌بینی», so use a regex
   that rejects a following letter or ZWNJ.
3. Update or drop the duplicate glossary rows and regenerate the glossary
   appendix.
4. Rebuild the figures whose `.tex` changed, then lint, test and run the final
   builds.

## 6. Pitfalls catalogue

### 6.1 RTL text in the PDF (LuaLaTeX + babel)

Most of these gave no error message: **always look at the pages.** All are fixed in this template's `theme/`, so new books inherit the
fixes. They are listed so you recognise the symptoms.

| Symptom | Cause | Fix (in the template) |
|---|---|---|
| "Missing number" and the PDF render stops | an LTR span that starts with `+`, `-`, an en or em dash or a minus sign (`[+H03]{.ltr}`): `\babelsublr` reads a signed number | `theme/ltr.lua` opens such spans with `\babelsublr{{}` |
| `[4 Ω]{.ltr}` prints as "4 " | Vazirmatn has no Ω and no arrows | glyph fallback to Latin Modern in `theme/preamble.tex` |
| 78-column program output wraps in the PDF | `Scale=MatchLowercase` enlarges the mono font by about 22 % | code at `\scriptsize` in `theme/preamble.tex` |
| a document without highlighted code fails to compile | `\RecustomVerbatimEnvironment{Highlighting}` with no Highlighting defined | guarded with `\ifcsname` in `theme/preamble.tex` |
| "25 µm" printed as "25 m" | Greek inside `\mathrm` came from the text font, which has none | taken from the mathematics font; `tools/check_glyphs.py` reports every lost character |
| "cm⁻¹" printed as "cm¹" | no font in the chain had the superscript minus | TeX Gyre Termes X in the fallback |
| an inline formula broken over two lines, read in the wrong order | TeX breaks after a relation or operator | such breaks are forbidden in `theme/preamble.tex` |
| a Persian word split at the half-space, with a hyphen | discretionary break at the ZWNJ | very high hyphenation penalty |
| a heading alone at the foot of a page | the box or table after it moved on | `theme/heading-box.lua` and hooks in the preamble |
| one table row alone, or an empty repeated header | `longtable` breaks anywhere | tables up to six rows stay whole; long ones keep two rows together |
| a figure running off the page after a long table | `longtable` left the wrong page height | restored after each table |
| reference list with stops and links in the wrong place | Latin entries in a right-to-left paragraph | the list is set left to right |
| every volume and draft starting at Chapter 1 | LaTeX counts from 1 | `theme/chapter-number.lua` reads the label `sec-chNN` |
| «فصل فصلِ ۴», «شکل شکل ۳.۲» | the text and the reference both print the word | removed by `theme/volume-xref.lua` |
| key-idea boxes in alarm red | Quarto's colours | colours by meaning: idea violet, depth grey, warning orange |
| lines a few points too long beside unbreakable LTR islands | justified Persian prose with long Latin spans | `\emergencystretch=3em` |
| ToC page numbers past the margin once the book passes 999 pages | page-number box too narrow | `pagenumberwidth=2.5em` in `theme/preamble.tex` |
| the first heading of an included file prints as plain text | a UTF-8 byte-order mark at the start of the file | lint reports it; save without BOM |
| a formula stretched across the line | the glue around `=` and `+` stretches to fill the line | fixed spaces in `theme/preamble.tex` |
| a box before a heading makes TeX stop with "Dimension too large" | `\pagegoal` is `\maxdimen` on an empty page | guarded in `theme/preamble.tex` |
| «بخش I بخش ۱: …» on Part pages | KOMA prints its own number too | emptied in `theme/preamble.tex` |
| a source missing after a cross-reference | `@sec-x [@key]` is read as one citation | lint error; put a word between them |
| `?@sec-…` although the label exists | the label stands on an empty span or an unnumbered heading | lint error |
| a formula in a Kindle sentence displayed backwards | Unicode text without a direction | `dir="ltr"` in `tools/build_kindle_epub.py` |
| a page of the website wider than the phone | long equations and tables | they scroll in their own box, `theme/custom.scss` |
| an inline formula breaks across RTL lines inside a list item | long inline math (more than about 60 characters) | use display math; split long display equations with `aligned`, one relation per line |

### 6.2 Quarto

- `quarto render --to pdf` on the whole book empties `_book/` (BUILD.md §7).
  Use `tools/draft.py` for one chapter.
- `include-code.lua` takes `start=`/`end=` (marker lines, which are themselves
  not printed) or `function=`. Attributes it does not know (`start-after=`,
  `end-before=`) are **ignored**, and the listing then prints the WHOLE file. Look
  at the first render of every new include.
- A link to a `.qmd` file breaks the EPUB; use `@sec-…` (lint checks).
- Figures: either the pair of branches in the sample chapter
  (`../diagrams/x.svg` for html/epub, `../diagrams/x.pdf` for the PDF), or a
  single include from the project root (`![…](/diagrams/x.svg){#fig-…}`). The
  first book used the single form from chapter 20 on, and the vector figure
  appeared correctly in the PDF, site and EPUB. Lint accepts both.

### 6.3 Figures (TikZ and pgfplots)

These are also listed at the top of `diagrams/_preamble.tex`.

- Keep the whole `tikzpicture` inside `\babelsublr{…}`. The preamble's
  `\NodeRTL` makes each node's text RTL again. Without it, a Persian sentence
  containing a Latin word came out with its parts in the wrong order. Check the
  order with `tools/fig_words.py`, never by eye.
- A style may not be named after a TikZ key (`z`, `cm`, `out`: "requires a
  value"), and a node name may not contain a dot (`g-1.3` reads as an anchor).
- Put the colour keys after a style (`[blk, draw=c1]`); a style placed after
  the colour overrides it.
- A TikZ `\newcommand` declared with `[2]` arguments but called with one
  swallows the next command.
- pgfplots draws all markers after all paths: use `clip marker paths=true` when
  lines must lie on top. Inside an axis, `\foreach` needs
  `\pgfplotsinvokeforeach`.
- A `\fill` inside an axis covers the bars, and `set layers` or `pgfonlayer`
  blanked the whole figure under `\babelsublr`. Draw a shaded band in a first,
  hidden axis (`hide axis`) of the same size.
- Overlapping horizontal bars (tornado charts) need `bar shift=0pt` on each
  series. Value labels on `xbar` need `nodes near coords` with `anchor=west`.
- A `%` in a CSV text field is a TeX comment and shifts the bars: keep text out
  of plot-data CSVs.
- Trim plot data to the axis range; use `\mathrm{dB}(\mathrm{A})` rather than
  `\text{dB(A)}`, whose brackets came out reversed. There is no `amssymb` in
  figures, so draw shapes. Flow diagrams run right to left.
- A "12 %" that looks like "% 12" in a PNG may still be in the right order: check
  glyph positions with PyMuPDF before changing anything.

### 6.4 Scripts, shells and files (Windows)

- **Backslashes in heredocs.** Bash heredocs (even quoted `<<'EOF'`) and some
  agent tools turned `\t`, `\n`, `\\` and `\,` into a TAB, a newline or a single
  backslash inside Python replacement strings. This damaged figure files, the
  notation file and a generated assessment more than once. Write any script that
  touches LaTeX or regexes to a file first, use `chr(92)` for a literal
  backslash, assert every replacement, and scan for control characters after a
  scripted edit.
- The same damage in the text: `\neq`, `\times`, `\rho`, `\alpha` become a line break, a tab
  or a control character, and nothing looks wrong in the editor. Six chapters lost commands
  this way although the brief named the danger. Use exact literal replacements, never a
  regular expression, on text with LaTeX; lint now finds control characters, orphaned tails
  (`imes`, `heta`, `rac{`) and doubled backslashes.
- **Two chapters with a program of the same name** passed alone and failed together: import
  through the package (`from ch02 import damping`) and run the whole suite.
- **The Windows console cannot print Persian.** A script that printed Persian
  crashed after its first write. Set `PYTHONIOENCODING=utf-8` or write to a file.
- **Look before writing a file.** A file-writing tool silently replaced an
  existing figure of the same name. It was recovered from history; now
  `test -e` comes before every new file.
- **Tests must not write outputs.** A test that called an output-writing
  function overwrote an `expected/` file that the book includes. Test pure
  helpers only.
- **Test a parser on every chapter before quoting its counts.** A capstone index
  that read each chapter's "deliverable" section missed chapter 1, whose label
  differed (`sec-ch01-c-deliverable`), and five open questions went uncounted
  until a test ran it on all chapters.
- **A checker must be tested on correct data first.** A tag pattern written too
  tightly flagged a real tag.
- `python -I` (isolated mode) cannot import user-site packages; run parsers of
  downloaded files from a scratch folder instead.
- **No version control?** Then copy the affected files aside before any bulk,
  in-place fixer runs.

### 6.5 Models and numbers

- When a model is reused for a new question, check every input that was tied to
  the old one. A debt sized on one site's energy was silently reused for two
  other sites; a minimum ratio below its own target gave it away.
- A shared configuration dict changed by a "stress case" leaked into later cases
  until each case restored its own copy (use `try/finally`).
- Read model output against physics and against the earlier chapters: a sign
  error in a ride-through model, a battery cycle five times too long, a
  frequency signal wandering past the battery's size, and a lesson that predicted
  a value an earlier chapter had already rejected were all caught this way.
- An honest negative result is a lesson. Keep it rather than tuning it away.

## 7. Build scope and time

| Build | When | Time |
|---|---|---|
| `tools/draft.py NN --to pdf` | after every change to a chapter | minutes |
| `tools/check_chapter.py NN` | before every report | seconds |
| `tools/check_book.py` | after shared files changed, and before any build | seconds |
| `tools/build_volume.py N --to pdf` | at the end of a part | about 10 min for a volume of 500–1,000 pp |
| `tools/build_all.py` | once, before publishing | 2.5 h at 3,600 pp; 6.2 h at 5,600 pp; at 8,000 pp website under 1 h, EPUB 3 h, PDF 6.5 h |

- The whole-book render grows faster than the page count: at 5,600 pages it
  spent about 3 hours writing the LaTeX before the first LuaLaTeX pass, while nine
  volumes of the same text rendered in about 70 minutes together. Check work by
  volume; run the whole book once.
- Volumes and whole-book formats can be built side by side in separate **copies** of the
  project, as many as the memory allows. Never two renders in one folder.
- **Look at what only the built volume shows:** the widest "Overfull" lines of the log (more
  than about 20 pt: open the page), "Unable to resolve", the generated appendices as pages,
  the studios after the last edit, one line left alone by a forced page break.
- Search the text of the finished EPUBs too, for `?@`, doubled words and raw LaTeX.
- A book this long is not rendered online: commit `_book/` and publish it as it is
  (`docs/BUILD.md`, section 8).
- Run the terminology pass (§5.4) **before** the volume and full builds, or they
  will be out of date the moment they finish.
- `check_overflow.py` infers the text block from the most frequent line edges. On
  documents that are mostly code listings (a bibliography, a data appendix) it
  guesses wrong and reports hundreds of false overflows: pass `--block 83,529`
  (the book's block).
- A draft shows references into chapters that are not part of it as `?@sec-…`.
  That is expected; lint checks that every label exists.

## 8. Starting

### 8.1 A new book

1. Copy the template; set title and author in `_quarto.yml`, the cover, and `AUTHOR_FILE_AS`
   in `tools/fix_epub.py`. Rename the colours in `diagrams/_preamble.tex` after your entities.
2. Fill in `outline/decisions.md` with the author, then the first lines of `CLAUDE.md`.
3. Outline, coverage, glossary, story, standard: section 1, steps 2 to 4.
4. `python tools/gen_stubs.py`, `python tools/check_book.py`, `python tools/draft.py 1 --to pdf`.
5. Fill in `outline/contract.md` before the second writer starts.
6. The pilot (section 1, steps 5 and 6). A sister book may start from an approved pilot of the
   first one: keep it under `templates/`, outside `chapters/`. Keep the model chapter until it is approved; then
   delete chapters 1 and 2, `companion/ch02`, `diagrams/ch02-*`, their rows in the outline,
   coverage, glossary, ledger and `data/constants.yml`. `check_book.py` finds what is left.

### 8.2 A book that exists and is hard to read

1. Freeze a read-only copy.
2. Measure it (`tools/check_readability.py`), and have someone new to it read one chapter.
3. Rewrite one easy and one hard lesson. Show both to the author before anything else.
4. Continue from the pilot, with a knowledge inventory for each chapter. Write each lesson
   new, from its plan; do not patch old sentences.

## 9. What is still open

- **No real students have tested these texts.** The student reviewer is an AI agent
  playing a role. It finds gaps; it cannot prove that people learn. Give two or three chapters
  to real readers early.
- AI reviewers can share blind spots. A human expert and a human Persian editor should read
  samples, above all where a wrong number matters.
- The measures are not proof of learning. They show that known obstacles were removed.
- All four books are engineering. Another subject may need another path through a lesson.
- What only a paid standard says stays unverified until someone opens the standard.
- **The author's reading is still the best test.** The two corrections that changed book two
  most, "hard to follow" and "the words are not exact", both came from the author reading
  pages, after every check had passed.
