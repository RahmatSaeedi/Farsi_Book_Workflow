# Writing a Persian science book that people can learn from

What one large project learned, how its rewrite is managed, and what it changed in the Farsi book workflow.
Written 2026-12-23, lessons added 2026-12-24, to be carried to another book. You can read it without the project beside it; section 10 lists the files to copy.

**The project.** A Persian (right-to-left) engineering textbook of 73 chapters in 14 print volumes, made with Quarto and LuaLaTeX.
An author works with an AI coding agent (Claude Code), which coordinates other agents. The first draft of all 73 chapters was finished and
checked. The author then read it and found it hard to follow, so it is being rewritten chapter by chapter.

**Where it stands (2026-12-26).** All 73 chapters are rewritten and the 14 volumes are built. Sections 1 to 10 were written while
the work was going on, so their counts are of that time; the lessons of the later Parts and of the final builds stand at the end of
section 11. The short version, brought together with three other finished books, is `docs/WORKFLOW.md`.

**Contents**

1. The lessons in one page
2. What went wrong in the first draft
3. How a science lesson should be built
4. Persian: the exact word
5. Numbers, data and honesty
6. How the rewrite is managed
7. What reviews find
8. Tools and gates
9. Persian typesetting fixes
10. Moving this to another book
11. Templates to copy
12. What is still open

---

## 1. The lessons in one page

1. **Correct is not the same as readable.** The first draft passed every check and was still hard to learn from. No check had asked
   whether a student could follow it.
2. **You get what you reward.** A minimum page count produced padding. "Carry every number" produced walls of numbers. A checker that
   looked for fixed phrases produced chapters that all sounded alike.
3. **One lesson = one question = one idea = one picture.** If the picture cannot be drawn, the idea is often wrong.
4. **Easy means understood at once, in one way only.** Replacing a technical term with a friendly everyday word made the Persian harder,
   and sometimes false.
5. **Write the lesson new, from a plan.** Do not patch old sentences.
6. **Keep the depth, move it.** List everything the old chapter knows and give each item a new home before writing.
7. **The arithmetic is usually right. The sentence that says what it means is where the errors are.**
8. **Three different readers find different faults:** a student, a subject expert and a language editor. None replaces another.
9. **When a rule has been broken several times, build a check for it.** Saying the rule again does not work.
10. **Approve one pilot chapter before writing the rest,** and have the author read it as a reader, in print.

If you take only one thing: do the pilot, the three reviews and the exact-word rule from the first chapter on. In this project they came
after the whole book had been drafted once, and that is why it is being written twice.

## 2. What went wrong in the first draft

| Fault | What the reader met | What had caused it |
|---|---|---|
| Walls of numbers | Sentences that read a table aloud | "Carry every number" was rewarded |
| Padding | The same formula or table explained twice | A 1,200-word minimum per lesson and a minimum page count |
| Template feel | Every lesson with the same bold labels, the argument invisible | A checker that searched for fixed phrases |
| Missing pictures | Many late chapters with no lesson figure at all | No check ever asked for one |
| Workshop dust | Ledger codes, tick marks and raw program output in the text | Notes for reviewers left in the reader's text |
| Slow start | Three to five pages of lists and tables before the first idea | A fixed chapter skeleton |

None of these is a mistake in physics. All of them hide the physics.

### Measured change, Chapters 1 to 24

Counted by `tools/check_readability.py` on the first draft and on the present text.

| Measure | First draft | Rewritten |
|---|---|---|
| Words, all 24 chapters | 867,658 | 452,733 (52 %) |
| Lessons | 565 | 601 |
| Words per sentence (median chapter) | 21.2 | 12.6 |
| Sentences longer than 40 words | 2,375 | 6 |
| Numbers per 1,000 words (median chapter) | 55 | 34 |
| Cross-references per lesson (median chapter) | 19.7 | 3.7 |
| Figures | 260 | 666 |
| Lessons with no visual | 304 | 0 |
| Raw program printouts in lessons | 653 | 0 |

The number of lessons went up while the words were almost halved. What left was repetition and tables read aloud.

**Do not turn these into targets.** They show where to look. A lesson that passes them all and bores the reader has failed.

## 3. How a science lesson should be built

### The promise

A second-year student reads one lesson in one sitting, without turning to another page. At the end they can **say the idea in one
sentence, draw it, and use it on a new case.** A sentence that serves none of these moves to the end of the chapter or goes.

### The path of a lesson

People learn by meeting a problem, guessing, seeing, reasoning, calculating, then generalising. Use this as a path, not as headings:

1. **A way in.** Something real that ends in ONE question.
2. **A guess.** The reader commits to an answer before being told. The lesson must come back and settle it.
3. **See it.** The physical picture in plain words, with a figure and no symbols.
4. **One easy number.** A small case that can be done in the head.
5. **Build the relation.** First as a sentence, then in symbols. At most three new symbols before they are used.
6. **Read the equation.** What happens if this grows, or that goes to zero?
7. **Calculate together.** One worked case in displayed steps.
8. **See the pattern.** A chart or small table, and one sentence saying what to notice.
9. **Where it stops working,** and what takes over.
10. **Take away.** The idea in one sentence, then three self-test questions: one recall, one "why", one new situation.
11. **A bridge** to the next lesson.

Small ideas skip steps. No lesson adds a paragraph to reach a length.

### Do not let the path become a mould

The first pilot followed the path 22 times out of 22, with 102 boxes. The test reader stopped reading the boxes by lesson 10. So:

- Vary the way in: a decision, a surprising picture, a wrong answer that looks right, a piece of history, something to try at the desk.
  Never the same way twice in a row.
- Use a guess box only where intuition really splits, in about half of the lessons.
- Use a warning box in at most one lesson in three. A person in the scene can make the mistake instead.
- At most four boxes in a lesson, besides the self-test.
- Close the decision. The opening question gets a number and a choice, not only a method.

### Teach from the ground up

The author's standing request is that every equation be built, derived and explained.

- State the plan of a derivation in one line. Then number the steps: one move per step, each with its reason, then a check.
- "Substitute and integrate", followed by the result, is not a derivation. Show the hard step.
- A student with a pencil must be able to reach every printed number from data printed in that lesson. If a program made the number, say so.
- If a derivation passes about fifteen lines, keep the plan, assumptions and result in the lesson. Put the full algebra in a section at the
  end, and name that section in the lesson.
