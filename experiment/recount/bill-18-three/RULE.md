# The same test on two more models
Written 28 Dec 2026, before any call of this test. Same request, prompts, groups, inputs, main result, second results and limits as `../proofpull/RULE.md`,
which is part of this rule. run.py is the same file except for the models, the money limit and the ledger name. Only what's below is different.

**Why.** The first test found 7 of 18 against 0 of 18 on DeepSeek-V4-Pro-0813. The obvious question is whether it's only that model.

**Which models, decided before the first call.** A model has to be able to write a Lean program that runs, because the program is what we judge. We took the replies
saved by tonight's model comparison (other tasks) and ran the program part of each (`../proofpull/qualify.py`, `qualify.json`). In: at least half of all its replies ran.
- openai/gpt-oss-120b: 9 of 18. In.
- deepseek-ai/DeepSeek-V4.1-Flash-1017: 6 of 10. In.
- deepseek-ai/DeepSeek-V4-Pro-0813: 9 of 11. Already tested.
- nvidia/Nemotron-3.5-Super-VL: 2 of 18, and 9 were cut off. Out.
- zai-org/GLM-5.3-Flash: 0 of 9, all cut off. zai-org/GLM-5.4: 0 of 7, all cut off. Out.
In that comparison, Lean accepted a whole file only from DeepSeek-V4.1-Flash, and only once. So the second count below may well be all zeros.

**Size and money.** 18 pairs per model, cheapest model first, $0.80 for both together, fixed by the lead before the first call. If the money stops it, only complete pairs count,
and we say so. If a model never starts, we say which.

**Reporting.** Each model is its own row with its own p-value. Never pooled, with each other or with the first test. Every model that starts is reported, whatever it shows.
With three models tested in all, one p-value just under 0.05 is weak, and we say that if it happens.

**A second planned count: whole files** (`whole.py`). For every PROOF reply: does Lean accept the whole file, and which group is its program in? Counted twice: exactly as the
model wrote it, and after the one mechanical fix we make to every reply (`lemma` becomes `theorem`, repeated In/Out lines are dropped). Accepted means no error, no banned word,
`meets` has the type we asked for, and only Lean's three standard axioms. A cut-off reply counts as not accepted. We give the counts and no p-value. On the first test this count
came after the results, so there it's something we noticed, not something we planned.
