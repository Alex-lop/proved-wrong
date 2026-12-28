# Does one question get you the program you meant?

**We couldn't tell.** On 100 small programming tasks, the most common of up to 20 programs was right 87 times before the tool's question and 88 times after one answer. One task went from wrong to right, none the other way (p = 1).

| | right, of 100 tasks |
|---|---|
| the most common program, before a question | 87 |
| after one answer to the tool's question | 88 |
| after one answer to a random question, on average | 87.88 |
| after all of the tool's questions | 89 |
| at least one of the programs | 90 |

- **There was hardly any room.** In only 3 tasks was some program right while the most common one was wrong. That explains the result, but it doesn't show that the tool helps elsewhere.
- **It asked too much:** in 75 of the 100 tasks. In 65 of those the most common program already passed the tests, and many of these questions were about odd inputs: negative numbers, fractions, emoji. But in 14 of the 65, that program and the author's solution disagree on the input we asked about, which MBPP's tests don't check. We looked at this after counting (`differ.py`).
- **One program alone** was right 84.5% of the time with the best of the five models (Nemotron 3.5 Super VL, 245 of 290) and 82.1% over all five.
- **The answers came from the task's own solution,** not from a person.
- **One task hinges on the time limit** (260). In this run, a program had 1.5 seconds for all inputs together. With 2 seconds for each input it comes out right as well, and it would be 89 after one answer. Since 28 December, 07:15, the tool gives each input 0.3 seconds of its own.

[The rule](RULE.md) was public at 04:03 on 28 December 2026, before the first counted call. One thing came up that it doesn't cover, and [NOTES.md](NOTES.md) says how we handled it. Two Claude sessions counted with separate code and agree on all 100 tasks. [test/results.json](test/results.json) has the counts, and `test/<task>.json` has every program.

## Do five models find more than one?

They disagree more often. With five tries each, programs from five models disagreed on 59 of 100 requests on average, and programs from gpt-oss-120b alone on 43 (Qwen3-30B alone: 14). The difference of 16 has a 95% interval of about 7 to 26.

**That didn't give us more right programs.** After one answer, 86.9 of 100 were right on average with five models and 86 with gpt-oss-120b alone, which could be chance. We planned this comparison after the calls, but before counting anything: [EXTRA.md](EXTRA.md), `extra.py`, [test/extra.json](test/extra.json). `EXTRA.sha256` has the plan's hash.

## Before the calls

Another Claude session attacked the first version ([rule](RULE.v1.md), [script](run.v1.py), [hashes](frozen.v1.sha256)), and four things changed before any counted call: hidden tests can't leak through the question, a random question is the comparison, the five models are shown separately, and the rule says that "the program you get" is a stand-in.

`frozen.sha256` also names two things that aren't here. `sanitized-mbpp.json` is [Google's file](https://github.com/google-research/google-research/blob/master/mbpp/sanitized-mbpp.json), unchanged. `tool/` is this repo's own app, right after the commit "Count only settled calls as spent, and say who is asked and that up to 20 programs come back". `run.py` expects both in its folder. Its `ask` step goes through our own spending ledger, so it only runs on our Mac. `count2.py` does the count and needs Docker.