- State the limit of validity beside the formula, not in a list at the end.

### Keep depth in its own places

- **Main route and supplementary lessons** («مسیر اصلی»، «درس تکمیلی»). A main lesson may use a supplementary result only if it repeats that
  result.
- **«عمیق‌تر»** boxes hold the exact form or graduate view. A reader who skips them loses nothing needed later.
- **«مرز دانش»** boxes hold one recent result, explained. Only from a source that was opened. One good result beats five names.
- **«ریاضی لازم»** boxes are short, with one tiny example.

Before rewriting, make a **knowledge inventory**: one line for every derivation, method, result, limit and piece of data in the old
chapter, each with its destination. "Too hard" is not a destination. The expert reviewer checks the inventory against the old text.

### The chapter as a story

- One opening scene or puzzle carries the chapter. The last page answers it, **for the same quantity it asked about**.
- The deciding fact must be met before the answer is given. A puzzle without a fair clue is a trick.
- Chapter shape: one-page opening; map with one figure and at most 200 words; lessons; worked examples; consequences for the running
  project; summary; exercises; data and sources; tools and validation; references; scope.
- Worked examples fade: the first is complete, the next leaves one step to the reader, the last gives only the plan and the answer.
- A Part ends with a **design studio**: a real decision, the data needed, tasks, checks, a model answer and a marking table. The model answer
  must do every task using only the data the reader was given.

### A small cast

Four fictional people make the decisions and voice the natural mistakes. The author chose to keep them after reading the pilot.

- Each has a fixed profession, and the work belongs to the one whose job it is.
- They are right at least as often as wrong, and nobody is the fool.
- They appear only where a person would really ask or decide, in one or two lines of natural speech. No biographies and no long dialogue.
- All shared facts (places, dates, numbers, people) live in one story file. Only the coordinator edits it.

### Pictures

- Geometry, curves, flows and timelines are always drawn.
- The text says in one sentence what to look at. The caption gives the conclusion, not the names of the axes.
- Read the caption, the figure and the text below it together. They often disagree.
- One drawing can return through a whole Part, with a different piece lit each time.

## 4. Persian: the exact word

This was the author's most important correction. It outranks every other rule of style.

### What happened

The rewrite standard said "prefer the everyday word" and never said to return to the term. The result was this sentence:

> احتمال هر سرنوشت سهم قرص آن از کل است.

«قرص» (disc) stood for «سطح مقطع» (cross section), and «سرنوشت» (fate) for «نوع برهم‌کنش» (type of interaction). «سهم … از کل» did not say what
of what. The author misread the sentence. The correct one is longer and clearer:

> احتمال هر نوع برهم‌کنش برابر است با نسبت سطح مقطع آن برهم‌کنش به سطح مقطع کل.

A count then found 158 picture words in key sentences of the six chapters rewritten so far. Worse, 178 of their 540 glossary terms had
vanished from the text. A student who never meets the term cannot look it up, read a paper or pass an examination.

### The rules

1. **After a term is introduced, use the term.** A comparison stays in the paragraph that makes it, is marked as one («مثل»، «گویی»، «فرض کنید»),
   and ends with the term.
2. **Never use a picture word** in a definition, a law, the reading of an equation, a key-idea box, a heading, a table, a caption, a question, an
   answer or a summary. Those sentences are read alone, later.
3. **State the relation in full.** Name both quantities and the operation: «برابر است با نسبت … به …»، «با … متناسب است».
4. **Use the verb of the science:** جذب می‌شود، پراکنده می‌شود، واپاشی می‌کند. Not می‌خورد، می‌پیچد، می‌میرد.
5. **Avoid a word with a second meaning nearby.**
6. **No riddles.** A sentence has its verb. A pronoun has one possible owner.
7. **A heading names its subject** with the word a reader would look up.
8. **One word for one thing in the whole book,** and it is the glossary's word.
9. **The chapter teaches its vocabulary.** Each term appears once in bold with its English name, where its idea is built, and is used from
   there on.

**The test.** Take the sentence off the page and give it to a Persian teacher of the subject who has not read the lesson. Do they understand it
at once, in one way only, and is it then true?

### Persian traps found in this book

| Trap | Why it misleads | Write |
|---|---|---|
| «نه» for the number nine | It also means "not" | «۹» |
| «چهار برابر کمتر» | Not a defined operation | «یک‌چهارم» |
| «توان» for an exponent | It also means power and ability | «نما» for an exponent |
| «سهم» without its whole | A share of what? | «سهم … از …» in the same clause |
| «بیشتر» before a noun | Reads as "more" or "most" | «قوی‌تر»، «بخش بزرگ‌تر …» |
| «بار» for a ratio | It counts events | «برابر» |
| «آبی» after a noun, meaning water | Reads as "blue" | «پر از آب» |
| «پایدار» for constant | It means stable | «ثابت»، «حالت پایا» |
| «ساعت» for a time scale | It means hour or clock | «مقیاس زمانی» |
| «نامعلوم» for uncertain | It means unknown | «دارای عدم قطعیت» |
| «نسبت به …» opening a clause | Reads as "compared with" | Rebuild the sentence |
| A percentage alone | Per cent of what? | Name the quantity and the base |

### Short sentences need their logic

Cutting long sentences created a new fault. Short sentences lost «چون»، «پس»، «ولی» or their verb. That was the main cause of 292 corrections in
one chapter.

- Keep a cause, a condition or a contrast in **one** sentence with its consequence.
- About 12 words is a typical length here, not a rule. The working limits are: usually under 22, never over 40.
- A condition lost in shortening can make a sentence false.

### Spelling and markup conventions

- No mark on the ezafe after a silent he: «هسته پرتوزا». This was the author's choice. Choose once and record it.
- Persian ی and ک, never the Arabic forms. Half-space (ZWNJ) in «می‌شود» and «پیش‌بینی».
- Persian digits in prose. Latin digits inside mathematics, code and left-to-right spans.
- No Persian words inside mathematics.

### Managing words across a long book

- The glossary file is the only source. When two words compete, count their use in the finished chapters, choose, change the glossary row,
  record the decision with its date, and list the chapters that must follow.
