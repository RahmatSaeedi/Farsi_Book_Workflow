# Readability standard: how a lesson of this book is built

Read this before writing a line, and again before reporting a chapter as finished.
It wins over every other file on how the text is written. It comes from a book of 73
chapters whose first draft was correct, passed every check, and was still hard to
learn from (docs/WORKFLOW.md, section 2). Replace the examples by examples from your
subject; keep the rules.

Model lessons: `chapters/02/_02-a-amplitude.qmd` (easy) and `_02-b-period.qmd`
(a derivation). Copy their spirit and markup, not their sentences or exact sequence.

## 1. The promise

A second-year student reads one lesson in one sitting, without turning to another
page. At the end they can **say the idea in one sentence, draw it, and use it on a
new case.** A sentence that serves none of these moves to the end of the chapter or
goes. (Change "second-year student" to your reader: `outline/decisions.md`.)

## 2. One lesson = one question = one idea = one picture

If the picture cannot be drawn, the idea is often wrong. The path below is the order in
which people learn. **It is a path, not a list of headings.** Small ideas skip steps.

1. **A way in.** Something real that ends in ONE question.
2. **A guess.** The reader commits before being told; the lesson comes back and settles it.
3. **See it.** The physical picture in plain words, with a figure and no symbols.
4. **One easy number.** A small case that can be done in the head.
5. **Build the relation.** First as a sentence, then in symbols; at most three new
   symbols before they are used.
6. **Read the equation.** What happens if this grows, or that goes to zero?
7. **Calculate together.** One worked case in displayed steps.
8. **See the pattern.** A chart or small table, and one sentence saying what to notice.
9. **Where it stops working,** and what takes over.
10. **Take away.** The idea in one sentence, then three self-test questions: one
    recall, one "why", one new situation. Their answers are in the chapter.
11. **A bridge** to the next lesson.

### Not a mould

A pilot that followed the path 22 times out of 22 lost its reader by lesson 10. So:

- Vary the way in: a decision, a surprising picture, a wrong answer that looks right, a
  piece of history, something to try at the desk. Never the same way twice in a row.
- A guess box only where intuition really splits: about half of the lessons.
- A warning box in at most one lesson in three. At most four boxes besides the self-test.
- **Close the decision.** The opening question gets a number and a choice, not only a
  method.
- No lesson adds a paragraph to reach a length. There is no minimum length anywhere.

### Derivations

Every equation is stated, explained and derived. A numerical example never stands in place
of its formula: the general relation comes with it, in the same lesson.

- **Say why the relation must have this form:** what it would mean if the term were added
  instead of multiplied, or missing. Name each assumption at the line where it enters.
- Where it can be had, show a second, independent road to the result (a limit, units, an
  energy balance). Give the cause, not only the definition.

- State the plan in one line. Then number the steps: one move per step, each with its
  reason, then a check. "Substitute and integrate", then the result, is not a derivation.
- A student with a pencil can reach every printed number from data printed in that
  lesson. If a program made the number, say so.
- Past about fifteen lines: keep the plan, the assumptions and the result in the lesson,
  put the full algebra in «اشتقاق‌های کلیدی» at the end, and name that section.
- The limit of validity stands beside the formula, not in a list at the end.

### Depth has its own places

- **Main route and supplementary lessons** («مسیر اصلی»، «درس تکمیلی»). A main lesson
  that uses a supplementary result repeats that result, and is not false without it.
- **«عمیق‌تر»** (callout-caution): the exact form, the graduate view. A reader who skips
  it loses nothing needed later.
- **«مرز دانش»** (callout-caution): one recent result, explained, only from a source that
  was opened. One good result beats five names.
- **«ریاضی لازم»** (callout-tip): short, with one tiny example.
- **«ایده اصلی»** is callout-important, warnings are callout-warning. The PDF colours the
  boxes by meaning (theme/preamble.tex).

## 3. Sentences

- One idea per sentence. About 12 words is typical, usually under 22, never over 40.
- **Short sentences need their logic.** Keep a cause, a condition or a contrast in ONE
  sentence with its consequence («چون»، «پس»، «ولی»، «اگر»). A condition lost in
  shortening can make a sentence false.
- One point per paragraph, at most about 90 words; the first sentence says the point.
- Active voice; speak to the reader («ببینید»، «حساب کنیم»). No «لازم به ذکر است».

## 4. The exact word (outranks every other rule of style)

An easy word had replaced the right word, and even the author misread the sentence:

> احتمال هر سرنوشت سهم قرص آن از کل است.

«قرص» (disc) stood for «سطح مقطع» (cross section) and «سرنوشت» (fate) for «نوع
برهم‌کنش». The correct sentence is longer and clearer:

> احتمال هر نوع برهم‌کنش برابر است با نسبت سطح مقطع آن برهم‌کنش به سطح مقطع کل.

**Easy means understood at once, in one way only.**

1. **After a term is introduced, use the term.** A comparison stays in the paragraph that
   makes it, is marked as one («مثل»، «گویی»، «فرض کنید») and ends with the term.
