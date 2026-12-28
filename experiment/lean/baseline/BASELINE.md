# Would plain random testing find the same wrong answers? The rule, written before counting (28 Dec 2026, 02:26, two edits by the lead at 02:27)

**Which Specs.** The first Spec of every board run (all models, all frozen functions) that was attacked at all. Nothing left out by hand.
If a Spec can't be tested by one of the methods below, it's listed as "couldn't run", with the reason, and never counted as "not found".

**What counts as found.** A valid input x and an answer y, where the compiled Spec accepts y, and y is neither the original program's answer nor
the rewrite's own answer. The same test as in our runner. Equal answers are thrown away and don't use up a try.

**The same number of tries.** N = the number of pairs our two free attacks had judged for that Spec when they stopped. Every method gets N
judged pairs, and at most 20 N generated ones. Time limit per Spec and method: 60 seconds.

| Method | Inputs x | Answers y |
|---|---|---|
| Ours, free | the function's own examples and generated inputs | small changes to the right answer, then every small answer |
| R1, random answers | the same inputs as ours, in turn | Plausible's generator for the type Out, its default sizes (0 up to 100) |
| R2, Plausible as people use it | Plausible's | `plausible` on "valid x → Spec x y → y = impl x", with N tests |
| R3, Plausible untouched | Plausible's | the same, with its default 100 tests |

Plausible is release v4.36.0 (commit 054b228c), unchanged. R1 to R3 run with seeds 1 to 5. A method's result is the number of Specs where it
found something, as an average over the seeds, with the lowest and the highest. R2 and R3 compare with the rewrite's answer only, because
the original isn't Lean. That can only help them.

**What we publish.** The four numbers and the table per Spec, whatever they say. Three separate counts, never added up: the blind 12, the picked
functions, and the DeepSeek-V4-Pro row on its own. The picked ones were chosen because an obvious Spec forgets something there. If random testing does as well, the README says so.
The model's attack isn't in this comparison: it runs only when the free attacks find nothing, and it costs money.

**What it can't show.** Claude wrote the input generators after reading each function, and "small changes" starts from the right answer. A random
tester has neither, and that is exactly our advantage here. So the comparison says "for these Specs" and nothing wider.