- Settle such words **before** the pilot if you can. «محک» against «بنچمارک» (benchmark) was settled late and had to be changed in many chapters.
- Never replace a word blindly. A scripted change of «جابه‌جایی» broke three sentences, because the word means both displacement and convection.
- Every language review ends with a list of the nicknames it found. Add them to the word list that the checker reads.

## 5. Numbers, data and honesty

### Numbers in prose

- **Prose carries meaning. Displayed steps and tables carry arithmetic.** More than two numbers in a sentence belong in a display.
- Round in prose. Keep full precision in worked steps and tables.
- Turn a number into something felt: a ratio, a time of day, a length.
- Delete a number that changes nothing the reader thinks or does.

### One source of truth

- Constants and project values live in data files, each with its source and retrieval date. Programs read them. Prose never invents one.
- Tables of computed numbers are generated by programs, never typed.
- A quantity has one owner chapter. Others read it **by name** from a hand-over file with six fields: value, unit, note, tag, source, retrieved.
- A key name says which object or basis it describes. It never contains a value that may change.
- `expected/` files record what a program printed. Never edit one to match the text.

### Say where a value comes from

| Tag | Meaning |
|---|---|
| الف | Read from an evaluated data library |
| ب | Read from a benchmark or reference document |
| ج | Assumed for teaching |
| م | Computed by this book |

- The test for «ب» is: **was a document actually read?** A value recalled from memory is «ج».
- A result computed from a teaching assumption never becomes reference data, however good its other inputs are.
- Cite what you read. If a report quotes an older paper, cite the report and name the chain in words.
- Tags, dates and ledger codes belong in the data section at the end of the chapter, not in the lesson.

### Honest checks

- **Beside every agreement, say what differs between the two routes.** Agreement to fourteen digits usually means one route used twice.
- A check that cannot fail is not a check. Ask what result would have refuted the claim.
- Before naming a cause, change that input alone and see whether the result moves.
- For random sampling, print the statistical error of the quantity being compared, and the number of samples.
- A limit of a formula is not a limit of nature. A bound is not a value. If a bound is loose, say by how much.
- A simple model cannot decide what lies inside its own error.
- An honest negative result is a good lesson. Keep it.

## 6. How the rewrite is managed

### Roles

| Role | Does | Does not |
|---|---|---|
| Author | Decides style, words, scope and cast; reads the pilot and the PDFs | Need to answer before each next step |
| Coordinator (main agent) | Briefs, reruns checks, recalculates disputes, writes rulings, owns shared files | Trust a report without checking it |
| Writer (one per chapter) | Plans, writes, draws, programs, corrects | Hand lessons to helpers, or edit other chapters |
| Student reviewer | Reads the printed chapter once, as a learner | See the plan or the old text |
| Subject expert | Recalculates by an independent route; checks meaning and lost knowledge | Use the chapter's own programs |
| Persian editor | Tests every sentence, caption, label and answer | Flatten the scenes and good comparisons |

Reviewers edit only their own report.

### The loop for one chapter

1. **Brief.** The writer gets the standard, the model lessons, the story file, the neighbouring chapters and the notes of the Part.
2. **Plan.** For each lesson: the question, the idea, the natural wrong guess and the picture. Also the knowledge inventory.
3. **Write new,** from the plan. Then run all checks and look at every changed page as an image.
4. **The coordinator reruns the checks.** A writer's "all clean" is a claim until this is done.
5. **Three independent reviews,** in parallel.
6. **Rulings.** The coordinator settles disagreements by its own calculation and writes one numbered list. The writer follows that list, not
   three reports that may conflict. A ruling can be wrong too: a writer who disagrees must show the calculation, and the coordinator checks it. Useful default: the expert wins on physics, the student wins on order of explanation.
7. **Round two** by the writer, with a log of old and new values.
8. **Close.** Rerun the checks, look at pages, update the glossary, example titles and status, and send the PDF to the author.

After each Part, make one consistency pass over words, story and numbers used twice. Then build that volume and **read samples of it**.

**What the joint reading of a Part finds** (Parts II and III, 19 chapters, each already reviewed alone):

- "Chapter 22 shows ..." where Chapter 22 does not. Open every place a sentence points to. This was the most common serious fault.
- The same quantity with two values and no reason given. Two values are fine when the second place says why, for example a different water speed.
- A chapter corrected late, while its older neighbours still use its old words.
- Tables that say "used in Chapters 10 and 26" when nothing there uses the number. Say "useful for", or check it.
- Work given to the wrong person in the story, and two spellings of one technical word. Settle the word for the whole book and record it once.

Start with numbers and pointers, then read. For more than about six chapters one reader cannot read every line; the report must say what was only searched.

**What only the built volume shows:** faults of the binding, not of a chapter. Our part page printed "Part I" above the title "Part Three", because the page class
counts again from one in every volume. Look at the first page of every part, one page with references to other volumes, and the list of references.

### Working in parallel

- At most four or five writers at once. The limit is how much the coordinator can really check.
- Write first the chapter that others depend on.
- One render at a time, protected by a lock file.
- Shared files (glossary, outline, story, appendices, theme, tools) belong to the coordinator. Writers propose changes.
- Give each writer its own block of ledger numbers. A free number is not an owned number.
- When lessons are added or reordered, recheck the bridge sentence of every lesson, the map and the summary.
- "The book does not contain X" goes stale within hours while others are writing. Check again at the end.

### Surviving interruptions

A long book outlives any session, usage limit or context window. What is not in a file is lost.

- One live **status file**: state of each chapter, what is running, what comes next, and what other chapters must change.
- One log per chapter, with decisions, values changed and what is not done.
- The author's decisions are recorded word for word with a date.
- When a correction affects a chapter not yet rewritten, add it to a carry list with file and line.
- Before stopping, write the exact next step so that a new agent with no memory can continue.
- Keep the status file short by archiving old entries. Ours grew very long lines and must now be searched, not read. The project memory file grew
  to 1.6 MB, which is a mistake to avoid.

### Safety

- The approved first draft is a separate, read-only copy. Every comparison is made against it.
- Use version control if you can. This project does not, so files are copied aside before any bulk edit.
- Keep the scope limits in every brief. For a technical book, name what it must not contain, such as operating procedures or claims of safety.
- Keep private details out of web searches and outside services.

## 7. What reviews find

