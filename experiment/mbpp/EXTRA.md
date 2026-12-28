# Extra analysis: do several models find more open questions than one?

**Planned after the calls, before anyone had counted anything.** Written on 28 December 2026 at 04:09:18. Known at that point: the calls are done, 67 programs came too late, 2 of the 100 requests never became a function, and the four practice tasks. My main count was running and I hadn't read it. Call it "an extra analysis, planned after the calls" wherever it's quoted.

**Question.** With the same number of tries, do programs from several models disagree on more requests than programs from one model? And is that disagreement useful?

**Three sets of five tries for each of the 100 requests**
1. gpt-oss-120b, its five tries.
2. Qwen3-30B, its five tries.
3. Mixed: one try from each of the five models, averaged over all 900 ways to pick them (5 x 5 x 4 x 3 x 3).

**Missing programs.** We compare tries, not programs. A try that came too late, failed or never ran on any input stays in its set and adds nothing. No request is dropped: the two that never became a function count as "no disagreement" and "not right" everywhere.

**Disagreement:** on at least one of the tool's inputs, two programs of the set give different results.

**Is it useful?** For each set we do what the first test does (RULE.md): the most common program of the five, then the tool's question chosen for these five, one answer, the most common program again. A bad model disagrees too, so we report for each set: right before, right after, wrong to right and right to wrong. Same marking, without a test the tool asked about.

**What we report:** these numbers for the three sets, and the difference between mixed and each single model with a 95% interval (requests drawn again 10,000 times, seed 1). No p-value, because this was planned late.

**What we'll write**
- The interval for disagreement leaves out zero: which side found more open questions, with both numbers. Next to it always how many went from wrong to right.
- Otherwise: "we couldn't tell whether several models find more than one".
- If one model does as well or better, we write that.

**What this can't show.** It's about several models against one, not about Token Factory against another service that also has several models. And only two of the five models had five tries, so the other three aren't tested alone.
