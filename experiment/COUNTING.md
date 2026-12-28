# How we counted

Every reply, every prompt and what Lean said to each proof is in [`docs/fair.json`](../docs/fair.json) (2.4 MB, GitHub only lets you download it). `docs/index.html` is made from the same file, and `node docs/check.mjs` recounts the four steps.

## The four steps

The four steps came after the other tests with the bill and the tasks, on the model that had already shown it in 17 of 100. We fixed 400 calls and three comparisons before the first one: each step against the step before it. You have to take our word for the time, because we published the rule afterwards. None was cut off. With Fisher's exact test and Holm's correction for three comparisons, the p-values are 0.059 for the spec, 0.013 for the proof and 0.00001 for "evenly". Of the 400 programs, 23 others don't run. Claude read all of those, and each one aims for an even split. If all 6 broken ones at step 2 had been one person paying everything, it would be 18 against 11, and no longer clear. The real request also fixes the types and a few rules, the same for all four.

## What it wrote to itself

[Notes](notes/README.md): in how many of the 100 the idea that any split will do comes up at each step, and what's different in the notes where one person pays everything. We only looked at the notes after everything on this page was counted.

## What we count

The count is about what the programs do, not about the proofs. The length limit was 16,000 tokens for every reply. We don't count a reply that was cut off as one person paying.

## What Lean accepts

We count two things.
- **The proof:** Lean proves exactly the theorem we asked for, without `sorry` and with nothing but its standard axioms.
- **The whole file:** and there's no error anywhere else either. Often there is one, because we also asked for a `Decidable` instance, which lets a program check the spec, and many of those don't compile.

| | Replies with a proof | Proof accepted | Whole file accepted |
|---|---|---|---|
| The four steps, "and a proof" | 100 | 28 | 13 |
| The four steps, "and the word evenly" | 100 | 30 | 12 |
| gpt-oss-120b, the 100 pairs | 100 | 20 | 5 |
| gpt-oss-120b, splitting tasks | 60 | 19 | 8 |
| DeepSeek V4 Pro | 18 | 4 | 3 |
| gpt-oss-120b, first 18 | 18 | 3 | 1 |
| DeepSeek V4.1 Flash | 18 | 9 | 9 |
| gpt-oss-120b, shortening a text | 60 | 47 | 44 |
| gpt-oss-120b, removing duplicates | 60 | 36 | 27 |
| Nemotron 3.5 Super VL | 6 | 0 | 0 |

At first we only published the whole files. [`proofs.py`](recount/proofs.py) checks every reply, and [`proofs.json`](recount/proofs.json) lists them. In 12 more replies the theorem ends up proved, but Lean reports an error in the proof itself or in a definition that isn't the instance. We don't count those.

In every reply we changed `lemma` to `theorem`, which plain Lean doesn't have, and dropped repeated `In` and `Out` lines. In the five tests with the bill and the tasks, Lean accepted 51 whole files: 32 as written, 2 that needed the first edit and 17 that needed the second.

## All the tests, each on its own

| One person or worker gets everything | Just the program | With a spec and a proof | Cut off, with a proof |
|---|---|---|---|
| gpt-oss-120b | 0 of 100 | 17 of 100 | 0 |
| gpt-oss-120b, splitting tasks | 0 of 60 | 14 of 60 | 0 |
| DeepSeek V4 Pro | 0 of 18 | 7 of 18 | 6 |
| gpt-oss-120b, first 18 | 0 of 18 | 4 of 18 | 0 |
| DeepSeek V4.1 Flash | 0 of 18 | 0 of 18 | 9 |
| gpt-oss-120b, shortening a text (gives nothing back) | 0 of 60 | 0 of 60 | 0 |
| gpt-oss-120b, removing duplicates (gives nothing back) | 0 of 60 | 0 of 60 | 0 |
| Nemotron 3.5 Super VL, started by mistake | 0 of 6 | 0 of 6 | 6 |

In the tasks test ("Split a list of tasks between n workers."), 12 more programs with a proof lose or repeat tasks, which we noticed afterwards: 8 give nobody a task, 3 give everybody every task, and 1 loses some. V4.1 Flash's other nine programs split evenly and Lean accepted all nine proofs, but their specs only repeat the program.

## The other tests, in order

