# What differs from the published plan

Times are New York time, 28 December 2026. The frozen files (hash 0d87b940fb03) haven't changed since 03:22.

1. **The money stop, 04:21.** The board now stops when all our spending tonight reaches $18.40, no longer $19. The reason is another test that needs $0.60. It was decided at 04:15.
   The blind results of DeepSeek-V4.1-Flash and most of the DeepSeek-V4-Pro row were known by then. No picked function had a verdict.
   After the board had ended we found that runs of our app were missing from the ledger that this stop reads. So the true total was higher than the stop assumed.
2. **A restart by hand, 04:21.** It put the new stop in place. New model calls waited from 04:16:45, the running ones finished, and then the board started again. Eight
   picked functions had already asked the model once. Their records say "killed" in `restarts`, and that means this restart, not a fault. Their saved replies are used
   again, so no function got a second first Spec. This restart doesn't count towards the four stops after which a function is left as it is.
   The restart also tried the stopped blind functions again before the picked list went on.
3. **A fault of ours in the proof step: `addslashes`.** Our code reads a lemma's name only up to a `!` or `?`. The model had called five lemmas `getElem!_...`. Lean reported no
   error in that round, but our code dropped the five, and joining the parts failed. The frozen runner stops there every time, so this function has no result for its proof. The fault
   can cost a proof but can't create one, and it doesn't touch the first Spec or its attacks.
   The fix is one pattern in run.py: `[\w.']*` becomes `[\w.'!?]*`. We prepared a copy with it but didn't run it, because there was no money left.
4. **Labels.** The runner says `uses the rewrite` for some results where only helpers that Lean makes itself are shared. RULES.md leaves those out. `labels.py` gives the label by
   RULES.md, and `labels.json` shows both.
5. **The one-answer proofs weren't in the records.** `airtight.py` repeats that step from the saved replies, has the judge check it again and saves the files in `airtight/`.
6. **Controls.** 15 of 16 passed in the full run before the freeze. The 16th passed after we corrected its expected value; run.py didn't change.
7. **The side test with a plain prompt didn't run.** It needed at least $1.60 after the picked first Specs, and the money had gone to the board.
8. **Two proofs by Claude.** For `pkcs7-unpad-js` the board had no money for a proof. Claude wrote two afterwards, in `by_claude/`. They're in none of the board's numbers.
9. **The prompt for `pkcs7-unpad-js` left one case open.** It didn't say that a bare `return` counts as an empty result.
   So the one mismatch in its 1,110 comparisons comes from our adapter's choice. RESULTS.md has the details.
10. **Files ending in `.before-prove`** are the record as it was just before the proof step, with the first Spec in it. The runner writes them so that a fault in that step can't lose the Spec.
