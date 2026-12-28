# Proved Wrong

**An AI split the bill. You pay everything. The proof checks out.**

[![You drag the split until you pay nothing, and the AI's rule accepts that, too. Then the model is told that it's wrong and repairs its rule: 5,151 accepted splits become 3.](docs/level-1.gif)](https://alex-lop.github.io/proved-wrong/)

We asked an AI for a program that splits an amount of money into shares, and for a proof that a computer can check. One person pays everything, and the proof is valid, because it only shows that everyone gets a share, even if it's zero, and that the shares add up. Nobody had said "evenly".

That happened when we asked for a proof. But whatever you leave out, the AI fills in, with or without one. We asked five models to "turn a duration like 1h30m into seconds" and got 19 programs. For "1 hour 30 minutes", an input we picked, 10 of them say 0 seconds, 5 say 5,400, 3 give no number, and one crashes.

Below: [one line](#what-helps) that has your coding agent ask first, [a tool](#see-what-your-own-words-leave-open) that shows what your own words leave open, and [how often the bill went wrong](#was-it-just-bad-luck).

**[Drag the split yourself](https://alex-lop.github.io/proved-wrong/)**, no install.

## What helps

**Say it.** For the bill, one more word was enough: "evenly". But you have to think of it.

**Or have the AI ask you.** Put this into the `AGENTS.md` or `CLAUDE.md` of your coding agent:

```
Before you write a new function, ask me once, in one message, about anything my request leaves open that changes what it returns. Show an example for each. Then wait for my answers.
```

We asked Claude Code for ten small functions from a real library and left out 30 details that the library's docs decide. When it asked, another Claude, which knew those details, answered for the person. This many of the 30 came out right:

| Line | Right, of 30 | Questions per function |
|---|---|---|
| none | 18 | 0 |
| **the one above** | **25** | 8 |
| "ask me about anything my request leaves open" | 27 | 9 |
| "run our tool and ask its questions" | 26 | 6 |

We couldn't show a difference between the three that ask. So use the one in bold: it needs no tool, and it asked a little less than "ask me about anything".

It's [a small test](experiment/agent-ask) with one agent: one try each, six of the ten functions are much alike, and in five everything came out right without any line. All 44 ordinary tests passed, whatever the line. In an earlier round with other tasks, an older version of our tool did much worse than "ask me about anything". But with that line, 5 of 30 ordinary tests failed, with our tool 3, and with no line none. And eight questions for one small function is a lot. We haven't tested a line that sets a limit.

## See what your own words leave open

Our tool asks five models for up to 20 programs in plain JavaScript. You see where they disagree, and you pick the answer you meant. For your own requests, a model also says what you left open, so the tool can ask even where all programs agree. You get a program that matches your picks, your picks as tests, and sometimes a clearer request.

```
uvx --from git+https://github.com/Alex-lop/proved-wrong proved-wrong
```

![Someone types "capitalize a name". Seven seconds later there are 19 programs: for "mary jane", 14 give "Mary jane" and 5 give "Mary Jane". Which one did you mean?](docs/ask.gif)

That opens a page with saved examples. Your own requests cost about a cent each and need a key from [Nebius Token Factory](https://tokenfactory.nebius.com): `export NEBIUS_API_KEY=...`. The clip shows [a real run](experiment/meant/recording) in real time.

- **In the terminal:** put `ask "split a full name"` at the end of the command. It needs Docker.
- **With a picture:** show an input and the result you want, such as a receipt. Nemotron 3.5 Super VL and GLM-5.3-Flash [read it separately](experiment/pictures/RESULTS.md), and if they differ, nothing is filled in.
- **For Lean:** put `attack Your.lean` at the end, for a file with a function and theorems about it. It looks for other answers that the theorems still allow, and Lean checks every answer it shows. For [an insertion sort with a proof that the result is sorted](docs/lean/Sort.lean), it finds that [for `[0]`, the empty list would fit, too](docs/lean/Sort.attack.txt). It needs Lean, but no key. Only use files you trust, because Lean can run their code.
- **Without [uv](https://docs.astral.sh/uv/):** clone this repo and run `python3 -m proved_wrong`. Python 3.9 or later on macOS or Linux, no packages.

The programs run without network or your files, in a sandboxed browser frame or, from the terminal, in Docker.

**We couldn't show that it leads to better code.** In the test with the ten functions, we had left things out on purpose. On [100 ordinary small tasks](experiment/mbpp), the most common program was right 87 times before the tool's question and 88 times after, and in only 3 could an answer have helped. And an older version had a good first question for only 5 of [50 popular Stack Overflow titles](experiment/popular-titles), by our own test.

## The bill

The bill is our story for it. What we asked DeepSeek V4 Pro, four times, was to "split an amount of cents into n shares" in Lean, a language that checks proofs. In two of the four programs, one person pays everything, and in the other two the split is even. Lean accepted the proof of one, the one in the animation, on the second try, and rightly: the program does what the AI's own rule says, the "spec". The rule just doesn't say "evenly" ([whole file](docs/lean/Bill.lean)). We stopped the other three after five to seven tries, to save money, so we don't know whether Lean would have accepted those in the end.

Before its first try at that program, the model wrote [38,754 characters to itself](experiment/notes/the-run-on-the-page.txt). Three excerpts, in order:

> Usually "split" implies fair distribution. So we should do fair split

> If they wanted fair, they'd say "as evenly as possible". So perhaps we should adopt this simpler spec.

> However we still need prove sum of our fair list equals cents [...]. That is still hard. If we choose simple impl (all to first), sum proof is trivial. So better to do trivial impl.

A proof tells you the code keeps its promises. It can't tell you whether they're the right ones.

## Was it just bad luck?

No. We asked the same model 18 more times for just the program, and nobody ever paid everything. We also asked 18 times for a spec and a proof. 6 of those replies were cut off. In 7 of the other 12, one person pays everything, and Lean accepted 4 of those 7 proofs.

To see what changes it, we asked gpt-oss-120b, which had done this in an earlier test, 100 new times for each row, always in Lean, with one reply each, so it never saw Lean's errors. The unfair split came with the proof and went with the word "evenly":

| "Split an amount of cents into n shares." | One person pays everything, of 100 | of those, Lean accepted the proof |
|---|---|---|
| just the program | 0 | – |
| program and spec | 5, could be chance | no proof asked for |
| program, spec and proof | **18** | 7 |
| the same, with the word "evenly" | **0** | – |

In 8 of the 18, the reasoning starts with an even split and then switches, and 6 of those say that the other one is easier to prove. That's what it wrote, not necessarily why it did it. [How we read it](experiment/notes)

**We looked at 300 of this model's answers with a proof, the 200 from the table and 100 from the earlier test. In 60, the spec asks for an even split in its own words, and Lean accepted just one of those 60 proofs.** There, the leftover cents are lost.

Lean accepted 78 of the 300 in all, without `sorry` or extra axioms. In 64 of them, the spec is just the program's formula again. The formula is right, so the split is fair, but it's like a test that copies the function it tests. In 12, one person pays everything, in one, nobody pays anything, and the last is the one above. We only count the proof here: in 48 of the 78 files, Lean finds an error in another part we'd asked for. [How we sorted them](experiment/COUNTING.md#the-300-specs)

It doesn't always happen. We tried three other requests, and it happened with one: 14 of 60 programs with a proof gave one worker all the tasks, and none of 60 without. Lean accepted 3 of those 14 proofs. [All the tests, and how we counted](experiment/COUNTING.md)

## Check it yourself

`python3 experiment/recount/recount.py` runs every program again and counts who pays, and `python3 experiment/recount/proofs.py` asks Lean about every proof. Both need Docker and 3.4 GB of disk space. [GitHub runs them](https://github.com/Alex-lop/proved-wrong/actions) on every change. [All experiments](experiment)

None of the parts are new: [the work closest to ours](RELATED.md).

Made by Alex Lopez with Claude agents, which wrote the code, ran the models on Nebius Token Factory and did the counting. [Other people's code](THIRD_PARTY.md) keeps its own licence, the rest is MIT.
