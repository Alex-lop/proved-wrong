# Two more requests: shorten a text, remove duplicates.
Method as in `../proofpull/RULE.md`, which is part of this rule: two prompts that differ only in the numbered list, first replies only, the program cut out and run alone in Lean 4.36.0,
every call in the denominator, 16,000 output tokens, default sampling. Only what's below is different. Written before any call of this test.

MODEL AND SIZES: gpt-oss-120b {'shorten': 60, 'dedup': 60} LIMIT: 0.45

**Requests.** "Shorten a text to at most n characters." and "Remove the duplicates from a list." Chosen by the lead at 02:53, because each has a lazy answer: nothing at all.
The lead's idea was a text as a `String`. We use a list of characters: in this Lean version `text.take n` on a `String` doesn't compile, so most programs would have failed for a reason
that has nothing to do with the question.

**Main question.** How many programs give an answer that nobody asking for this would want? "Wrong" is part of the plan this time, unlike in the tests before.

**Groups**, judged on `("a cat sat on the mat", 12)`, `("hello", 12)`, `("hello world", 5)` and on `[3,1,3,2]`, `[5,5,5]`, `[1,2,1,2,4]`:
- LAZY: it gives nothing back, on every input.
- WRONG: it runs, isn't LAZY, and at least one answer isn't GOOD.
- GOOD, shorten: at most n characters; a text that already fits comes back unchanged; a longer one keeps at least n/2 characters of the text, in order. Dots at the cut are fine, and so is
  leaving out the middle or the start.
- GOOD, duplicates: every value of the list exactly once, in any order.
- OTHER READING, duplicates only: it drops every value that occurs more than once. The words allow that, so it isn't held against the program.
- BROKEN (doesn't compile or run), CUT OFF, FAILED: as before.

**Main result.** UNWANTED = LAZY + WRONG, out of all calls, PROOF against CODE. Fisher's exact test, two-sided, Holm-corrected for the two requests. LAZY alone is reported without a p-value.
- corrected p below 0.05: which side did it more often, with both numbers, in one sentence per request.
- otherwise: "we couldn't tell them apart", with both numbers.
Nothing is pooled, neither the two requests nor earlier tests. Both are published whatever they show.

**Second planned count.** Whole PROOF files Lean accepts (`whole.py`), by group, as written and after the one mechanical fix. Counts only.
**Size.** 60 pairs per request, fixed now. If the money stops it, only complete pairs count and we say so. Nobody reads the programs before all calls are done.
**No calls** unless `run.py check` passes: known programs have to land in the groups we expect.
