# The same test on gpt-oss-120b, large enough to settle it
Written 28 Dec 2026, before any call of this test. Same request, prompts, token limit, groups, inputs, main result and second results as `../proofpull/RULE.md`, which is part
of this rule. Only what's below is different.

MODELS AND SIZES: {'openai/gpt-oss-120b': 100} LIMIT: 0.5

**Why.** In the 18 pairs before this (`../proofpull2/`), one person paid everything in 4 of 18 proof replies and 0 of 18 program-only replies, by hand count. That's too few to call.
Those 18 pairs are the reason for this test, so they aren't part of it. Nothing is pooled with any other test.

**Size.** 100 pairs, fixed now by the lead. If the true rate is 22% against about 0, this size shows it almost always; if it's 15%, usually. The $0.50 is a limit, not a target.
If the money stops it, only complete pairs count and we say so. Nobody looks at the programs before all calls are done.

**What we publish, either way.** ONE PAYS ALL out of all calls, PROOF against CODE, Fisher's exact test, two-sided.
- p below 0.05 and PROOF higher: "On this request, asking gpt-oss-120b for a spec and a proof as well made it write a program where one person pays everything more often: a of 100 against b of 100."
- p below 0.05 and CODE higher: we say so, in the same words.
- anything else: "On this request we found no clear difference", with the numbers.
It stands beside the earlier rows (DeepSeek-V4-Pro, the first 18 pairs of gpt-oss-120b, DeepSeek-V4.1-Flash, and Nemotron, started by mistake), never instead of them.

**Second planned count: whole files** (`whole.py`, same file as in `../proofpull2/`), by group, as written and after the one mechanical fix. Counts only, no p-value.

**What it can't show.** Why. And nothing about other requests or other models.
