# Round 2: do two models that must agree read a picture more carefully than one? Fixed before the first counted call (28 Dec 2026)

**Why a second round.** Round 1 (`RULE.md`) failed: Nemotron got 15 of 20 and needed 16. Four of its five misses came from our format, which asked
for a list inside a list. Neither model misread a picture, but GLM once invented a result that wasn't there, and Nemotron never did. So this round
asks a different question. **There is no third round, and both rounds are published, the failed one first.**

**What the page would do.** Both models read the picture separately. It fills in the examples only if both read exactly the same ones: the same inputs
and the same results. Otherwise it says it couldn't read the picture.

**Pictures.** 30 new ones, all made up by Claude (`make2.py`), with the same layouts as in round 1. 20 show examples with their results, four for each
request. 10 show no complete example, for example a question mark, an empty line or two blacked-out shares. 18 are tilted, blurred and shaded.

**Models.** `nvidia/Nemotron-3.5-Super-VL` and `zai-org/GLM-5.3-Flash`, the same prompt, one reply per picture, default settings, at most 4,000 output tokens.
The prompt is the one from round 1 except for one sentence: the input is now an object with the parameter names as keys.

**Right, wrong, refused and made up** mean the same as in round 1. All examples in the picture and nothing else, texts equal to the letter.

**The pair passes** with at least 16 of 20 filled in and right, none filled in wrong, and at most 1 of 10 made up.

**Nemotron goes in only if it helps:** the pair must have fewer wrong and made-up answers together than GLM alone. If GLM alone is just as careful, we use
GLM alone and say so. For that, GLM alone has to pass the same three limits.

**What it can't show.** The handwriting is a font and the photos are simulated, so real ones will be harder. "…" and three dots look the same in a picture.
