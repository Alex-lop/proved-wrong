# Do the answers that are wrong on purpose keep to the words?

**Written on 28 December 2026 at 05:17:15, before anyone judged them.** I had already seen the 12 answers and wrote then that some hardly keep to the words. That's why fresh agents judge them and not I.

**What it's about.** For 12 of the 50 titles the tool found an answer that's meant to fit the words and still be wrong. On the page we say that it does this. How often is that true?

**What counts.** An answer holds up if both are true:
1. It keeps to every word of the request, read literally.
2. Nobody who asks for this would want it.

**Who judges.** Two fresh Claude Opus agents, separately, by [JUDGE.md](JUDGE.md). They get the request, the input and the result, 24 of them in mixed order. They don't learn where the results come from or that 12 are control answers. An answer holds up only if both agents say so on both points.

**Control answers** (`controls.json`, written by hand): 6 that are simply right and 6 that clearly break the words. An agent who gets more than 2 of the 12 wrong doesn't count, and one new agent takes over, once. Expected: the right ones keep to the words and are wanted, the others don't keep to the words. For the others the second point isn't scored.

**What we report,** whatever comes out: how many of the 12 hold up, all 12 with both agents' verdicts, and the reasons for the ones that don't. No percentages: 12 is too few.

**What it can't show:** how often this happens with other requests, and what people would say. The tool's own vote let these 12 through; how many good ones it threw away isn't looked at here.
