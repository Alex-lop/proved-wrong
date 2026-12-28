# You have a function from an AI. Do 19 others for the same request show you its mistake?

Written on 28 December 2026 before any comparison was made. This is version 2: another Claude session read the first one (`v1/`) before any reader started, and its changes are in: the score over all 60, the random input, and two of the limits. The programs and their marks on MBPP's tests come from `experiment/mbpp` (commit 0ec5859) and were known: 1,893 programs for 100 tasks, 341 of them wrong, in 46 tasks. No new model wrote any program for this.

**Yours.** Each program is "yours" once, the others of its task are the comparison. **Wrong** means it fails at least one of MBPP's tests for the task, **right** means it passes all. Programs that crash on every input are left out on both sides, as in the tool: you'd notice those yourself. We say how many.

**Comparing.** Everything runs on the inputs the tool made for that task. For each input we take the most common answer of the others. It counts if at least two models gave it and at least half of the others did. A crash isn't an answer. If yours gives something else there, that's an alarm. We show the one input with the most others against yours, in a tie the first in the tool's list.

**Reading.** A new session of Claude Sonnet 5.6 gets the request, the parameters and the function, nothing else, and no tools, so it can't run code. It names one input where the function does the wrong thing and what should come out, or says "none" (`prompt.txt`). One session for each function.

**Who's right.** The task's own solution from MBPP, run on the input shown. It's a **real mistake** if that solution gives a result there and yours gives a different one. The same yardstick for both ways. Stricter, next to it: the answer shown as right (by the others, or by the reader) must also be what the solution gives.

**The comparison that decides.** 30 wrong programs from 30 tasks and 30 right ones from 30 tasks, drawn with a fixed seed: first the tasks, then one program in each. Both ways get the same 60.
- **Found:** wrong programs where the input shown is a real mistake, out of 30.
- **False alarm:** right programs where an input is named at all, out of 30. If the task's own solution differs from yours there too, we say so next to it, but it still counts.

- **Handled right:** a real mistake shown for a wrong program, or nothing named for a right one, out of 60.

It's worth building only if comparing finds more **and** handles more of the 60 right, with p below 0.05 in the exact McNemar test on the 60 pairs, **and** has no more false alarms than reading. Anything else: we don't build it.

**Next to it, without deciding anything**
- Comparing for all programs, as an average over tasks, because the programs of one task aren't independent.
- The same without programs from the model that wrote yours, because in real life yours comes from somewhere else.
- The lead's first suggestion: the first input in the list where yours differs from the most common answer of the others, with two models behind it and no minimum share.
- How many mistakes only one of the two ways found.
- **A random input:** for each of the 30 wrong programs, on what share of the tool's inputs it differs from the task's own solution. That's how often an input picked blindly would "find" the mistake. If comparing isn't clearly above that, it only tells you that something is wrong, not where.

**Failures.** A reply we can't read is asked for once more, then it counts as "none". An input that doesn't fit the parameters counts as an alarm, but not as a real mistake.

**What this can't show**
- Sonnet only reads here. In a coding tool it could run the function and write its own tests, so the real alternative is stronger than this one. If comparing wins, it's "better than reading", never "better than asking Claude".
- Right means it passes MBPP's tests, usually three. Some of the right ones may have a mistake, and then an alarm isn't false.
- MBPP is from 2021, so Sonnet may know these tasks. That helps reading.
- The programs come from smaller models. Mistakes in a function from a stronger one may be harder to find, both ways.
- MBPP's solutions are sometimes odd outside their own tests. Then "real mistake" means "differs from what this author did".
- Half of the 60 are wrong. In real life it's fewer, so there would be more false alarms for each mistake found.
- 60 is few: p below 0.05 needs at least 6 to 0 among the functions where only one way was right.