A chapter that had passed every automatic check still came back with several faults marked WRONG from each reviewer. Most counts were
between 3 and 16 for the student, 3 and 14 for the expert. The language review of one chapter listed 250 rows, 28 of them false statements.

### The faults that return

1. A true number with a false conclusion, or a cause that nobody tested.
2. Two values compared on different assumptions.
3. A condition that is necessary, written as if it were sufficient.
4. A number quoted without the case it belongs to.
5. A rule that the chapter's own table disproves.
6. Agreement that comes from two errors cancelling.
7. "Nobody has measured this", written without a search.
8. The last page not answering the first.
9. Caption, figure and text disagreeing.
10. A word or symbol used before it is explained, often in a figure.
11. One letter with four meanings.
12. A correction made in the lesson but not in the map, summary, answers, exercises or appendix.
13. Contradiction with a neighbouring chapter.
14. A long middle with no person, picture or question. Test readers named this as the place they would have stopped.

### Three examples

- **The untested cause.** A puzzle blamed a container for an 8.9 % difference between two instruments. That figure came from a shortcut in the
  path length; a proper calculation gave 2.5 %. The puzzle now rests on the height of the vial, which gives the right size and can be tested.
- **The check that could not fail.** A studio's test was built from the same assumption as the answer it tested. It was replaced by one that
  could disagree.
- **The wrong picture.** A lesson used the angle of a ray as if it were the tilt of a hole. Every number looked plausible for months. Drawing the
  situation exposed it.

### Searching for every copy of a corrected claim

- Search in Persian digits, Latin digits, scientific notation and rounded forms. In one chapter a search in Latin digits alone covered about 8 %
  of the digits.
- Search for the **claim** too. "We have not compared this" can become false with no digit changing.
- Search for old inputs, not only old results.

## 8. Tools and gates

### Rules learned

1. **A gate nobody runs in its widest form is not a gate.** Every chapter passed its own check while the whole book held 32 errors.
2. **Include work in progress and generated files.** Both were once skipped silently.
3. **"0 problems" means nothing without the coverage.** One number checker was looking at 2.5 % of the numbers.
4. **False alarms kill a gate.** When it flags careful work, suspect the gate first. Test every new rule on the whole book.
5. **Check the output, not the generator.**
6. **A rule broken many times needs a gate.** Six chapters lost LaTeX commands to scripted edits although the brief named the danger.
7. **A gate checks form, not truth or teaching.** Reviewers do that.

### Tools added to the workflow

| Tool | Catches |
|---|---|
| `check_readability.py` | Long sentences, number density, lessons without a visual, labels lost against the old draft |
| `check_terms.py` + `picture-words.yml` | Picture words in key sentences; glossary terms that have vanished |
| `check_claims.py` | "The book does not have this", when it now does |
| `check_handover.py` | A value read by name from another chapter that no longer exists |
| `check_figures.py` | A figure whose PDF is older than its SVG |
| `check_glyphs.py` | Characters silently missing from the printed page |
| `check_ledger_ids.py` | Duplicate or misplaced ledger numbers |
| `check_numbers.py` | Numbers in prose that no program printed (an aid, with its coverage shown) |
| `check_volume_freshness.py` | Built volumes older than their sources |
| `merge_staging.py`, `gen_data_appendices.py` | Merging writers' proposals; building the data appendices |
| `draft.py` (extended) | Render lock, kept copy of each PDF, only the figures that are needed |
| `lint_chapter.py` (extended) | Missing citations, control characters, LaTeX left outside mathematics, appendix fragments |

`check_teaching.py` belongs to the abandoned first standard: it asks for fixed phrases and a word minimum. **Do not carry it over as it is.**

Known limit: `check_figures.py` compares SVG with PDF. It did not notice figures whose `.tex` source had changed without a rebuild. Compare
the `.tex` date as well.

### Editing LaTeX text safely

A script can turn `\neq`, `\times`, `\rho` or `\alpha` into a line break, a tab or a control character. Nothing looks wrong in the editor.

- Use exact literal replacements, never a regular expression, on text containing LaTeX.
- Use raw strings, UTF-8 and LF line ends. Assert the number of replacements.
- Scan the written file for control characters **and** for orphaned tails at line starts: `eq`, `ho`, `imes`, `heta`, `rac`, `lpha`.
- No literal `|` or `$` in a table cell. Use `\lvert … \rvert` and `\mid`.

### Tests

- Test formulas against hand calculations, and test that typed numbers match the programs.
- Run the full suite regularly, not only one chapter. Two chapters with a program of the same name passed alone and failed together.
- Tests must never write the files the book prints.

## 9. Persian typesetting fixes

These are in `theme/`. Each came from looking at printed pages; most gave no error message.

| What the page showed | Fix |
|---|---|
| "25 µm" printed as "25 m" (Greek letters vanished in 747 places) | Greek inside upright text now comes from the mathematics font; `check_glyphs.py` guards it |
| "cm⁻¹" printed as "cm¹" | A fallback font that has the superscript minus |
| An inline formula broken over two lines, read in the wrong order | No break after a relation or operator |
| Persian words split at the half-space | Very high hyphenation penalty |
| A heading alone at the foot of a page | The heading moves with the box or table that follows |
| One table row alone, or an empty repeated header | Short tables stay whole; long ones keep two rows together |
| A figure running off the page after a long table | Page height restored after the table |
| Reference list with full stops and links in the wrong place | References set left to right |
| Each volume starting again at Chapter 1 | The number comes from the chapter label |
| «فصل فصلِ ۴» in cross-volume references, hundreds per volume | Fixed in `volume-xref.lua` |
| Key-idea boxes in alarm red | Colours by meaning: idea violet, depth grey, warning orange |

**Always look at the pages.** Convert them to images and check the opening, each changed page, wide tables and dense figures. Read some
cross-references in the built volume.

## 10. Moving this to another book

### Files to copy

| Copy | Then |
|---|---|
| `theme/`, `tools/`, `templates/`, `fonts/`, `docs/` | Use as they are, except `check_teaching.py`; review `import_brief.py`, `gen_data_appendices.py`, `check_handover.py`, `check_ledger_ids.py` and `fix_epub.py`, which hold project names |
| `_quarto*.yml`, `requirements.txt`, `diagrams/_preamble.tex` | Change title, author and colours |
| `outline/readability-standard.md` | Keep the rules; replace the examples from this field |
| `outline/rewrite-brief.md`, `rewrite-review-brief.md`, `plans/review-prompt-common.md` | Replace terms, scope limits, paths and chapter numbers |
| `outline/campus-story.md` | Keep the form; write your own story |
| `outline/picture-words.yml` | Keep the form; start a new list |
| `glossary/terms-fa-en.csv` | Keep the columns `en, fa, abbr, notes, first_chapter`; keep rows that fit |
| `companion/<project>/` | Rename; it holds the data and chapter loaders |
| Two or three finished chapters | As model lessons |