2. **Never a picture word** in a definition, a law, the reading of an equation, a key-idea
   box, a heading, a table, a caption, a question, an answer or a summary. Those
   sentences are read alone, later.
3. **State the relation in full.** Name both quantities and the operation: «برابر است با
   نسبت … به …»، «با … متناسب است».
4. **Use the verb of the science:** جذب می‌شود، پراکنده می‌شود. Not می‌خورد، می‌میرد.
5. **Avoid a word with a second meaning nearby.**
6. **No riddles.** A sentence has its verb. A pronoun has one possible owner.
7. **A heading names its subject** with the word a reader would look up.
8. **One word for one thing in the whole book,** and it is the glossary's word.
9. **The chapter teaches its vocabulary.** Each term with this chapter in the glossary's
   `first_chapter` appears once in bold with its English name, where its idea is built,
   and is used from there on.

**The test.** Take the sentence off the page and give it to a Persian teacher of the
subject who has not read the lesson. Do they understand it at once, in one way only, and
is it then true? If not, rewrite it.

### Traps

| Trap | Why it misleads | Write |
|---|---|---|
| «نه» for the number nine | also means "not" | «۹» |
| «عدد درست» for an integer | reads as "the correct number" | «عدد صحیح» |
| «خوب»، «کافی» as a verdict | reads as an approval | say which limit is met, and by how much |
| «در مثال ما» left out | an invented result reads as a fact | «در مثال ما …» |
| «چهار برابر کمتر» | not a defined operation | «یک‌چهارم» |
| «توان» for an exponent | also power and ability | «نما» |
| «سهم» without its whole | a share of what? | «سهم … از …» in the same clause |
| «بیشتر» before a noun | reads as "more" or "most" | «قوی‌تر»، «بخش بزرگ‌تر …» |
| «بار» for a ratio | counts events; also load and electric charge | «برابر»؛ for counts near a load «مرتبه» |
| «آبی» after a noun, for water | reads as "blue" | «پر از آب» |
| «پایدار» for constant | means stable | «ثابت»، «حالت پایا» |
| «ساعت» for a time scale | hour or clock | «مقیاس زمانی» |
| «نامعلوم» for uncertain | means unknown | «دارای عدم قطعیت» |
| «نسبت به …» opening a clause | reads as "compared with" | rebuild the sentence |
| a percentage alone | per cent of what? | name the quantity and the base |

`python tools/check_terms.py NN` finds the listed picture words, some traps, and terms
never taught. It knows only its lists: you still read every sentence.

## 5. Numbers

- **Prose carries meaning; displayed steps and tables carry arithmetic.** More than two
  numbers in a sentence belong in a display.
- Round in prose; full precision in worked steps and tables.
- Turn a number into something felt: a ratio, a time of day, a length.
- Delete a number that changes nothing the reader thinks or does.
- **The arithmetic is usually right; the sentence that says what it means is where the
  errors are.** Write that sentence while looking at the program's output.
- Say what a probability or a rate belongs to: per year, per demand, or given the event; and
  over which time.
- Beside every agreement, say what differs between the two routes. A check that cannot
  fail is not a check. Before naming a cause, change that input alone.

## 6. Pictures

- Geometry, curves, flows and timelines are always drawn.
- The text says in one sentence what to look at. The caption gives the conclusion, not
  the names of the axes.
- Read caption, figure and the text below it together: they often disagree.
- One drawing can return through a whole Part, with a different piece lit each time.

## 7. What leaves the lesson

| Leaves the lesson | Goes to |
|---|---|
| ledger ids, source tags, retrieval dates | «داده‌ها و منشأ عددها» |
| raw program output | a chart or small table; the program is named in «ابزارهای محاسباتی» |
| code | at most one short function, unless the code itself is the lesson |
| "agrees to five digits" | «وارسی», with what the check does NOT show |
| lists of aims, input tables before the first idea | cut, or the end of the chapter |
| chains of cross-references | recall the idea in half a sentence; about four links a lesson |

Moved, never deleted.

## 8. The chapter as a story

- One opening scene or puzzle carries the chapter. The last page answers it, **for the
  same quantity it asked about.** The deciding fact is met before the answer.
- Shape: one-page opening; map (one figure, at most 200 words); lessons; worked examples;
  consequences for the running project, if there is one; summary; exercises with
  answers; data and sources; tools and validation; references; scope.
- Worked examples fade: the first complete, the next leaves one step to the reader, the
  last gives only the plan and the answer. They use new numbers or a new situation.
- A Part ends with a **design studio**: a real decision, the data needed, tasks, checks,
  a model answer and a marking table. The model answer does every task using only the
  data the reader was given. Write it last, give it its own three reviews, and have
  the student do it without seeing the answers.
- People (`outline/story.md`) appear only where a person would really ask or decide.

## 9. Checks

`python tools/check_readability.py NN` measures sections 2, 3, 5 and 7. It shows where to
look. **A lesson that passes every number and bores the reader has failed.** Whether the
lesson teaches is decided by the three reviews (`outline/review-brief.md`) and by the
author, reading pages in print.
