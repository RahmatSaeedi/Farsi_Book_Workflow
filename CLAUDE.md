# «Book title» (Persian science book) - project memory

Keep this file to about one page: binding rules and pointers. State goes to
`outline/status.md`, the author's words to `outline/decisions.md`. (In one project this
file grew to 1.6 MB and could no longer be read.)

**Goal:** a book that a student understands and can use. Correct is not the same as
readable: a clean run of every tool says nothing about whether a lesson teaches.

## At the start of every session read

1. `outline/status.md`: the exact next step, what is running, the carry list.
2. `outline/decisions.md`: the author's decisions. If section 1 or 2 is empty, settle it
   with the author before writing.
3. Before writing or reviewing text: `outline/readability-standard.md`.

| For | Read |
|---|---|
| the method, the reasons, the pitfalls | `docs/WORKFLOW.md` |
| writing / reviewing a chapter | `outline/writer-brief.md` / `outline/review-brief.md` |
| what a finished lesson looks like | `chapters/02/` (model chapter), then the approved pilot |
| structure / scope of the book | `outline/chapters.yml` / `outline/coverage.yml` |
| shared facts and people | `outline/story.md` |
| several writers at once: symbols, owners, shared files | `outline/contract.md` |
| tools, builds, publishing on GitHub and GitLab | `docs/BUILD.md` (section 8) |
| the Windows app and the Store | `docs/WINDOWS-APP.md`, settings `app/app.yml` |

## Binding rules

- **No minimum pages or words, anywhere.** One lesson = one question = one idea = one
  picture.
- **The exact word** outranks every other rule of style: after a term is introduced, use
  the term; one word per concept, the one in `glossary/terms-fa-en.csv`.
- **Pilot first.** No other chapter is written before the author has read one pilot
  chapter in print, after three reviews and a second round.
- **Every chapter gets three independent reviews** (student, expert, Persian editor), then
  one list of rulings. The writer's "all clean" is a claim until the checks are run again.
- **Every number** comes from a tested program or a data file with its source. Write the
  sentence about a number while looking at the output. Never edit `expected/`.
- **Cite only what was opened.** A value recalled from memory is `assumed`.
- **Every formula** is stated, explained and derived; an example never replaces it.
- **Shared files:** writers use `tools/add_shared.py` (glossary, constants, bib, ledger,
  cover, status); outline, story, standard, contract, theme, tools: coordinator only. More
  than one writer needs `outline/contract.md`. One render at a time in a folder;
  `draft.py NN --to pdf` makes its own.
- **Commit and push** only when the author says so.
- **Private details** of the author or the project never go into web searches or services.
- Before stopping, write the exact next step into `outline/status.md`.

## Conventions

- Persian digits in prose; ی and ک, never ي ك; ZWNJ where it belongs. Latin words and units
  in `[…]{.ltr}`; never math or raw LaTeX inside a span.
- Labels carry the chapter: lessons `sec-chNN-<letter>-<name>`, fixed sections
  `sec-chNN-<name>`, `fig-chNN-…`, `tbl-chNN-…`, `eq-chNN-…`, `exm-chNN-…`, `exr-chNN-N`;
  appendices `sec-app-x-…`.
- Glossary columns `en, fa, abbr, notes, first_chapter`; in notes `;`, never a comma.
- Ledger ids (A-, D-, U-) live in `outline/ledger.yml` and appear only in data sections.
- Figures start from `diagrams/figure-template.tex`; plot data comes from CSVs written by
  the companion code.

## Commands

```bash
python tools/check_book.py                 # every source check, whole book, seconds
python tools/check_chapter.py 6            # one chapter, with its figures and pages (after draft.py)
python tools/check_readability.py 6        # reading load, lesson by lesson (a report)
python tools/new_figure.py ch06-name       # new figure from the template
python tools/build_diagrams.py ch06-name   # figure -> PDF + SVG
python tools/add_shared.py                 # how to add a term, constant, source, assumption
python tools/draft.py 6 --to pdf           # one chapter -> _drafts/ch06.pdf, lost characters
python tools/pdf_to_png.py _drafts/ch06.pdf OUT   # then LOOK at the pages
python tools/build_volume.py 2 --to pdf    # end of a Part; then read samples of it
python tools/build_all.py                  # whole book, all editions: once, at the end
sh site/assemble.sh _site                  # what GitHub and GitLab publish; try before a push
python tools/build_app.py                  # _book/ -> Windows app in _app/ (offline, tested)
```

After editing `outline/chapters.yml`: `python tools/gen_stubs.py` (never during a render).

## Traps

- Scripts turn `\times`, `\rho`, `\neq` into tabs and line breaks. Exact replacements only,
  raw strings, assert the count, then `python tools/lint_chapter.py`.
- The Windows console cannot print Persian: `PYTHONIOENCODING=utf-8`.
- Look before writing a new file; keep a copy before any bulk edit.
- "0 problems" means nothing without the coverage: read how much a check looked at.