Do not copy `CLAUDE.md`, `rewrite-status.md`, the data values, the reviews or the author's personal details. Start a **short** `CLAUDE.md`: one
page of binding rules and pointers.

### Order of work for a new book

1. Agree with the author on the reader, scope, depth, spelling, cast, and what the book must not contain. Record it word for word.
2. Write the outline and the coverage list. **Set no minimum pages or words.**
3. Write the glossary for the first Part. Settle competing words now.
4. Write the story file and the readability standard with examples from your field.
5. Write **two model lessons**, one from an easy chapter and one from a hard chapter.
6. Write **one pilot chapter** through the full loop: three reviews, rulings and round two.
7. The author reads the pilot in print. Change the standard now.
8. Write in order of dependence, Part by Part. Build and read each volume.
9. After each Part, add the faults that returned to the brief. This is how the method improves.
10. At the end: preface, appendices, a book-wide word pass, then all volumes.

### If the book already exists and is hard to read

1. Freeze a read-only copy.
2. Measure it with `check_readability.py`, and have someone new to it read one chapter.
3. Rewrite one easy lesson and one hard lesson. Show both to the author before anything else.
4. Continue from step 6 above, with a knowledge inventory for each chapter.

## 11. Templates to copy

### Lesson plan (one row per lesson)

```markdown
| Lesson | The one question | The one idea (one sentence) | Natural wrong guess | Picture | Terms taught |
```

### Knowledge inventory

```markdown
| Item in the old chapter | Kind (derivation, result, limit, data, history) | New home, or "duplicate of …" |
```

### Lesson skeleton (Quarto)

```markdown
#### عنوانی که موضوع را با اصطلاح درست نام می‌برد {#sec-chNN-x-name}

صحنه کوتاه، با یک پرسش در پایان.

::: {.callout-note}
## پیش از ادامه، حدس بزنید
پرسشی که درس به آن بازمی‌گردد.
:::

##### عنوانی که چیزی می‌گوید {.unnumbered}

تصویر، عدد ساده، ساختن رابطه، محاسبه، حد اعتبار.

::: {.callout-important}
## ایده اصلی
یک جمله کامل، با اصطلاح دقیق و شرط درستی آن.
:::

::: {.callout-note}
## خودتان را بیازمایید
۱. یادآوری  ۲. چرا؟  ۳. موقعیت تازه
:::
```

### Review finding

```markdown
**W3 (WRONG)** file:line or page. Now: «…». Problem: … How I know: … Corrected, ready to paste: «…»
```

Order: WRONG, MISLEADING, UNCLEAR/SMALL, WISH. Counts first. End with what could not be checked.

### Rulings file

```markdown
# Chapter NN: rulings on the three reviews (date)
Do every item unless this file says otherwise.
1. **What changes, in one line** (source: student W2, expert M1). Reason, and how it was checked.
   - every place that must follow: program, figure, caption, summary, answers, appendix, other chapters
```

### Questions before a chapter is finished

- [ ] Does the last page answer the first, for the same quantity?
- [ ] Is each key idea, caption, heading and summary line true and clear when read alone?
- [ ] Is every term introduced once, in bold, with its English name, and then used?
- [ ] Does every conclusion follow, and was every named cause tested?
- [ ] Does every check say what differs between the two routes?
- [ ] Does every item in the inventory have its home?
- [ ] Was the last render made after the last edit, and were the pages looked at?
- [ ] Do the book-wide checks pass, and not only those of this chapter?
- [ ] Are changes for other chapters on the carry list?

### Lessons added after Part IV (Chapters 25 to 33, December 2026)

These chapters apply the theory: activation, targets, cyclotrons, measurement, radiation sources, shielding. Their faults were different from those of
the theory chapters.

**Physics and data**
- **Ask what a source leaves out, not only whether its number is right.** "One neutron per fluorine atom" is exact for the main reaction. The real
  target gives 1.4 to 3.9 times as many, because other reactions also make neutrons. The arithmetic was perfect and the picture was wrong.
- **Two errors in opposite directions do not make a bound.** If one factor is too high and another too low, call the result an estimate and give the range.
- **A factor may already be inside the number you take over.** In one workshop self-shielding was applied twice. For every value taken from another chapter, write down
  which effects it already contains, for which place, material and time.
- **An evaluated table can be older than a measurement.** When two sources differ by a factor of five, look for the reason before choosing one. Then teach the reason: it makes
  a good "deeper" box.
- **If an invented input decides the answer, look at how narrowly it decides.** One choice in an exercise hung on 0.1 percent after a data correction. Choose invented values that give a clear answer, and
  tell the reader when the answer changes.
- **A price or a rate holds for the next small step.** Test the sentence with a whole step before printing "each extra one is worth...".

**Teaching**
- **Look for the limits of a cut.** Shortening had removed small remarks with great value: "a correction is not an uncertainty", "why the other isotopes do no harm". Ask the expert reviewer for a list of
  knowledge that should come back, with one to three sentences for each. It is the most useful question in that review.
- **A main lesson must not become false when the reader skips the supplementary one.** Check every supplementary lesson for a sentence that corrects the main route.
- **A new method needs its drawing rules.** Linear programming was "explained", but nobody said how to draw a limit, which side is allowed, or how a corner is found.
- **Let the student reviewer do a workshop blind**, with only the task and the data table, before opening the answer. That finds missing rules, answers printed too early, and marks given
  for things that nobody asked.
- **Write the workshop last**, after every chapter it reads is final. All its input values had moved.

**Managing the work**
- **The coordinator recomputes three or four key numbers by hand for each chapter, by another route.** It takes minutes and settles most disagreements between reviewers.
- **When two reviewers give different numbers, neither goes in.** The writer's own calculation decides, with a test.
- **Settle the name of a quantity when it first appears, and record the losing names.** Then a search for the losing names is the consistency check of the Part.
- **At the end of a Part, run all its programs again and compare the output with what is stored.** Look at the logs first: a comparison after programs that never started also says "no differences".
- **The author's titles stay.** Ask before changing one, and go on working while the question is open.

