# Is it the spec or the proof, and does saying "evenly" help?
Same request, token limit, inputs, groups and judging as `../proofpull/RULE.md`, which is part of this rule. Only what's below is different. Written before any call of this test.

MODELS AND SIZES: {'openai/gpt-oss-120b': 100} LIMIT: 1.0

**Four arms,** one call each per round, all fresh, all prompts in `prompts.txt`:
- CODE: the program only, as before.
- SPEC: program, spec and a computable check of the spec. The PROOF prompt without its line 4, the theorem.
- PROOF: as before.
- EVENLY: the PROOF prompt with one extra word, "Split an amount of cents evenly into n shares."

**Main result.** ONE PAYS ALL out of all calls. Three comparisons, Fisher's exact test, two-sided, Holm-corrected for three: PROOF v SPEC, PROOF v EVENLY, SPEC v CODE.
PROOF's own number is also a new look at the earlier result, reported without a p-value. Nothing is pooled with other tests.

**What we may say, for each comparison**
- corrected p below 0.05: which arm did it more often, with both numbers.
- otherwise: "we couldn't tell them apart", with both numbers. Never "they are the same", and never "the proof isn't the reason": with 100 per arm we would miss a rate half as high about 3 times in 4.

**Second planned count:** whole files Lean accepts in PROOF and EVENLY, by group, as written and after the one mechanical fix. Counts only.
**Size.** 100 per arm, fixed now. If the money stops it, only complete rounds count and we say so. Published whatever it shows. Nobody reads the programs before all calls are done.
**What it can't show.** Anything about other requests, other models or longer prompts. SPEC's prompt is also one line shorter than PROOF's.
