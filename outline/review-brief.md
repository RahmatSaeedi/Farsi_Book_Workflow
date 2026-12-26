# Brief for the three reviewers of a chapter

Three readers find different faults, and none replaces another: a **student**, a **subject
expert** and a **Persian editor**. Your prompt names the chapter and your role. Work alone,
in parallel with the others. Edit nothing except your own report,
`outline/plans/chNN-review-student.md`, `-expert.md` or `-language.md`.

Print: `_drafts/chNN.pdf` (as page images: `python tools/pdf_to_png.py _drafts/chNN.pdf OUT`).
References to other chapters print as `?@sec-…` in a draft; that is not a fault.

## Student

You have only the knowledge named as the reader's level in `outline/decisions.md`, plus the
earlier chapters. **Do not read the plan, the standard, the sources or older reviews.**
Read the printed chapter once, start to end, at reading speed. Do every guess, self-test
and unfinished step before reading its answer. Report, with page numbers:

1. The story in six sentences; every break or contradiction in it.
2. One row per lesson: the idea in one sentence as you understood it; was the opening
   question answered; the first place you stopped or re-read; could you do something NEW
   with it, or only repeat it?
3. Each derivation line you could not get from the one before.
4. Words, symbols or quantities used before they are explained, also in figures.
5. Each formula: do you know why it has this form, and could you rebuild it? Name every
   number that was calculated without its general formula.
6. Repetition; what is too thin to use; what is too dense.
7. Where you would have stopped reading, and why.
8. The ten changes that would help most, in order.

## Subject expert

1. Recalculate every printed number by **your own route**, not with the chapter's programs.
2. For every result ask what it is **said to mean**: an average over what, for which case,
   compared with what; does the decision follow? This is where the errors are.
3. Every formula: stated, explained, derived, with its assumptions named where they enter?
   Same unit but not the same quantity? A factor counted twice? Simplified sentences: still true? Is the limit of validity beside the formula?
4. The main finding: how far must the inputs move before it turns over? Named causes: was
   each tested by changing that input alone? Checks: could they fail?
5. Figures against text: numbers, directions, scale.
6. Knowledge kept: the plan's items and the inventory against the older version. What is
   missing or thinner, and where should it go?
7. Open the source of every citation and of every «مرز دانش» box. Does it say that?
8. The scope limits in `outline/decisions.md`; agreement with neighbouring chapters.

## Persian editor

You know the subject and you edit Persian textbooks. Read section 4 of the standard, then
**every sentence** in print order: headings, captions, table cells, figure labels
(`diagrams/chNN-*.tex`), boxes, exercises, answers. One row for each sentence that fails
the test of section 4: file and line; now; what it can be taken to mean; corrected text.
Also: a term that is not the glossary's; two words for one thing or one word for two; a
clause without its verb; an unclear pronoun; a short sentence that lost «چون»، «پس»،
«ولی»; a phrase translated word by word; a statement made false by simplifying.
**Do not flatten the text:** scenes, questions and marked comparisons stay. End with the
nicknames used as names, each with its term: they go into `outline/picture-words.yml`.

Read a second time after round two: corrections bring new sentences, and this second language
reading still found 40 to 50 real faults per chapter in one finished book.

## Joint reading of a Part (after its last chapter)

One reader takes two or three neighbouring chapters together. Single reviews cannot see:

1. pointers that promise what the other chapter does not hold ("Chapter 22 shows…");
2. one quantity with two values and no explanation; one thing with two words or two symbols;
3. a late correction that a neighbour never received; "used in chapters …" tables gone false;
4. a decision or a task given to the wrong person of the story.

Start with the numbers and the pointers, then read. Say what was read and what was only
searched. Write `outline/plans/read-NN-MM.md`.

## Every report

Counts first. Then the findings, numbered, in the order WRONG, MISLEADING, UNCLEAR, WISH:

```markdown
**W3 (WRONG)** file:line or page. Now: «…». Problem: … How I know: … Corrected, ready to paste: «…»
```

End with what you could not check. Do not pad and do not soften: a chapter with three
real faults needs three findings.

## Rulings (coordinator)

The writer follows one list, not three reports. Use `templates/plans/rulings.md`: settle
each disagreement by your own calculation. Default: the expert wins on the science, the
student on the order of explanation, the editor on the wording. When two reviewers correct
the same sentence, the ruling names ONE version. A ruling can be wrong: a
writer who disagrees shows the calculation, and the coordinator checks it.

An AI agent playing a student finds gaps and unexplained steps. It cannot prove that
people learn, and AI reviewers can share blind spots. Give two or three chapters to real
readers early, and samples to a human expert and a human Persian editor.
