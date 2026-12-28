# Proved Wrong

**An AI split the bill. You pay everything. Lean accepted the proof.**

[![The first level: you drag the split to "you pay nothing" and the spec still accepts it. Then we tell the model it's wrong, it repairs its spec, and 5,151 accepted splits become 3.](docs/level-1.gif)](https://alex-lop.github.io/proved-wrong/)

**[Play it in your browser](https://alex-lop.github.io/proved-wrong/).** No setup.

We asked DeepSeek V4 Pro four times to "split an amount of cents into n shares", with a proof. Two of its programs make one person pay everything. This is the one that got through Lean, a proof checker, on the second try, after the model saw Lean's error. It could, because the AI's own spec only asks for n shares that add up. Nobody said evenly.

A proof tells you the code keeps its promises. It can't tell you that you asked for the right ones.

## What did you forget to say?

You type "add a month to a date", and the AI decides what 31 January turns into. Here you see the choices first, and you pick.

It wouldn't have caught the bill: without a proof, 39 of 40 programs split it evenly, and the other one lost a cent. It only asks where programs disagree, and it doesn't use proofs.

```
git clone https://github.com/Alex-lop/proved-wrong
cd proved-wrong
export NEBIUS_API_KEY=...     # a Nebius Token Factory key
python3 -m proved_wrong
```

1. Five models write up to 20 programs for your request.
2. The programs run on the same inputs, with no network and none of your files.
3. Where they disagree, you pick the answer you meant.
4. You get your answers as JavaScript tests and, if more than half of four new programs follow it, one sentence to add to your request.

It needs Python 3.8 or later, on macOS or Linux, and stops at $0.50 unless you change `--limit`. Your key never reaches the page. In the terminal, with Docker: `python3 -m proved_wrong ask "split a full name"`.

## Was the bill just bad luck?

This is another model, gpt-oss-120b. We picked it because it had already done this in 17 of 100 tries. We sent it four versions of the same request, 100 times each.

| "Split an amount of cents into n shares." | One person pays everything |
|---|---|
| just the program | 0 of 100 |
| and a spec | 5 of 100, too few to say the spec caused it |
| and a proof | **18 of 100** |
| and the word "evenly" | **0 of 100** |

We don't know why. It happened with two of the four requests we tried on this model. DeepSeek V4 Pro did it in 7 of 18 tries. DeepSeek V4.1 Flash never did in 18, but 9 of those were cut off. This counts what the programs do: Lean accepted only 3 of those 18 proofs.

## What did Lean accept?

We have 300 replies to that request with a proof, and 200 of them are the last two rows above. Lean accepted 30: 17 as written, and 13 after we removed two lines the model had repeated.

| The AI's own spec | Replies | Accepted |
|---|---|---|
| repeats the program's calculation | 94 | **25**, all fair |
| asks for an even split in its own words | 60 | **0** |
| asks for less than that | 146 | **5**: in 4 one person pays everything, in 1 nobody pays |

Two AIs sorted the specs by reading them, after we had the counts. It's one model with one try each, and it never saw Lean's errors.

## Check it yourself

- [How we counted](experiment/COUNTING.md), with the tests that didn't show it. Every reply and every prompt is in [`docs/fair.json`](docs/fair.json).
- `node docs/check.mjs` (needs Node) recomputes every Accepted and Refused on the three levels and recounts the four steps. `python3 tests/test_app.py` tests the app. Neither needs a key.
- `python3 experiment/recount/recount.py` (needs Docker) runs every program again, with no network, and rebuilds the numbers from the models' raw replies.
- `lean +leanprover/lean4:v4.36.0 docs/lean/Same.lean` proves that the picture on the page and the model's two specs accept the same splits, for any bill. Claude wrote that proof. [What Lean printed](docs/lean/Same.out.txt).

None of the parts are new. We didn't find them together, on a page you can play with. [The work closest to ours](RELATED.md).

Made by Alex Lopez with Claude agents, which wrote the code, ran the models on [Nebius Token Factory](https://tokenfactory.nebius.com) and searched for earlier work. [Other people's code](THIRD_PARTY.md) keeps its own licence, the rest is MIT.
