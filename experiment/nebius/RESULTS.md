# What the board found

We gave two DeepSeek models the same 12 small functions to rewrite in Lean, all from locutus, a library that copies PHP's functions in JavaScript. For each one they also had to write a Spec, which says what a right answer is. We then looked for
different answers that the Spec would accept as well. **One of 20 Specs let one through.** We chose the 12 functions by a rule, before any result.
An AI judge (Claude Fable 5.2), who wasn't told which answer was the original's, called this one wrong: the documentation returns false only for an odd length or for invalid characters. No proof was accepted for this Spec.

| Written by | First Specs that worked | Let another answer through | Other answers tried |
|---|---|---|---|
| DeepSeek-V4.1-Flash | 10 of 12 | 0 | 13,064 |
| DeepSeek-V4-Pro | 10 of 12 | 1 (`hex2bin`) | 13,321 |

- **What stopped the others:** the money we set aside for one function ran out before a Spec worked. For Flash that was `nl2br` and `quoted_printable_encode`, for Pro `chunk_split` and `quoted_printable_encode`.
- **Without `bin2hex` and `hex2bin`** it's 8 of 10 and none with another answer, for both models. We used a task close to these two while building the tool.
- **The programs:** all 20 gave the same answer as the original on every input we tried, about 1,100 for each function.
- **Where the other answers came from:** all of them, here and in the picked list, came from two mechanical attacks: small changes to the right answer, and every small answer. We also asked each model
  for an answer that its own Spec wrongly accepts. All 33 times it said there was none. Two Specs didn't get that question: Pro's `hex2bin`, where a loophole was already found, and Flash's
  `quoted_printable_decode`, where the money for the function was used up.

## The one that got through: `hex2bin`
For an empty input, the original returns an empty string. The Spec also accepts `none`, the answer for invalid input. The model's comment says the answer must
be a list there, but its Lean code doesn't check it: a helper turns `none` into an empty list before comparing. The prompt had shown the model
this exact case: `[] gives {"some":[]}`.

## Proofs, for Flash only
Lean accepted a proof that the program meets its Spec for 4 of the 10: `ord`, `lcfirst`, `implode` and `quotemeta`. For the first three it also accepted a proof that
the Spec allows nothing except what the program returns. Those files are `airtight/DeepSeek-V4.1-Flash-1017/<name>/Airtight.lean`.
- **Money ran out during the proof:** `bin2hex`, `chr`, `chunk_split`, `hex2bin` and `quoted_printable_decode`.
- **Stopped on a fault of ours:** `addslashes`, see point 3 in [CHANGES.md](CHANGES.md).

## What this can't show
- 12 functions are few, and each model had one run per function. This says little about other code or other models, and it isn't a comparison of the two.
- "None" means that we found none. Only where one answer is left has Lean ruled out all others.
- **We can't say that our two attacks beat chance.** Plain random testing found the same one Spec, `hex2bin`, and no other. It ran on 30 of the 35 first Specs. For the other 5, all picked,
  it ran out of time. One find is too few to call them equal, too. The count is in [`../lean/baseline`](../lean/baseline).
- That a program matches the original is tested, not proved. We asked Pro for no proofs.

## The functions we picked, for Flash only
We picked 32 more by hand, in a fixed order. **The money ended after 16 of 32:** 15 first Specs, and none let another answer through (59,508 tried). `common-folder`
reached its limit. Three more had been started and were cut off: `redirect-is-subdomain`, `cookie-default-path` and `strip-indent`. No proof was tried. The stop was lowered from $19 to $18.40 before any of them had a result. These don't count towards the table above.

## It happened to us, too: `pkcs7-unpad-js`
One picked program differs from the original as we count it, on 1 of 1,110 inputs. For sixteen bytes of 16 the original ends in a bare `return`. Our adapter counts that as an empty result, but
we never told the model. The prompt said: "If the original gives no answer, `impl` returns `none`." The model's program and Spec do exactly that. **That's a fair reading, and the gap is ours.**
- **The proofs hold anyway:** Claude later proved in Lean that the program meets this Spec and that the Spec allows nothing else. They can't show that we meant something different.
- **Nowhere else:** we read the adapters of all 44 functions. Six more turn some result of the original into `none`. For the five that had their turn, the prompt showed the model
  such a case, and every program matched on every input. The sixth, `page-buttons`, wasn't reached.

## Check it yourself, without a key
You need Docker and Python. In `experiment/`:
```
docker build -t airtight-lean:4.36.0 lean/tool
python3 nebius/recheck.py DeepSeek-V4.1-Flash-1017/ord DeepSeek-V4-Pro-0813/hex2bin
docker build -t lab-lean:4.36.0 nebius/image
python3 nebius/by_claude/pkcs7-unpad-js/check.py
```
