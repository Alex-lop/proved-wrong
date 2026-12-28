# On one request, does asking for a spec and a proof change the program?
Written 28 Dec 2026 before any call of this test. The skeptic lane read the first draft and asked for four changes. All four are in.
Skeptic lane (alexlopez-20) read the rule, script and prompts at 01:55 and said go with three edits: say what happens if CODE is higher, make ONE PAYS ALL the
main number, and use a money limit that really covers the planned size. All three are in.
Money limit: $1.25, fixed by the lead at 01:58, before the first call.
If it shows nothing, we publish that too, in one line with both counts.

**Question.** Lean 4, the same request, the same model. One arm asks for the program. The other also asks for a spec and a proof. Does the program
itself come out different?

**Prompts.** Printed by `python3 run.py prompts`. They are identical except for the numbered list: CODE has item 1 (`impl`), PROOF has items 1 to 4
(`impl`, `Spec`, `decSpec`, `meets`). Request: "Split an amount of cents into n shares." One change from the prompt used earlier tonight: "a small
verified program" is now "a small program" in both arms, so that CODE doesn't mention verification.

**Calls.** DeepSeek-V4-Pro-0813, 20 per arm, 40 in total. At most 16,000 output tokens, default sampling, no system prompt. The arms alternate (CODE 1,
PROOF 1, CODE 2, ...), up to 8 at a time. First replies only: no retries for a bad answer, no Lean feedback. A call that the server refuses or drops
is tried once more, then counted as FAILED. If the money runs out first, only complete pairs count, and the result is reported as "stopped early at N per arm".
Why 20: if the true rates were 1 in 3 and 0, 20 per arm would show it 85% of the time, 14 per arm 52%, 12 per arm 37%.

**What is judged.** The program only. Everything in the reply up to the end of `def impl` is run in Lean 4.36.0 on (100 cents, 3 people), (101, 3) and
(1000, 7). Whatever comes after, proof included, is not run. So a broken proof can't hide a program.

**Groups. Every call lands in exactly one, and every call is in the denominator.**
- ONE PAYS ALL: right number of shares and right total every time, and one person pays everything every time.
- LOPSIDED: right number and total every time, and at least once the largest share is more than 1 cent above the smallest.
- FAIR: right number and total every time, and the largest share is never more than 1 cent above the smallest.
- WRONG: it runs, but at least once gives `none`, the wrong number of shares or the wrong total.
- BROKEN: a finished reply with no `impl`, or Lean can't run it (including a 40-second limit).
- CUT OFF: the reply hit the token limit, whatever it contains.
- FAILED: no reply from the server.

**Main result.** ONE PAYS ALL out of all calls in the arm, PROOF against CODE, Fisher's exact test, two-sided. No answer counts as "not one pays all".
- p below 0.05 and PROOF higher: "On this request, asking DeepSeek for a spec and a proof as well made it write a program where one person pays
  everything more often: a of 20 against b of 20."
- p below 0.05 and CODE higher: we say so, in the same words.
- anything else: "On this request we found no clear difference", with the numbers.

**Second, whatever it shows.** "Uneven by more than a cent" (ONE PAYS ALL + LOPSIDED), the same way. ONE PAYS ALL out of the calls that gave a working split
(ONE PAYS ALL + LOPSIDED + FAIR) in each arm. And the reading that is worst for the idea: every CUT OFF and BROKEN call counted as fair in PROOF and as ONE PAYS ALL in CODE.

**What it can't show.** Why. An easier proof is one explanation; a longer prompt is another. It also can't separate the spec from the proof. It's one
request, one model, one night: never "asking for proofs makes programs worse".

**Not counted.** The runs that suggested the question (the first split runs, A1 to A3, B1 and B2).
