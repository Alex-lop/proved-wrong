# You have a function from an AI. Do 19 others for the same request show you its mistake?

Written on 28 December 2026 before any comparison was made. The programs and their marks on MBPP's tests come from `experiment/mbpp` (commit 0ec5859) and were known: 1,893 programs for 100 tasks, 341 of them wrong, in 46 tasks. No new model wrote any program for this.

**Yours.** Each program is "yours" once, the others of its task are the comparison. **Wrong** means it fails at least one of MBPP's tests for the task, **right** means it passes all. Programs that crash on every input are left out on both sides, as in the tool: you'd notice those yourself. We say how many.

**Comparing.** Everything runs on the inputs the tool made for that task. For each input we take the most common answer of the others. It counts if at least two models gave it and at least half of the others did. A crash isn't an answer. If yours gives something else there, that's an alarm. We show the one input with the most others against yours, in a tie the first in the tool's list.

**Reading.** A new session of Claude Sonnet 5.6 gets the request, the parameters and the function, nothing else, and no tools, so it can't run code. It names one input where the function does the wrong thing and what should come out, or says "none" (`prompt.txt`). One session for each function.

**Who's right.** The task's own solution from MBPP, run on the input shown. It's a **real mistake** if that solution gives a result there and yours gives a different one. The same yardstick for both ways. Stricter, next to it: the answer shown as right (by the others, or by the reader) must also be what the solution gives.

**The comparison that decides.** 30 wrong programs from 30 tasks and 30 right ones from 30 tasks, drawn with a fixed seed: first the tasks, then one program in each. Both ways get the same 60.
- **Found:** wrong programs where the input shown is a real mistake, out of 30.
- **False alarm:** right programs where an input is named at all, out of 30. If the task's own solution differs from yours there too, we say so next to it, but it still counts.

It's worth building only if comparing finds more **and** the exact McNemar test on the 30 gives p below 0.05 **and** it has no more false alarms than reading. Anything else: we don't build it.

**Next to it, without deciding anything**
- Comparing for all programs, as an average over tasks, because the programs of one task aren't independent.
- The same without programs from the model that wrote yours, because in real life yours comes from somewhere else.
- The lead's first suggestion: the first input in the list where yours differs from the most common answer of the others, with two models behind it and no minimum share.
- How many mistakes only one of the two ways found.

**Failures.** A reply we can't read is asked for once more, then it counts as "none". An input that doesn't fit the parameters counts as an alarm, but not as a real mistake.

**What this can't show**
- MBPP is from 2021, so Sonnet may know these tasks. That helps reading.
- The programs come from smaller models. Mistakes in a function from a stronger one may be harder to find, both ways.
- MBPP's solutions are sometimes odd outside their own tests. Then "real mistake" means "differs from what this author did".
- Half of the 60 are wrong. In real life it's fewer, so there would be more false alarms for each mistake found.
- 30 is few: with p below 0.05, comparing has to find at least 6 more.
