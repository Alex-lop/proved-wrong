# Proved Wrong

**An AI split the bill. You pay everything. Lean accepted the proof.**

[![The first level: you drag the split to "you pay nothing" and the spec still accepts it. Then the model repairs its spec, and 5,151 accepted splits become 3.](docs/level-1.gif)](https://alex-lop.github.io/proved-wrong/)

**[Play it in your browser](https://alex-lop.github.io/proved-wrong/)**. No setup.

We asked DeepSeek V4 Pro to "split an amount of cents into n shares", with a proof. Its program makes the first person pay everything. Lean, a proof checker, accepted the proof, because the spec only asks for two things: n shares, and they add up. Nobody said evenly. The spec doesn't ask for it either.

A proof tells you the code keeps its promises. It can't tell you that you asked for the right ones. This project shows you what else a spec would accept.

## What happened, exactly

- We sent this exact prompt four times to DeepSeek V4 Pro and four times to GLM 5.4. DeepSeek wrote four programs: two gave everything to one person, and two split it evenly, with specs that required it. We stopped the two even ones after five rounds to save money. GLM never got as far as a program.
- Then we showed the model its own answer, told it that its spec accepts it, and said "No, that's wrong." It wrote a new program and a spec that accepts only the three even splits. Lean refused two tries and accepted the third.
- For $1.00 and three people, the first spec accepts 5,151 different splits. In 101 of them you pay nothing.
- The whole conversation is in [`docs/run.json`](docs/run.json): the prompts, the replies, and what Lean said.

## Does AI just split badly?

We sent gpt-oss-120b four versions of the same request, 100 times each:

| "Split an amount of cents into n shares." | One person pays everything | |
|---|---|---|
| just the program | 0 of 100 | |
| and a spec | 5 of 100 | That's too few to say the spec caused it. |
| and a proof | **18 of 100** | With the proof line added, it happened more often. |
| and the word "evenly" | **0 of 100** | With one more word, it never happened in 100 tries. Two of these programs lose the leftover cent. |

In all 23 programs where one person pays, the spec doesn't ask for an even split either. So a proof can't catch it.

This is one model and one request, and we don't know why it happens. The other tests, each on its own:

| One person or worker gets everything | Just the program | With a spec and a proof | Cut off, with a proof |
|---|---|---|---|
| gpt-oss-120b | 0 of 100 | 17 of 100 | 0 |
| gpt-oss-120b, splitting tasks | 0 of 60 | 14 of 60 | 0 |
| DeepSeek V4 Pro | 0 of 18 | 7 of 18 | 6 |
| gpt-oss-120b, first 18 | 0 of 18 | 4 of 18 | 0 |
| DeepSeek V4.1 Flash | 0 of 18 | 0 of 18 | 9 |
| Nemotron 3.5 Super VL, started by mistake | 0 of 6 | 0 of 6 | 6 |

In the tasks test ("Split a list of tasks between n workers."), 12 more programs with a proof lose or repeat tasks, which we noticed afterwards: 8 give nobody a task, 3 give everybody every task, and 1 loses some. V4.1 Flash's other nine programs split evenly and Lean accepted all nine proofs, but their specs only repeat the program.

<details><summary>How we counted</summary>

For the four steps we fixed 400 calls and three comparisons before the first one: each step against the step before it. None was cut off. Corrected for three comparisons, the p-values are 0.059 for the spec, 0.013 for the proof and 0.00001 for "evenly". Of the 400 programs, 23 don't run. Claude read all 23, and each one aims for an even split. If all 6 broken ones at step 2 had been one person paying everything, it would be 18 against 11, and no longer clear. The real request also fixes the types and a few rules, the same for all four.

All of these are separate from the run at the top. The count is about what the programs do, not about the proofs. The length limit was 16,000 tokens for every reply. We don't count a reply that was cut off as one person paying. Every try is in [`docs/fair.json`](docs/fair.json).

DeepSeek V4 Pro came first. We planned 20 tries each, and a spending limit, set before the first call, stopped it at 18. Then we added two models with the same rule. The first 18 pairs of gpt-oss were too few to call, so we fixed 100 new pairs before the first call of that test. We never add tests together to compare the two groups. A fourth model, Nemotron 3.5 Super VL, was started by mistake and stopped after 6 pairs. All 6 of its replies with a proof were cut off.

In the 100 pairs, 21 of the 200 programs don't run, often because they use the name `repeat`, which Lean keeps for itself. Claude read all 21, and each one tries to split evenly. If all 10 broken ones without a proof counted as one person paying, the difference would no longer be clear: 17 against 10.

In the tasks test, 17 programs without a proof don't run, and 8 with one. Claude read all 17, and each one tries to hand the tasks out in turn. If all 17 counted as giving one worker everything, the difference would be gone: 14 against 17. The question we fixed beforehand was only whether one worker gets everything.

We asked DeepSeek V4 Pro 18 times for a program with a proof, and never said "evenly". On the first try, Lean accepted three. In all three, one person pays everything. Of the 18 programs, 7 make one person pay everything, 5 split evenly and 6 were cut off. We noticed this after counting, and three is a small number. We changed the word `lemma` to `theorem` in every reply, because plain Lean doesn't have it. Without that, it's one.

</details>

[Vero](https://arxiv.org/abs/2608.13522) and [AlgoVeri](https://arxiv.org/abs/2602.09464) have seen models switch to simpler programs when they also have to prove them.

## What did you forget to say?

The second half of the page has no proofs in it. We gave short requests like "split a full name" to six AI models and kept the programs that ran. You see an input where they disagree and pick the one you meant. At the end you can copy the sentence you should have typed, and your answers as tests.

## Try your own request

```
git clone https://github.com/Alex-lop/proved-wrong
cd proved-wrong
python3 -m proved_wrong
```

It opens the same page from your own machine and needs only Python 3. If `NEBIUS_API_KEY` is set (a Nebius Token Factory key), there's also a box for your own request. About 20 programs come back from five models, and the page asks you about the places where they disagree. It stops at $0.50 unless you change `--limit`.

The programs a model wrote run in a sandboxed frame with no network and a time limit. Your key stays in the local server and never reaches the page.

Or ask in the terminal, before you hand a task to a coding agent:

```
python3 -m proved_wrong ask "split a full name"
```

It asks you the same kind of questions, then prints one sentence and your answers as tests, ready to paste. If new programs don't follow the sentence, it says so and you only get the tests. It needs the key and Docker, because here the programs run in a container with no network and none of your files.

## Check it

- `node docs/check.mjs` compares every saved verdict on the page with plain arithmetic.
- `python3 tests/test_app.py` tests the local app without a key.
- "Ask Lean about this answer yourself" on the page opens that answer in Lean's web editor.
- `lean docs/lean/Same.lean` (Lean 4.36.0) proves that the model's two specs and the ones behind the picture accept the same splits, for every bill. Claude wrote that proof.

## The models

All of them ran on [Nebius Token Factory](https://tokenfactory.nebius.com). DeepSeek V4 Pro and GLM 5.4 got the bill prompt. The programs in the second half come from gpt-oss-120b, Qwen3-30B-A3B-Instruct, Nemotron-3.5-Lightning, Nemotron-3.5-Super-VL, GLM-5.3-Flash and DeepSeek-V4.1-Flash.

## What this isn't

None of the parts are new. We didn't find them together, on a page you can play with. The ones closest to ours (we read the abstracts, not the whole papers):

- **[IronSpec](https://www.usenix.org/conference/osdi24/presentation/goldweber)** tests the specs of verified systems with sanity checks and mutations, and found ten spec bugs in six real systems.
- **[LeetProof](https://arxiv.org/abs/2604.16584)** tests Lean specs with random values before writing any code, to catch ones that are too weak or too strong.
- **[DafnyCert](https://arxiv.org/abs/2611.15548)** gives checkable certificates that a Dafny spec is weak or strong.
- **[MutDafny](https://arxiv.org/abs/2511.15403)** mutates verified Dafny programs. If the mutant still verifies, the spec may be weak.
- **[Djinnlang](https://arxiv.org/abs/2609.23954)** makes the model prove that a spec allows only one output for each input.
- **[Verina](https://arxiv.org/abs/2505.23135)** and **[CLEVER](https://arxiv.org/abs/2505.13938)** measure how well models write specs in Lean.
- **[nl2postcond](https://arxiv.org/abs/2310.01831)** measures how good AI-written postconditions are at telling right from wrong.
- **[Verified but Vacuous](https://arxiv.org/abs/2611.05590)** shows verified AI code that still fails hidden tests.
- **[TiCoder](https://arxiv.org/abs/2208.05950)** and **[ClarifyGPT](https://arxiv.org/abs/2310.10996)** turn unclear requests into questions, by comparing programs or tests.
- That a proof only covers what you wrote down is much older than all of this: verification is not validation.

When Lean proves that a spec allows nothing except what the program does, the program can still be wrong. That's the last level. The model's program gives everybody every task, and its spec is `y = impl x`: whatever the program gives.

## Who made it

Alex Lopez, with Claude agents that wrote the code, ran the models and searched for earlier work. Other people's code in this repo is listed in [THIRD_PARTY.md](THIRD_PARTY.md). MIT licence.