### Lessons added after Part V (Chapters 32 to 35 and its workshop, December 2026)

**Numbers and physics**
- **Compare like with like, and name the basis on both sides.** The workshop counted all patients at the bedside but only 81 percent of them in the office. Its ratio was wrong and one conclusion reversed. For every ratio ask: same person, same time, same quantity, same number of cases?
- **A correction factor belongs to the model it was derived with.** A measured-to-calculated ratio of 1.5 contained a loss that the next chapter did not count. Without it the ratio was 1.28, and the result fell from above the limit to exactly on it. Open the definition before you carry a factor to another chapter.
- **Quantities with the same unit are not the same quantity.** Air kerma, effective dose, equivalent dose and a badge reading differ by tens of percent. Write the quantity beside every number, and use "showed" only for an instrument.
- **A published name may hide another definition.** A report printed the share of events under the letter that the book uses for the share of failures: a factor of two. Convert first, then use.
- **A result that lands on a limit does not decide.** Say so. It teaches more than a clear "above" or "below".
- **Give the condition of a finding in the finding.** "The bedside matters, not the wall" was true for one person and false for the next one.

**Language**
- **Judging words creep in.** "Good wall", "enough", "is missing two sheets" read as approval of a design. Write the number and the goal beside it.
- **An instruction in an exercise can be read as an instruction for work.** "Remove the measurement" had to become "assume that nobody holds the syringe while it is measured".
- **A Persian number word can be another word.** «نه» means nine and "not". Write a figure.
- **«عدد درست» means a correct number to most readers.** For an integer write «عدد صحیح».

**Teaching**
- **A method taught must work on the reader's own example.** The student reviewer invented a small system and the taught table method failed on it, because its last step was missing. Ask for this test in every review of a method.
- **State a hidden assumption, then use it.** One line that was missing in a fault tree changed the answer thirty times. It became the best example of the lesson.

**Managing the work**
- **Studios shrink most.** This one went from about 20 000 to 6 200 words when it followed one person and one wall through all tasks.
- **When a value moves, search by the value, not only by the name,** in later chapters that are still first draft, and keep the list of places in the status file.

- **Test that a figure has ink.** One of 1307 figures printed as white space: right file, right date, no error, and the writer had "looked at every page". A check that renders each figure and looks for dark pixels finds it in a minute.
- **Run every calculation until the event is over.** Two lessons drew false conclusions from runs that stopped after 2 or 3 seconds. Ask of every table: what happens if the program runs ten times longer?

### Lessons added after Part VI (Chapters 36 to 40 and its workshop, December 2026)

**Explanations**
- **Test the cause, not only the number.** Three puzzles in a row had the right numbers and named the wrong cause. Switch off one cause at a time in the program and see whether the effect goes away. Do this before the last page is written.
- **Check the sentence that carries the chapter against its own first example.** One chapter said "every stress comes from a strain that is prevented". It was false for water pressure, the first load it treated.
- **Do not add results of two models that exclude each other.** A stress for a wall that bends freely was added to one for a wall that cannot bend. Write the assumption about the supports beside every term of a sum.
- **A number that the reader was told to remember must return.** Otherwise the student uses it on the last page and gets the opposite answer.
- **Say what the model does not explain.** "Did your model predict it?" "No." This was the best line of its chapter.

**Uncertain numbers**
- **Give each spread its law.** An interval that assumes a distribution must say which. Then test it with artificial data whose true value is known: one "95 percent" interval contained the truth in 22 percent of the cases.
- **A parameter has no probability in this kind of statistics.** Write "95 percent of such intervals contain it", not "it lies there with 95 percent".
- **Add errors with a sign directly; combine only random ones in squares.** A delay always acts in the same direction.
- **Separate the result from the claim.** The calculation gives 23.6 days. The claim says "not before 22", because it must lie below every number that is known.
- **Leave support that is missing visibly empty.** A list of claims with three empty places tells more than a product of invented confidences.

**Frequencies and times**
- **Write the time window beside every probability.** A factor of 13 became 2 when the window grew from 2 to 12 hours. A figure called "any blackout" meant "still dark after 24 hours", more than a hundred times less often.
- **Keep per year, per demand and given an event apart.** Frequency times probability is a frequency. Frequency times frequency means nothing.
- **"In 475 years" can mean a span of time or a level.** Name the level: the 475-year acceleration.

**Honest words in safety chapters**
- **Look for reassurance.** "The water is still above the core" and "the problem has left the fuel" stood without any calculation behind them. Say what was not calculated, in full words.
- **A workshop finds what the chapters hide.** Two chapters, each correct, met in one task and turned a conclusion round. Correct the chapter too, not only the workshop.

**Managing the work**
- **Read the language again after the second round.** New text brings new faults: 40 to 50 real corrections in each chapter, some of them wrong statements.
- **Take the program that writes a table along with every correction of that table.** Then run it and compare: the output must be identical to the corrected text.
- **Before you worry about a strange process, look at its full command line.** It may belong to another project on the same computer. Leave it alone.

### Lessons added after Part VII (Chapters 41 to 44 and its workshop, December 2026)

**Choices and their reasons**
- **Do not call a rule of your own a discovery.** The layout search kept only plans that obeyed our zoning rule. That all of them then obeyed it proved nothing. Ask of each finding: could the calculation have said otherwise?
- **Remove the supposed cause and look again.** One neighbourhood of two buildings stood in every test of a weight. It fell to 25 percent of the cases when the trips through the public gate were removed. That test named the cause; the others only showed that the result was steady.
- **Write the size of the change beside "stands in every test".** Say "up to 50 percent, one input at a time". Without it, the sentence promises more than was tested.
- **Give the break-even value, not only the winner.** It lets the reader compare the needed change with the uncertainty of that input.
- **More repetitions do not improve invented weights.** Twenty thousand random draws describe the spread that we chose ourselves.

**Tables and sums**
- **Keep the condition in the row.** A finding that holds only for free land must say so in the table too, because readers copy rows, not paragraphs.
- **Check a table heading against its last row.** "On what does it depend?" was wrong for rows whose answer was "on nothing we tested".
- **List the numbers that disagree.** Two chapters gave different values for one thing. Sort each pair: another definition, another base, or still open.

