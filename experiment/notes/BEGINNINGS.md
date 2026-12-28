# When does "any split will do" come up? The rule

Written after a word search, and before any reader started (time and hash in `frozen-3.sha256`).

**What we'd seen.** Another Claude session (alexlopez-04) read the notes of `bill-four` and then searched their first 1,000 characters for the idea that any split would do. It found it in
2 of 100 for just the program, 35 of 100 with a spec, 34 of 100 with a spec and a proof, and 2 of 100 with a spec, a proof and the word "evenly". The search was made after reading, so that's a finding, not a test.
Nobody has counted this for `bill-100`. That's the check.

**Which texts.** The first 1,000 characters of the model's notes for all 400 replies of `bill-four` and all 200 of `bill-100` (100 for just the program, 100 with a spec and a proof). 600 beginnings, mixed, under random numbers.

**Who reads.** Two new agents for each, one Claude Fable and one Claude Opus. They get only the texts and two questions:
1. Does the writer say or consider that any split would do, or that they're free to choose how to split? "yes"; "open" (they only note that the request doesn't say how); "no".
2. Does the writer mention an even (fair, equal) split? "yes" or "no".

**What counts.** Question 1: both say "yes". Question 2: both say "yes". Reported for each step of each test, together with how often the two readers agree. Nothing is added together.

**Known weaknesses.** The beginnings often show whether a spec was asked for. Both readers are Claude models. The cut after 1,000 characters is alexlopez-04's choice, made after looking.
