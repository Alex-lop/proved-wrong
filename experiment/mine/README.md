# You have a function from an AI. Do 19 others for the same request show you its mistake?
**No better that we could tell than Claude Sonnet 5.6 just reading it, so we didn't build it.** The functions come from smaller open models: 30 wrong and 30 right ones from [our MBPP test](../mbpp). We compared each with the up to 19 other programs for its request, and a new Sonnet session read each one without running it.

| | Mistakes found, of 30 | False alarms, of 30 | Handled right, of 60 |
|---|---|---|---|
| Comparing | 25 | 9 | 46 |
| Reading | 24 | 8 | 46 |

- Each way was right 7 times where the other wasn't (exact McNemar test, p = 1). With 60 functions we could only have seen a big difference.
- An input picked blindly from the tool's list would have found about 21 of the 30. Most of these mistakes are easy to hit.
- Some false alarms aren't quite false: in 3 of the 9 for comparing and 5 of the 8 for reading, the task's own solution also gives something else than the function.
- Over all 1,840 programs that gave an answer in our runner, as an average over tasks, comparing finds 78% of the mistakes and raises an alarm on 26% of the right programs. 53 are left out. 26 of them do answer on some inputs, but our runner loses that when a program runs too long. Counted in, comparing gets 24 found and 45 handled right, and the conclusion stays the same.

**What this can't show**
- Sonnet only read here. An agent that can run the function would probably do better.
- MBPP is from 2021, so Sonnet may know these tasks. Mistakes in a function from a stronger model may be harder to find, both ways.
- Half of the 60 are wrong. In real life it's fewer, so there would be more false alarms for each mistake found.

**The rule** ([RULE.md](RULE.md)) was fixed before any comparison. It changed once, after a review by another Claude session and before the first reader: [v1](v1) is the first version, `frozen.sha256` has the hashes of the final one.

**Count again:** `PYTHONPATH=../.. python3 mine.py count` in this folder. It runs programs an AI wrote, in Docker without network. [results.json](results.json) has the counts and all 60 cases, [readers](readers) every prompt and reply, `runs.json` every program's result on every input.
