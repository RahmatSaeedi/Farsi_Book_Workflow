# Brief for the writer of a chapter

One writer per chapter: plans, writes, draws, programs and corrects. Do not hand lessons
to helpers and do not edit other chapters. Think like the best teacher you ever had.

## Read first, in this order

1. `outline/contract.md`: what belongs to you, the symbols, who builds what. Then
   `outline/readability-standard.md`. It wins over every other file on style.
2. The approved pilot, or the model lessons until there is one: first as a reader, then as a
   writer.
3. `outline/decisions.md` (the author's words) and `outline/story.md`.
4. The openings and summaries of the chapters before and after yours.
5. The glossary rows of your chapter, and `outline/status.md` for changes that other
   chapters owe to yours (the carry list).

## Plan before writing: `outline/plans/chNN-plan.md`

Start from `templates/plans/chapter-plan.md`: every item of the book plan with its lesson;
one row per lesson (question, idea, wrong guess, picture, terms); the opening puzzle and
where its answer stands. **Test the puzzle first with a one-page program**: does the answer stay
the same when the inputs change by 10, 25 and 50 %? Search the earlier chapters for what they
promised about yours. If an older version of the chapter exists, also the **knowledge
inventory**: one line for every derivation, method, result, limit and piece of data, each
with its new home. "Too hard" is not a destination: teach it in smaller steps or put it
one layer down.

## Write

- Write each lesson **new**, from the plan. Do not patch old sentences.
- Programs and tests first (`companion/chNN/`): every formula against a hand calculation.
  Constants come from `data/constants.yml`, values of other chapters by name
  (`companion/bookdata.py`). Never edit a file in `expected/` to match the text.
- Say for each lesson, before writing it: what each symbol is physically and measured from
  what; what happens in an extreme case. Draw the situation: a wrong idea often cannot be
  drawn.
- A formula is always stated, explained and derived; a numerical example never stands in
  place of its formula.
- A main lesson must stay true for a reader who skips the supplementary one.
- A simplified sentence must still be true. If it needs "in this range", write that.
- «مرز دانش» only from a source you opened. Cite what you read: if a report quotes an
  older paper, cite the report and name the chain in words.
- Glossary, constants, sources, ledger, coverage and status: only through
  `python tools/add_shared.py`. Outline, story, standard, contract, theme and tools belong to
  the coordinator: propose changes in your report.

## Faults that return: look for each one before you report

1. A true number with a false conclusion, or a cause that nobody tested.
2. Two values compared on different assumptions.
3. A necessary condition written as if it were sufficient.
4. A number quoted without the case it belongs to.
5. A rule that the chapter's own table disproves.
6. Agreement that comes from two errors cancelling, or from one route used twice.
7. "Nobody has measured this", written without a search.
8. The last page not answering the first.
9. Caption, figure and text disagreeing.
10. A word or symbol used before it is explained, often in a figure.
11. One letter with four meanings.
12. A correction made in the lesson but not in the map, summary, answers, exercises or
    appendix. Search in Persian digits, Latin digits, scientific notation and rounded
    forms, and search for the claim in words.
13. Contradiction with a neighbouring chapter.
14. A long middle with no person, picture or question.
15. A numerical example in place of the general formula, or a formula without its derivation.
16. Two values with the same unit that are not the same quantity: per year, per demand and
    "given that it happened"; gross and net; dry and wet; mean and design day.
17. Two opposite errors presented as a bound, or a result on the limit presented as a decision.
18. A factor applied to a number that already contained it.
19. A finding without its condition. Copy the places where it stands (key idea, map, caption,
    summary, answer) side by side and compare them word by word.
20. "All", "never", "the best" where the evidence says "at least in the cases we tried"; "we
    saw nothing" without the smallest effect that would have been seen.
21. The answer given away: in the map, a caption or an earlier example, before its lesson.
22. A judging word («خوب»، «کافی») that reads as an approval, or an exercise that reads as an
    instruction for real work.

After each Part the coordinator adds the faults that returned. This is how the method
improves.

## Before you report

- [ ] The last page answers the first, for the same quantity.
- [ ] Each key idea, caption, heading and summary line is true and clear when read alone.
- [ ] Every term is introduced once, in bold, with its English name, and then used.
- [ ] Every conclusion follows from printed numbers; every named cause was tested.
- [ ] Every check says what differs between the two routes, and what it does not show.
- [ ] A sentence that was shortened was read again: shortening makes second meanings.
- [ ] Every item of the plan and of the inventory has its home.
- [ ] `python tools/draft.py NN --to pdf` was run after the last edit, then
      `python tools/check_chapter.py NN` reports 0 failed. (It refuses an old PDF.)
- [ ] You looked at every changed page as an image (`tools/pdf_to_png.py`).
- [ ] Changes that other chapters need are listed in your report.

Report in under 400 words: what is done, what you could not check, what others must change.
