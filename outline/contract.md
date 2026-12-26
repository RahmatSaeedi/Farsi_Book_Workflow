# Contract between chapters that are written at the same time

Fill this in before the second writer starts: writers cannot see each other's unfinished
text. Two finished books were written by many writers at once on the strength of this file.
Read it before planning. If something here is wrong or missing, follow it anyway and say so
in your report. **Only the coordinator edits this file.**

## 1. References and shared files

- Refer to another unfinished chapter ONLY as `@sec-chNN` (appendix `@sec-app-x`), never to a
  lesson, figure or equation inside it. Recall the result you need in half a sentence, **with
  its formula**.
- Shared files are changed only through `python tools/add_shared.py` (glossary, constants,
  bib, ledger, cover, status). It locks, checks and reports; on a CONFLICT the existing word
  wins. The outline, story, standard, theme and tools belong to the coordinator.
- Your own files: `chapters/NN-*.qmd`, `chapters/NN/`, `companion/chNN/`, `diagrams/chNN-*`,
  `diagrams/data/chNN-*`, `outline/plans/chNN-*`. For an appendix: `appendices/X-*`,
  `companion/appX/`, `diagrams/appX-*`, `outline/plans/app-x-*`. Touch nothing else.
- Program modules carry the chapter in their name (`ch05_wall.py`, `test_ch05_wall.py`): two
  files called `model.py` pass alone and fail together.
- A constant already in `data/constants.yml` is used by name; a new one gets an exact name
  without a chapter number.
- Check with `python tools/check_chapter.py NN`; `check_book.py` also shows the unfinished
  work of others. Render with `python tools/draft.py NN --to pdf` (a folder of its own; it
  waits for a free place).

## 2. The computer is shared

- At most two figure builds at once per writer, two worker processes in a program, and one
  thread for numpy (`OMP_NUM_THREADS=1`).
- A program finishes in about a minute. A long simulation stores its result and says how.
- Scratch files go to your own folder in the system's temporary directory.
- Never stop a process you did not start, and never delete what you did not create.

## 3. Symbols: one meaning in the whole book

| Symbol | Meaning | Unit |
|---|---|---|

If a letter must have two meanings, list both here with their chapters. Each chapter says in
words what it means where it first stands, and the two never meet in one lesson unexplained.
The opposite fault is as common: one quantity with three symbols.

## 4. Units and reference conditions

- (which unit for each quantity; which reference temperature, pressure, basis or year)

## 5. Who builds what

The owner derives and explains; the others recall it, with the formula, in one or two sentences.

| Idea | Owner chapter |
|---|---|

## 6. Numbers of the running project

- They come from `companion/design/` by name (`read("design", "<key>")`). Nobody types them.
  The owner chapter derives a value and must reproduce it; an owner who finds an error
  reports it, and nobody changes the numbers alone.
- Early chapters use their own small, clearly named examples.
- Weak points that the owner chapter must say openly to the reader:

| Chapter | Weak point (an assumed value, a model outside its range, a missing effect) |
|---|---|

## 7. Limits

- What a model of this book may claim, and what it may not:
- What the book must never contain (`outline/decisions.md`):
- Cite only what you opened. A recalled value is `assumed` and says so; what only a paid
  standard says is «وارسی نشده».

## 8. Revisions of the project's design (binding)

When a chapter shows that an early value was wrong, the first value is not silently
rewritten: the book tells both. One row for each revision.

| Date | Quantity | First value | Revised value | Why, and which chapter shows it | Files that must follow |
|---|---|---|---|---|---|
