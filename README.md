# Proved Wrong

**An AI split the bill. You pay everything. Lean accepted the proof.**

[![You drag the split to "you pay nothing" and the spec still accepts it. Then we tell the model it's wrong, it repairs its spec, and 5,151 accepted splits become 3.](docs/level-1.gif)](https://alex-lop.github.io/proved-wrong/)

**[Play it in your browser](https://alex-lop.github.io/proved-wrong/).** No setup.

We asked DeepSeek V4 Pro four times to "split an amount of cents into n shares", with a proof. Two of its programs make one person pay everything. Lean, a proof checker, accepted this one on the second try, after the model saw Lean's error. The AI's own spec only asks for n shares that add up. Nobody said evenly.

A proof tells you the code keeps its promises. It can't tell you that you asked for the right ones.

## What did you forget to say?

**For anyone who hands coding tasks to an AI: find out what you forgot to say before the code gets written.**

We typed "turn a duration like 1h30m into seconds" and got 19 programs from five models. For "1 hour 30 minutes", 10 of them say 0 and only 5 say 5,400. Here you see that, and you pick.

For "split an amount of cents into n shares", normal programs agree: without a proof, 39 of 40 split every ordinary bill we tried evenly. The other one has a bug and gives the last person nothing. So the tool also looks for one more answer that your words allow, and asks if it's what you meant. For 2 cents and 2 people, it showed `[2, 0]`. It [doesn't find one every time](experiment/wrong-on-purpose/README.md).

```
git clone https://github.com/Alex-lop/proved-wrong
cd proved-wrong
python3 -m proved_wrong
```

That plays the saved runs, without a key. For your own requests, get a key from [Nebius Token Factory](https://tokenfactory.nebius.com) and run `export NEBIUS_API_KEY=...` first.

1. Five models write up to 20 JavaScript programs for your request.
2. The programs run on the same inputs, with no network and none of your files.
3. Where they disagree, you pick the answer you meant.
4. You get your answers as tests and, if more than half of four new programs follow it, one sentence to add to your request.

It needs Python 3.9 or later, on macOS or Linux, and stops at $0.50 unless you change `--limit`. Your key never reaches the page. In the terminal, with Docker: `python3 -m proved_wrong ask "split a full name"`.

**Does the question help? We couldn't tell.** On 100 small programming tasks (MBPP), the most common program was right 87 times before our question and 88 times after one answer. In only 3 tasks could an answer have helped: in 87 the most common program was right already, and in 10 no program was. [Rule, code and every result](experiment/mbpp).

For 5 of 50 popular Stack Overflow titles, the tool's first question was about an input people would really use, with at least two models behind each of two answers. For 17 it had nothing to ask. Two AI agents judged the inputs, without seeing the answers. We've changed how the command picks its first question since. [Rule, code and every result](experiment/popular-titles).

**Do you write Lean?** `python3 -m proved_wrong attack` looks for other answers that a spec accepts, with your own Lean. Without a file it takes the split from the page. Then give it yours. Lean can run code from a file, so only use it on files you'd open in your editor.

## Was the bill just bad luck?

This is another model, gpt-oss-120b. We picked it because it had already done this in 17 of 100 tries. We sent it four versions of the same request, 100 times each.

| "Split an amount of cents into n shares." | One person pays everything |
|---|---|
| just the program | 0 of 100 |
| and a spec | 5 of 100, too few to say the spec caused it |
| and a proof | **18 of 100** |
| and the word "evenly" | **0 of 100** |

We don't know why. It happened with two of the four requests we tried on this model. With a proof, DeepSeek V4 Pro did it in 7 of 18 tries. DeepSeek V4.1 Flash never did in 18, but 9 of those were cut off.

The table counts what the programs do. Of the 18 with a proof, Lean accepted the proof in 7. In 4 of the 7, another part we'd asked for doesn't compile: the one that lets a program check the spec.

gpt-oss-120b gave us 300 replies with a proof, 200 in the last two rows and 100 in the earlier test. Lean accepted 78 of the proofs. In 64 of those, the AI's spec only repeats the program's own calculation. Those programs do split the bill fairly, but the proof isn't what shows it. None of the other 14 splits it fairly: in 12 one person pays everything, in one nobody pays, and in one the leftover cents are lost. [How we counted](experiment/COUNTING.md), with the tests that didn't show any of this.

## Check it yourself

- `node docs/check.mjs` (needs Node) recomputes every Accepted and Refused on the page and recounts the four versions. `python3 tests/test_app.py` tests the app. Neither needs a key.
- `python3 experiment/recount/recount.py` (needs Docker, takes about a minute once Lean is downloaded) runs every program again, with no network, and rebuilds the numbers from the raw replies. Every rule and prompt is [next to them](experiment/recount).
- `lean +leanprover/lean4:v4.36.0 docs/lean/Same.lean` (needs [elan](https://github.com/leanprover/elan)) proves that the picture on the page and the model's two specs accept the same splits, for any bill. Claude wrote that proof. [What Lean printed](docs/lean/Same.out.txt).

None of the parts are new: [the work closest to ours](RELATED.md). Here you can try to get a wrong answer past a real spec, and find out what your own request leaves open.

Made by Alex Lopez with Claude agents, which wrote the code, ran the models on Nebius Token Factory and searched for earlier work. [Other people's code](THIRD_PARTY.md) keeps its own licence, the rest is MIT.
