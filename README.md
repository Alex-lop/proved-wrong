# Proved Wrong

**An AI split the bill. You pay everything. Lean accepted the proof.**

[![The first level: you drag the split to "you pay nothing" and the spec still accepts it. Then the model repairs its spec, and 5,151 accepted splits become 3.](docs/level-1.gif)](https://alex-lop.github.io/proved-wrong/)

**[Play it in your browser](https://alex-lop.github.io/proved-wrong/)**. No setup.

We asked DeepSeek V4 Pro to "split an amount of cents into n shares", with a proof. Its program makes the first person pay everything. Lean, a proof checker, accepted the proof, because the spec only asks for two things: n shares, and they add up. Nobody said evenly. The spec doesn't ask for it either.

A proof tells you the code keeps its promises. It can't tell you that you asked for the right ones. This project shows you what else a spec would accept.

## What happened, exactly

- We sent this exact prompt four times to DeepSeek V4 Pro and four times to GLM 5.4. DeepSeek wrote four programs: two gave everything to one person, and two split it evenly, with specs that required it. We stopped the two even ones after five rounds to save money. GLM never got as far as a program.
- Then we showed the model its own answer and said "No, that's wrong." It wrote a new program and a spec that accepts only the three even splits. Lean refused two tries and accepted the third.
- For $1.00 and three people, the first spec accepts 5,151 different splits. In 101 of them you pay nothing.
- The whole conversation is in [`docs/run.json`](docs/run.json): the prompts, the replies, and what Lean said.

## Does AI just split badly?

We sent gpt-oss-120b the same request 200 times: "split an amount of cents into n shares". We never said evenly. Asked for just the program, it never made one person pay everything. Asked for a spec and a proof as well, it did so 17 times out of 100. Most were still even, 71 of 100.

| One person pays everything | Program only | With a spec and a proof | Proof replies cut off | |
|---|---|---|---|---|
| gpt-oss-120b | 0 of 100 | 17 of 100 | 0 | a clear difference |
| DeepSeek V4 Pro | 0 of 18 | 7 of 18 | 6 | a clear difference |
| gpt-oss-120b, first 18 | 0 of 18 | 4 of 18 | 0 | too few to call, so we ran 100 more |
| DeepSeek V4.1 Flash | 0 of 18 | 0 of 18 | 9 | no difference seen |

Does asking for a proof make AI worse? We don't know. It's clear in two of three models, on one request.

In all 17, and in V4 Pro's 7, the spec doesn't ask for an even split either. So a proof can't catch it.

<details><summary>How we counted</summary>

These tests are separate from the run above. The count is about what the programs do, not about the proofs. The length limit was 16,000 tokens for every reply. We don't count a reply that was cut off as one person paying. Every try is in [`docs/fair.json`](docs/fair.json).

DeepSeek V4 Pro came first. We planned 20 tries each, and a spending limit, set before the first call, stopped it at 18. Then we added two models with the same rule. The first 18 pairs of gpt-oss were too few to call, so we fixed 100 new pairs before the first call of that test. We never add tests together. A fourth model, Nemotron 3.5 Super VL, was started by mistake and stopped after 6 pairs. All 6 of its replies with a proof were cut off.

In the 100 pairs, 21 of the 200 programs don't run, often because they use the name `repeat`, which Lean keeps for itself. Claude read all 21, and each one tries to split evenly. If all 10 broken ones without a proof counted as one person paying, the difference would no longer be clear: 17 against 10.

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

When Lean proves that a spec allows nothing except what the program does, the program can still be wrong. That's what the leap year level is for.

That level is our own example, but it also happens for real. We asked gpt-oss-120b for 100 programs with proofs. Lean accepted five. Four of those specs only repeat the program. In the fifth, one person pays everything. (Those four do split evenly, but their proofs couldn't have told us. We noticed this while reading, and it's five files. Three of them repeated two lines we had already given, and we removed those. Without that, it's two.)

## Who made it

Alex Lopez, with Claude agents that wrote the code, ran the models and searched for earlier work. Other people's code in this repo is listed in [THIRD_PARTY.md](THIRD_PARTY.md). MIT licence.