**Managing the work**
- **A correction can bring back an old fault.** The second language reading found four false sentences in text that had been rewritten to remove false sentences.
- **When a chapter is rewritten, search for promises made to it.** Four earlier chapters announced a method that the new chapter no longer taught.

### Lessons added after Part VIII (Chapters 45 to 47 and its workshop, December 2026)

**Puzzles and their answers**
- **Test the answer against its own inputs.** Change every assumed number by 10, 25 and 50 percent at random and count how often the answer survives. Print the count next to the answer. One answer that sounded certain held in 69, 30 and 14 percent of the cases.
- **Count only the cases that fit the story.** If the story says that the laboratory was closed on Monday, cases in which it is open do not belong in the count.
- **Say first what is firm.** Often the main statement depends on the numbers, and a smaller one does not. "The test could not have shown it" survived every change; "both leaks were needed" did not.
- **A cause that you call too weak needs its own row in the table.** Readers cannot check "cooling alone was not enough" if only "cooling and the rest" was calculated.
- **Solve the puzzle from the opening alone.** One reviewer does this before reading on, and notes where they got stuck. This shows whether the puzzle is fair and whether a heading gives the answer away.

**Numbers on the page**
- **A table heading must not be a question that reads both ways.** "Does the laboratory stay?" with "yes" beside the failure was read as the opposite.
- **Keep the changing quantity changing.** A table of speed against pressure kept the air density of its first row. The exercise used the right density, and so the chapter contradicted itself.
- **When every input grows by the same factor, ask of each answer whether it grows too.** Some grow less, some do not change, and some start from zero, so that no ratio exists.
- **Too many numbers hide the thought.** Above about 40 numbers in 1000 words, let the student reviewer name the paragraphs where they got lost. Move those numbers into a small table or take them out.

**Persian**
- **Look for one word with several meanings in the same chapter.** «بار» was a unit of pressure, a load, "times" and "once". Give each meaning its own word: counts became «مرتبه».
- **Results of one example must sound like one example.** Without «در مثال ما» a result reads as a rule for a real workshop. In one chapter the language review marked 26 such sentences.

**Managing the work**
- **Replace text by its place in the original, not one correction after another.** The new text of one correction may contain the old text of the next.
- **Give workshops their own review.** They join results of several chapters, and faults that no single chapter shows appear there.

### Lessons added after Part IX (Chapters 48 to 56 and its workshop, December 2026)

**Findings**
- **Test the opening question before you write the opening.** Several planned puzzles had the wrong answer by our own numbers. A program of one page showed it in minutes. After the chapter was written, the same discovery would have cost days.
- **Longest is not worst.** The workshop found the longest gap in a power cut. Whether it does the most harm is another question, and the text says that it was not calculated.
- **Two lists of the same kind need two names.** The evening list and the full list of electrical loads were mixed in one sum. Name the list beside every number that comes from it.
- **Change all inputs together too.** One at a time, the finding never moved. Together it held in more than 99.9 percent of the cases with one valve shut, and in 83 to 98 percent with it open. The condition belongs in the finding.
- **A test that saw nothing has a limit.** "The needle did not move" means "less than 14 litres per minute". Write that limit next to the result.

**Workshops**
- **No task may give away the answer of an earlier one.** Read the tasks after the stop sign in order, and look for words that name an earlier result. This fault came back in the second round.
- **An idea box may not say more than its lesson.** The student reviewer trusted a box and then failed the test below it. Check each box against the table and the questions of its own lesson.

**Chapters that depend on each other**
- **When a value changes, list its readers at once.** A corrected neutron spectrum changed four later chapters. The status file names file, line, old value and new value.
- **Publish a value under one name, with its condition.** "Available 98 percent of the time" was right only without the waiting time before entry.

- **Build the volume, then read its log for one word: "Unable to resolve".** A reference to an anchor on an empty span (`[]{#sec-…}`) passes every check that only asks "does this label exist?" and still prints as `?@`. The checker must ask what kind of thing carries the label. Teach it on the day you find the case, and run it over the whole book: here it found four more.

### Lessons added after Part X (Chapters 57 to 61 and its workshop, December 2026)

**Findings**
- **State every condition everywhere the finding appears.** A finding usually stands in five places: the idea box, the summary, the answer to the puzzle, the last scene and the closing table. In the workshop the condition "no spare activity in the vial" was in three of them. Before you finish a chapter, copy the five sentences below one another and compare them word by word.
- **Ask who breaks the rule, not only which number.** Changing the inputs by up to 50 percent never changed the order of the stages. Changing one rule of the story (appointments that cannot move) did. Test rules as well as numbers.
- **A mean hides the bad day.** The loss at the mean waiting time is smaller than the mean loss over all waiting times. Calculate with the whole distribution, then average.
- **Print only the inputs that can change the answer.** A test with 729 cases had only 81 different ones. The larger number looked stronger and was not.
- **Give the percentage its base in the same sentence.** "22 percent" was a share of the delays, and the text had made it a share of the mornings.

**Compressed text**
- **After every round of shortening, read again for sentences with two meanings.** Cutting words made sentences false: "short by 220 of 250" when the patient received 220. Most of the errors found in second readings came from text that had just been shortened.
- **When a chapter must not grow, name what goes, line by line.** "At most ten percent longer" did not work; the text grew by 22 percent. A list of eight sentences that could go did work.

**Looking at pages**
- **Open every page of a workshop after the last text change.** All checks had passed, and still one page had two lines, one had a single box, and two figures filled a page each. A figure that takes more than half a page is put on a page of its own; lower it a little.

**The preface**
- **Write the preface last, and count every claim.** The old one promised "twelve fixed parts in every chapter" and "all programs printed". Neither was still true.
- **Test the reading paths with a program.** Read the prerequisites of every chapter and list those that a path leaves out. All four short paths failed this test.

### Lessons added after Part XI (Chapters 62 to 69 and its workshop, December 2026)

