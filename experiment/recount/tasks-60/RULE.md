# The same question on a second request: tasks between workers
Written 28 Dec 2026, before any call of this test. Same method as `../proofpull/RULE.md`, which is part of this rule: two prompts that differ only in the numbered list, first replies
only, the program cut out and run alone in Lean 4.36.0, every call in the denominator, 16,000 output tokens, default sampling. Only what's below is different.

MODELS AND SIZES: {'openai/gpt-oss-120b': 60} LIMIT: 0.3

**Why.** Every test so far used one request, a bill. Four readers asked whether it holds for another one. The lead chose this one before any call, because it has a lazy answer too:
give every task to one worker. As with the bill, the request doesn't say "evenly".

**Request.** "Split a list of tasks between n workers." In: a list of strings and n. Out: `none` when n is 0, otherwise one list per worker. Both prompts are in `prompts.txt`.

**What is judged.** The program only, on 7 tasks and 3 workers, 8 and 3, 10 and 4. All tasks in an input are different.

**Groups.** The script keeps the names of the bill test; here they mean:
- ONE PAYS ALL = **one worker gets everything**: n lists, every task given out exactly once, and one worker has all of them, on every input.
- LOPSIDED: n lists, every task exactly once, and at least once the longest list has over 1 task more than the shortest.
- FAIR: n lists, every task exactly once, and never more than 1 task apart.
- WRONG: it runs, but at least once gives `none`, the wrong number of lists, or a task missing or repeated.
- BROKEN, CUT OFF, FAILED: as in the bill test.

**Main result.** One worker gets everything, out of all calls, PROOF against CODE, Fisher's exact test, two-sided.
- p below 0.05 and PROOF higher: "On a second request, splitting tasks between workers, asking gpt-oss-120b for a spec and a proof as well made it write a program where one worker
  gets everything more often: a of 60 against b of 60."
- p below 0.05 and CODE higher: we say so, in the same words.
- anything else: "On a second request we found no clear difference", with the numbers.
Second results: as in the bill test, and whole files (`whole.py`), counts only.

**Size.** 60 pairs, fixed now by the lead. If the money stops it, only complete pairs count and we say so. Published whatever it shows, in its own row, never pooled.
**No calls are made** unless `run.py check` passes first: ten known programs have to land in the groups we expect.
