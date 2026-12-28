# Proved Wrong

**An AI split the bill. You pay everything. Lean accepted the proof.**

[![A triangle of the 5,151 ways to split one dollar between three people. The first spec accepts every one.](docs/card.png)](https://alex-lop.github.io/proved-wrong/)

**[Play it in your browser](https://alex-lop.github.io/proved-wrong/)**. No setup.

We asked DeepSeek V4 Pro to "split an amount of cents into n shares", with a proof. Its program makes the first person pay everything. Lean, a proof checker, accepted the proof, because the spec only asks for two things: n shares, and they add up. Nobody said evenly. The spec doesn't ask for it either.

A proof tells you the code keeps its promises. It can't tell you that you asked for the right ones. This project shows you what else a spec would accept.

## What happened, exactly

- We sent this exact prompt four times to DeepSeek V4 Pro and four times to GLM 5.4. DeepSeek wrote four programs: two gave everything to one person, and two split it evenly, with specs that required it. We stopped the two even ones after five rounds to save money. GLM never got as far as a program.
- Then we showed the model its own answer and said "No, that's wrong." It wrote a new program and a spec that accepts only the three even splits. Lean refused two tries and accepted the third.
- For $1.00 and three people, the first spec accepts 5,151 different splits. In 101 of them you pay nothing.
- The whole conversation is in [`docs/run.json`](docs/run.json): the prompts, the replies, and what Lean said.

## Does it just split badly?

No. We asked DeepSeek V4 Pro to "split an amount of cents into n shares" again, and never said evenly. Asked for just the program, it split evenly 18 times out of 18. Asked for a spec and a proof too, it made one person pay everything 7 times out of 18. Six more replies were cut off at our length limit, the same for both, and we don't count those as one person paying.

In all seven, the spec doesn't ask for an even split either, so a proof can't catch it.

We asked DeepSeek 18 times for a program with a proof, and never said "evenly". On the first try, Lean accepted three. In all three, one person pays everything. Of the 18 programs, 7 make one person pay everything, 5 split evenly and 6 were cut off. We noticed this after counting, and three is a small number. We changed the word `lemma` to `theorem` in every reply, because plain Lean doesn't have it. Without that, it's one.

 Does asking for a proof make AI worse? We don't know. This is one request and one model. Every try is in [`docs/fair.json`](docs/fair.json). [Vero](https://arxiv.org/abs/2608.13522) and [AlgoVeri](https://arxiv.org/abs/2602.09464) have seen models switch to simpler programs when they also have to prove them.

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

## Who made it

Alex Lopez, with Claude agents that wrote the code, ran the models and searched for earlier work. Other people's code in this repo is listed in [THIRD_PARTY.md](THIRD_PARTY.md). MIT licence.