DeepSeek V4 Pro came first. We planned 20 tries each, and a spending limit, set before the first call, stopped it at 18. Then we added two models with the same rule. The first 18 pairs of gpt-oss were too few to call, so we fixed 100 new pairs before the first call of that test. We never add tests together to compare the two groups. A fourth model, Nemotron 3.5 Super VL, was started by mistake and stopped after 6 pairs. All 6 of its replies with a proof were cut off.

## The 100 pairs

In the 100 pairs, 21 of the 200 programs don't run, often because they use the name `repeat`, which Lean keeps for itself. Claude read all 21, and each one tries to split evenly. If all 10 broken ones without a proof counted as one person paying, the difference would no longer be clear: 17 against 10.

## The tasks

In the tasks test, 17 programs without a proof don't run, and 8 with one. Claude read all 17, and each one tries to hand the tasks out in turn. If all 17 counted as giving one worker everything, the difference would be gone: 14 against 17. The question we fixed beforehand was only whether one worker gets everything.

## Two requests where it didn't happen

We tried two more requests on gpt-oss-120b, 60 pairs each: "Shorten a text to at most n characters." and "Remove the duplicates from a list." None of the 240 programs gives nothing back, and none that runs gives a wrong answer, with or without a proof. 24 of the programs that remove duplicates don't run, 3 without a proof and 21 with one. Claude read all 24, and each one aims to remove them. 23 call `eraseDup`, which this Lean doesn't have.

## The proofs in the DeepSeek test

18 replies, and we never said "evenly". On the first try, Lean accepted the proof in four, and three of those are accepted as whole files. In all four, one person pays everything. Of the 18 programs, 7 make one person pay everything, 5 split evenly and 6 were cut off: five before any program, and one after it had written an even split. We noticed this after counting, and four is a small number. Only one whole file passed as written.

## The 300 specs

These are the 100 replies with a proof from the 100 pairs, and the 200 from the last two of the four steps. The 18 from the model's first test aren't in here. We sorted them after counting: the pattern was noticed, not planned. Two AIs sorted the specs by reading.

| The spec | All 300 | Proof accepted | What those programs do |
|---|---|---|---|
| repeats the program's calculation | 94 | 64 | all 64 split evenly |
| asks for an even split in its own words | 60 | 1 | the leftover cents are lost |
| asks only for the number of shares and the total, or for less | 146 | 13 | one person pays everything in 12, nobody pays in 1 |

[`specs.py`](recount/specs.py) asks Lean about one bill, $1 for three people. A spec in the last group should accept that one person pays everything, and one in the first two shouldn't. Lean settles 194 of the 300, and none of them contradicts our groups. A few could be sorted differently. Of the 64, three describe the quotient and the remainder instead of using `/` and `%`, but they still build the same list.

Of the 60 programs in the second group, 12 don't run and 46 split evenly. Lean accepted none of those 46 proofs. The other 2 lose the leftover cents, and one of them is the one it accepted.

So Lean accepted 78 of the 300 proofs. It accepted 30 of the 300 as whole files, 17 of them as written. In the other 13 we removed two lines the model had repeated, the ones that define `In` and `Out`. In reply 69 of the third step (`i` is 68 in the files), the bill is $1 and nobody pays anything. Its spec asks for n shares and nothing else, and Lean accepted it as written.

A spec that repeats the program's calculation isn't wrong. All 64 calculations are right: those programs split evenly on all 488 bills we ran (0 to 60 cents, 1 to 8 people). But the proof compares the calculation with the same formula, so it isn't what shows that the split is fair.

## The run at the top of the page

We sent [this prompt](../docs/prompt.txt) four times to DeepSeek V4 Pro and four times to GLM 5.4. DeepSeek wrote four programs: two give everything to one person, and two split it evenly, with specs that require it. Lean accepted one of the four, the one on the page, on the second try. These runs, and those with other words, are in [`bill-runs.json`](bill-runs.json). We stopped the others to save money. The other unfair one was among them, after Lean had refused its proof seven times. All four GLM replies used up our length limit before any program, 16,000 tokens in one and 30,000 in the other three.

Then we showed the model its own answer, told it that its spec accepts it, and said "No, that's wrong." Lean refused two tries and accepted the third, whose spec accepts only the three even splits. We ran that second round once. The whole conversation is in [`docs/run.json`](../docs/run.json).

For $1.00 and three people the first spec accepts 5,151 different splits. In 101 of them you pay nothing.