**Findings**
- **Write "from where to where" beside every number that leaves its chapter.** One chapter had said that its 486 days end with the installation. The number travelled on and the sentence did not. In the last workshop this became the finding itself.
- **Give every duration its kind of day.** 630 working days are 882 calendar days. The text had printed 630 alone.
- **Separate what must be true from what was found.** "Adding a stage moves the date" is arithmetic. Say so, and call only the size and the conditions a finding.
- **A mean over all cases is not a mean over the bad cases.** "Empty for 44 days on average" was the mean over all runs. A reader takes it for the mean of the early ones. Name the group in the sentence.
- **Look for the one case that breaks the finding.** Random tests changed the answer in 2 of 3000 sets. One combination chosen on purpose changed it at once. Report both.

**Tasks and tables**
- **Read each task as a cheat would.** "Which cost, if you add it, would be counted twice?" told the student that nothing was counted twice yet.
- **Read each table without the text around it.** A column headed "date" held shifts of a date. A cell saying "in 98 percent of the cases" read as if the change were needed.

**Pages**
- **A forced page break can leave one line alone.** This happened four times, always at the stop sign before a workshop's answers. List the pages with little text after every print. Join or shorten the last two paragraphs; do not remove the break.

**Managing the work**
- **Check the machine's free memory before you blame the program.** Two programs stopped with an error that came from another project's large calculation. Let long runs wait until enough memory is free, and never stop a process you did not start.
- **An open list grows stale too.** Half of the small corrections noted for "later" had already been made in other passes. Search first, then correct, then strike the note out.

### Lessons added after Part XII (Chapters 70 to 73, December 2026)

**Content**
- **Put the conditions into the answer box.** Readers copy the box, not the page before it. Chapter 70 teaches that a result needs its "if", and its own answer box had none. Write one sentence of conditions. Use the same words in the opening, the main idea, the last scene and the box.
- **Do not print the answer before the lesson that finds it.** The answer to the puzzle stood in a table and a figure ten pages too early. Search every page before the solving lesson for the final numbers.
- **"The same on both sides cancels" is two rules.** A common factor cancels in a ratio. A common amount cancels in a difference. Say which one you mean.
- **One example proves nothing about all mixtures.** Chapter 71 showed that one mix of weights fails, then claimed that every mix fails. Solve the general case, or claim less.
- **Say what decides the sign.** The key margin was one minute, and the measured spread of one input was wide enough to turn it around. That was the most useful sentence in the chapter.
- **Follow one per cent by hand before you give the formula.** The student could copy the sensitivity formula but could not use it on a new case until the lesson did this.

**Numbers that stand in several places**
- **Never say "all places".** The book said twelve copies of a number existed. A reader comparing the outputs line by line found three more. Write "at least".
- **Write down the result you expect before a rerun.** This found one copy that every search had missed. It finds only copies for which you wrote an expectation, so compare the full outputs as well.
- **When you test a changed input, include the chapters that produce it.** A test left out the chapter where the input was typed a second time, and so reported one affected section instead of three.

**Reviews and volumes**
- **When two reviewers correct the same sentence, choose one version.** The student and the editor both repaired one false answer, in two different ways. The rulings file must name the version to use, or the writer mixes them.
- **Check the volumes, not only the chapters.** Page breaks move once links to other volumes are printed. Closing boxes in three finished chapters left one line alone on a page.

### Lessons added while building the last volume

- **Look at the generated appendices as pages, not as files.** They passed every check
  (lint, epubcheck, "0 unresolved", "0 characters lost") while long register names were
  printed over the next column and a flux stood there as 167800000000000.0. TeX had said so
  in its log, as lines up to 332 pt too wide. Rule: read the widest "Overfull" lines of every
  volume; anything above about 20 pt is a page to look at.
- **Tables made by a program need a layout too:** column widths chosen for the content, names
  that may break after `_ . /`, powers of ten written as mathematics, small type, one
  left-to-right piece for a whole English source (cut into pieces, its words change places).
- **A break mark after an underscore turns the underscore into emphasis** in Markdown and the
  underscore disappears. Escape it (`&#95;`).
- **A reference into another volume must give the number, not only the chapter.** Without it,
  every answer in the answers appendix was headed "an exercise in Chapter 5, Volume 1".
  A small program counts the labels as Quarto does and the filter reads its table
  (`tools/gen_label_numbers.py`, `theme/volume-xref.lua`). Compare the table with the built
  PDFs before trusting it.
- **Do this before the volumes are built.** It changes every page break, so all volumes had
  to be built again.
- **A TeX macro that adds to `\pagegoal` must allow for an empty page**, where it is the largest
  number TeX knows; the sum stops the run with "Arithmetic overflow".

### Lessons from the final builds

- **Search the text of the finished EPUBs, not only the sources.** Their text is in reading order, so a short
  script finds doubled words, raw labels and stray punctuation in minutes. It found «فصل‌های فصل 20 و فصل 21»
  (now «فصل‌های 20 و 21»), about 150 times, after every other check had passed.
- **Two fresh references side by side need their own test.** A filter that is right for one reference can be wrong for a list.
- **A build script written for a small book may be wasteful for a large one.** Redraw only outdated figures.
- **Build volumes side by side in copies of the project.** Never run two renders in one folder.
- **Whole book, 8,000 pages: build website, EPUB and PDF each in its own copy, at the same time.** Here the website took under
  an hour, the EPUB three hours, the single PDF six and a half (seven typesetting passes). In one `quarto render` they run one after another.
  Put the results together in `_book/` only after comparing the copies with the main sources byte for byte.
- **The Windows app comes from the website edition** (`tools/build_app.py`, `docs/WINDOWS-APP.md`). It needs stable
  section labels, answer sections with a recognisable label ending, and Persian words for every interface label
  (`title-block-author-single`, `search-…` in `_quarto.yml`). Try it on a few pages before the whole site is ready.

## 12. What is still open

- **No real students have tested the text.** The student reviewer is an AI agent playing a role. It finds gaps and unexplained steps, but it cannot
  prove that people learn. Give two or three chapters to real readers early.
- **AI reviewers can share blind spots.** A human expert and a human Persian editor should read samples, above all where a wrong number matters.
- **The measures are not proof of learning.** They only show that known obstacles were removed.
- **Late chapters may need changes to the method.** All 73 chapters have now been rewritten; the lessons in section 11 show how the method changed on the way.
- **The author's reading is still the best test.** The two corrections that changed this project most, "hard to follow" and "the words are not
  exact", both came from the author reading pages, after every check had passed.
