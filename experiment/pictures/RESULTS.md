# Can a model read the result you meant from a picture? Two tests, 28 December 2026

In a first test Nemotron got 15 of 20 pictures right and missed our limit of 16, four times because of our own reply format. In a second test with 30 new
pictures, two models that had to agree got 19 of 20 examples right and none wrong. For 1 of the 10 pictures without a complete example, they made one up. The
handwriting was a font and the photos were simulated, so real ones will be harder.

**First test, failed** (`RULE.md`, `count-*.json`). 20 pictures with an example in them. A model passed with at least 16 right and at most 2 wrong.

| | Right | Wrong | No usable answer | Made up a result (5 more pictures that show none) |
|---|---|---|---|---|
| Nemotron 3.5 Super VL | **15** | 0 | 5 | 0 |
| GLM-5.3-Flash | 18 | 0 | 2 | 1 |

Nemotron missed the limit by one. Four of its five misses came from our reply format, which asked for a list inside a list. In the fifth it ran out
of output tokens. We didn't rescore anything.

**Second test, passed** (`RULE2.md`, `count2.json`). 30 new pictures, a simpler format, and a different question: is it safer to fill something in only
if both models read the same? The limits: at least 16 of 20 right, none wrong, at most 1 of 10 made up, and fewer bad answers than GLM alone.

| | Right (of 20) | Wrong | Nothing filled in | Made up a result (of 10 that show none) |
|---|---|---|---|---|
| **Both must agree** | **19** | 0 | 1 | 1 |
| GLM-5.3-Flash alone | 19 | 1 | 0 | 2 |
| Nemotron 3.5 Super VL alone | 20 | 0 | 0 | 1 |

When we ran these tests, the app didn't read pictures yet. Now it uses both models. This test doesn't show that two models read better than Nemotron alone.

**What this can't show.** All pictures are made up by Claude. The handwriting is a font and the photos are simulated, so real ones will be harder. 20 and 30
pictures are few. "…" and three dots look the same in a picture, and we didn't test that.

Each rule was fixed with hashes (`RULE.sha256`, `RULE2.sha256`) before its first counted call. There was one reply per picture and model, and no third test. All
replies are in `replies/`. Both tests cost $0.07 together. To count again without a key or any cost, in this folder:
`PYTHONPATH=../nebius python3 read2.py count`, and `python3 read.py count nvidia/Nemotron-3.5-Super-VL` for the first test.

## After the tests: two pictures through the finished page

These two runs count towards nothing above. We didn't keep the replies, because the app doesn't. All 8 calls together cost $0.005.

- **Two models can agree and still be wrong.** One of our own test pictures says "Given: Omar N." and has no middle name. This time the function also
  gave back a middle name, and both models wrote "Omar", "N.", "Haddad". They fitted the result to the function instead of reading it. In the
  tests every picture matched its function, so they couldn't show this. A second try with the same picture filled in nothing, because the two differed.
  That's why the page now shows your picture next to what was read, and nothing counts before you confirm it.
- **A real screenshot,** `after/badges-screenshot.jpg`, of a table we made up, for a request that isn't in the tests ("get the initials of a name").
  Both rows were read correctly, twice, in under 4 seconds. The other columns were left out.
