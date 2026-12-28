# The rules, fixed before the first result

We chose the functions, prompts, attacks and labels before the first run on any of the 44 functions that count, and pushed their hashes first (`FREEZE.sha256`).
Every result names the freeze it ran under. If a frozen file changes, everything runs again and both sets stay here.

## The functions
| Set | How it was chosen | What it can show |
|---|---|---|
| **Blind, 12** | We named npm `locutus` 3.0.36 (PHP's string functions in JavaScript) before opening it. Then the first 12 files in alphabetical order that passed a mechanical filter: pure, with code of its own (not just a call to another function), no floats, types we can express, under 40 lines of code. Skipped files are listed with the reason. | How often it happened in these 12 |
| **Picked, 32** | Open-source JavaScript that we chose because the obvious spec forgets something. | Examples. Never a rate |
| **Worked example, 1** | `distribute` from currency.js. We had tried bill splitting many times before, so it's in no total. | How it works |

The two sets are never added together. Nothing is dropped after we've seen its result.

The order is fixed. We stop when the money for it runs out or at 06:50 New York time on 28 December 2026, whichever comes first. After that no function
starts a new step. A step that is already running may finish. What didn't start or didn't finish is reported as that, and a blind function always stays in the 12.
1. The blind 12, written by DeepSeek-V4.1-Flash on Nebius Token Factory: first specs and attacks, then proofs.
2. First specs and attacks for the blind 12 once more, written by a stronger model, DeepSeek-V4-Pro. Its own row, never added to the first.
3. The picked list in its fixed order, by DeepSeek-V4.1-Flash: first specs and attacks.
4. Repairs for the blind 12 from step 1.
5. Proofs for the picked list, in the same order.
6. Repairs for the picked list, in the same order.

We expect the money to end somewhere in this list. For the picked functions we say how far each step got.

Each function has a spending limit per step: $0.10 for the spec, $0.10 for the proof, $0.20 for repairs, and $0.20 for the stronger model's spec,
because its calls cost more. One that reaches it is reported as that. No new call starts once the limit is reached, but a call that's already running
can go over it. The dearest one so far cost 4 cents with V4.1-Flash and 10 with V4-Pro.

The bill on the site's first screen is a different setup: one vague sentence, no source code, and a spec "written naturally". Don't read
the board as support for it, or the other way round.

Two blind functions (`02-bin2hex`, `05-hex2bin`) are close to a task we used while building the tool, so every blind number is given
for all 12 and for the other 10.

**Fixed for each function before its first run,** in its `function.json`: the source, commit and licence; which inputs are valid,
and where we took that from: its docs, its tests, a standard it follows, the place it's called from, its own code, or a limit of JavaScript; what counts as the same answer when several are allowed; and what our types can't express.

## What the model is told
The original's source, usually under a short header of ours that says where it's from, one to three plain sentences about what it does, the types, and
up to 8 inputs with the original's answers. Error messages can show the original's answers for some of the up to 120 extra inputs in step 1, at most 6
per round. In three picked functions the header also has a title we wrote, such as "which pages get your cookie?". The model is asked for a
**complete** spec, with the formula that says what we mean: `∀ x y, valid x = true → Spec x y → y = impl x`. It's told not to call `impl` in the spec or write the same algorithm again. The spec also has to
be decidable, so that Lean can answer yes or no for a given pair. That may push a model towards specs that compute. It isn't told that
we'll attack the spec. The prompts are in this repo, word for word.

## One run
1. **Write.** The model writes `impl` and `Spec`. We test them with right answers only: `impl` has to agree with the original on the inputs the model
   was shown, and `Spec` has to accept the right answer on those and on up to 120 more. Errors go back to the model, up to 4 rounds, and then once more
   from scratch. We never try a wrong answer here, because that would help the model before we count. If no Spec gets through, the function has no
   first Spec. It stays in the 12, and we say how many there were.
2. **Freeze that first Spec.** Everything below is about it. A model can't loosen its Spec to make a proof easier.
3. **Attack,** whether or not a proof exists yet. Always in this order, with fixed budgets:
   - small changes to the right answer, up to 120 on each of up to 45 inputs;
   - every small answer for the 14 shortest inputs, built from values in the input and the right answer, up to 7,500 pairs per function;
   - up to 10 wrong answers proposed by the model.

   We stop at the first kind that finds something, so the model is only asked when the two free kinds found nothing. Lean's kernel then checks up to 7
   of the pairs that got through. An attack that runs out of time goes on where it stopped, at most three times. What's still missing then has no
   verdict. If nothing was found, but fewer than 90% of an attack's pairs got a verdict, the first Spec is `unknown`, not
   `none found`.
4. **Prove.** A fixed list of Lean's own tactics tries each part first, then the model, up to 5 rounds. If our prover finds a part that's
   false for the program, there is no proof, and the model isn't asked for one. We record who closed what. Without a proof the model gets one fresh start
   with a new program and a new Spec, paid from the proof money. It's two tries in all, so a function whose first try wrote no Spec doesn't get another.
   The fresh start is reported separately and never replaces the first Spec.
5. **Only one answer left?** If no attack worked, the program is proved, and no difference from the original is known, Lean is asked to prove that
   the Spec allows a single answer for every valid input.
6. **Repair.** Only a proved program gets repairs. The model sees one pair that got through and writes a new Spec, up to 4 times. A repair counts only if the new Spec
   still accepts the right answers, Lean accepts a new proof that the program meets it, and Lean proves that it refuses that pair. We also try up to
   12 saved wrong answers that it wasn't shown in the repair, and report how many the new Spec refuses. Some of them can come from the model's own attack. If Lean proves that it accepts one of those, the loophole is still open.
   The exception is an old wrong answer that the new program gives itself. That makes it a wrong rewrite, not a loophole.

If our own code or a container fails in the middle of a step, that step starts again. A first Spec that has a verdict is never replaced. Every restart is
saved with its reason, and we publish how many there were. A function that has stopped four times is left as it is, with the last error in its record. It
stays in every total.

## What counts as a loophole
All four, or it isn't one:
- the input is valid;
- Lean's kernel proves that the Spec accepts the answer;
- the original, run on that input in two fresh processes, gives the same bytes twice, and that answer is a different one;
- it isn't what the model's own program returns there. That would be a wrong rewrite, which we count separately.

If Lean can't settle a pair, it's `unsettled`, and we don't call it refused. If a container crashes or times out, there's no result, and the pair is
thrown away. Lean and the original only show that an answer is **different**. Before we call it **wrong**, a judge sees the project's own
documentation, the input and both answers in random order. It isn't told which is the original's, and it doesn't see the source code, because that
would give it away. The judge is an AI, not a person: Claude Fable 5.2 in a fresh session. If it can't tell, or prefers ours, we say "different".

## Labels
The label says where a function ended up. The headline doesn't use it: that counts what the attacks found in the first Spec, whatever the label is.

- `loophole`: the program is proved, and an answer that isn't the original's still gets through: after the last repair, because the money for repairs ran
  out, or because no repair was tried. If the program is a wrong rewrite as well, this label wins
  and the board shows both.
- `one answer left` (`airtight` in the saved records): Lean proved both that the program meets the Spec and that the Spec allows nothing else.
- `wrong rewrite`: the Lean program disagrees with the original on at least one valid input, out of up to 1,100 that we try. Never counted as a loophole.
  When we write **proved, and wrong**, we mean a wrong rewrite whose proof Lean accepted. So its Spec accepts at least one answer that the original never
  gives. It's saved as `wrong rewrite` with `first_spec.proved` = true. If only the fresh start was proved, that field stays false and we say so.
- `not proved`: we tried, and there's no accepted proof, or no Spec ever got through, so there was nothing to prove. The record says which. It's
  `not proved` even when the first Spec has a loophole, and the headline still counts that loophole. If the last program the model wrote differs from
  the original, the label is `wrong rewrite` instead.
- `reached our limit`: the money set aside for the spec or the proof ran out first. It still counts in the total. A repair that runs out stays `loophole`,
  and a one-answer step that runs out ends as `unknown`, both with the reason. If only the model's own attack couldn't be paid
  for, the function goes on, and the board says "the model's attack did not run", because that Spec was attacked less than the others.
- `first Spec only`: the first Spec was written and attacked, and no proof was tried. Never called `not proved`.
- `not reached`: the money for the whole board or the time ran out before the function started. If only a later step never started, the label from the
  earlier steps stays, and the record names the step.
- `not finished`: the money for the whole board ran out in the middle of a step, or the step was cut off. If that was a repair, the label stays `loophole`, and the record says so.
- `unknown`: none of these, with what we tried.
- `original disputed`: the original seems to break its own docs. It stays in every total.

A Spec with one answer left says exactly what the program does, right or wrong. If the two share a definition, the label is
`uses the rewrite` instead. A script decides that, leaving out names that Lean makes itself, and we publish which definitions they share. A copy that
was written out again can slip through.

## What we publish, whatever it turns out to be
- **The headline:** of the 12 blind Specs the model wrote first, how many have a loophole as defined above: they accept an answer that
  neither the original nor the model's own program gives. A machine checks that number, start to finish. Right next to it: for how many of those the
  judge called at least one such answer wrong, and how many of them also had an accepted proof. The judge gets every confirmed pair of a first Spec,
  at most 7. We only write "wrong answer" next to the judge's number.
- How many programs were proved, and wrong. How many were wrong rewrites without a proof, how many functions were never proved,
  and for how many no proof was tried.
- How many wrong answers the judge called wrong, and how many only different.
- How many ended with one answer left, and how many share a definition with the program.
- Which attack found each loophole, who closed each proof, how many repairs it took, and the tokens and dollars.
- The model's name next to every number. Only those models' own replies count. Anything Claude found is labelled so, or left out.

**What Claude did.** Claude wrote the tool, the plain sentences, the definitions of valid inputs and some general helper lemmas for the proofs. A proof
that uses one of those lemmas says so. For the picked functions, `function.json` also holds the weak spec and the wrong answer we expected. The
model is never shown those fields.

## What we don't claim
- That the Lean program equals the original. That's tested, not proved.
- That these functions stand for all code, or that one run per function is stable.
- That `unknown` means safe.
- Anything about speed, timing or security.

## Checks on our own tool
Before any result counts, the same code has to give the expected verdict on controls we wrote: a loose spec for sorting, a tight one, a correct spec with
a wrong program, a container that dies, and a folder of files that try to fool the checker.

## What changed before the freeze
The draft changed several times, always before the first run on any of the 44 functions that count. The worked example had already been started when the
last changes were made. The changes that matter: attacks no longer wait for a proof, writing and proving became two steps, one development task was
retired for being too close to the blind set, bill splitting left the picked count, the stop time was added, and
repairs for the blind 12 moved ahead of the picked proofs, after the worked example showed how much a function costs. Last, a reviewer compared these
rules with the code line by line, and we corrected the rules where they differed.
