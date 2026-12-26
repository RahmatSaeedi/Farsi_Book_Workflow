# Chapter 2 (model chapter): plan

A filled example of `templates/plans/chapter-plan.md`.

## The chapter in four lines
- Opening puzzle, and the ONE quantity it asks about: how long must Mina wait, from
  release to reading? (time until the amplitude is 1 mm)
- The fact that decides it: the ratio of two amplitudes is constant (lesson a).
- The answer on the last page: 64 oscillations, about one minute; 13 s with the vane. The
  vane stays.
- What later chapters need: `amplitude_ratio_per_oscillation`, `period_damped`.

## Lessons

| Lesson | The one question | The one idea (one sentence) | Natural wrong guess | Picture | Terms taught |
|---|---|---|---|---|---|
| a-amplitude | After how many oscillations can the balance be read? | Under viscous damping each oscillation multiplies the amplitude by one constant number. | the same loss each time: zero after 20 | peaks for two kinds of drag | amplitude, damping, viscous damping, damping coefficient, logarithmic decrement, dry friction |
| b-period | Does damping slow the oscillation? | The relative increase of the period goes with the square of the decrement. | a large effect, because the amplitude almost vanishes | increase of the period, log scales | period, natural angular frequency, critical damping |

The ways in: a: a waiting queue (decision). b: two instruments released together.

## Programs, and the second route that could disagree with them
`companion/ch02/damping.py`. Second route: stepping Newton's law, no exponential and no
constant ratio. It shares the assumption that the drag goes with the speed; the chapter
says so. The test with dry friction shows that the law can fail.

## Symbols
$x$ displacement from rest; $A_n$ amplitude after $n$ oscillations; $r$ ratio of two
amplitudes; $\delta=\ln(1/r)$; $\gamma=c/2m$; $T$, $T_0$ periods; $F$ friction force.
