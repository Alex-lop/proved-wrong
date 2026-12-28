# Does the tool have something to ask about popular Stack Overflow titles?

**For 5 of 50 popular Stack Overflow titles, the tool's first question was about an input people would really use, with at least two models behind each of two answers.** For 17 it had nothing to ask. Two AI agents judged the inputs, without seeing the answers.

| | of 50 titles |
|---|---|
| nothing to ask | 17 |
| asked something | 33 |
| first question on an ordinary input | 7 |
| **the same, with two models behind each of two answers (main number)** | **5** |
| the programs disagreed on any ordinary input | 23 |
| the same, with two models behind each of two answers | 13 |
| first question only about a crash | 4 |
| failed, or not run | 0 |

Some titles ask for nearly the same thing. Counting each of those once, it's 5 of 42.

**The five questions**

| title, shortened | what it left open |
|---|---|
| remove a specific item from an array | every 2 from `[1, 2, 3, 2, 4]`, or only the first? |
| convert a string to boolean | is `"yes"` true? |
| merge properties of two JavaScript objects | merge nested objects as well? |
| Detecting an undefined object property | does `true` mean it's there, or it's missing? |
| JavaScript equivalent to printf/String.Format | are the values given as a list? |

- **In 8 titles the tool passed over an ordinary input** with two models behind each of two answers. In 4, fewer than a quarter of the programs differed on any such input, and the tool skips those. In 2, its order put a stranger input first. In 2, its order had left the ordinary one out as unusual. We looked at this after counting (`passed_over.py`).
- **5 of 50 is the number for the version we tested.** Afterwards we chose another rule for the tool's first question: the first input in its order with at least two models behind each of two answers. On these same saved runs that would give 9. That isn't a test: we tried three rules on these 50 titles and took the best (the others gave 8 and 7), and the new rule asks for just what the main number counts (`newrule.py`).
- **This doesn't show that a question helps anyone.** [RULE.md](RULE.md) says what else it can't show.
- **The readers** agreed on 312 of 330 inputs. Neither got any of the 20 control lines wrong. Those lines catch a reader who says yes to everything, not one who is a little too generous.
- **Answers that are wrong on purpose:** for 12 titles the tool found one that no program had given. Two fresh AI agents judged them by a rule written beforehand ([twist/RULE.md](twist/RULE.md)). All 12 keep to the words, but only 7 are answers nobody would want. Four of the others are a reading some people do want: two sort in descending order, one ignores upper and lower case, and in one the first object wins when merging. The fifth is simply right: a quoted email address that the standard allows and all 20 programs refused.

[The rule](RULE.md) was public at 04:59:09 on 28 December 2026, and the first counted call went out at 04:59:22. Two Claude sessions counted with separate code and agree on every number in the table. The 2,502 counted calls cost $0.35.

## Files

- `test/asked/<id>.json`: every program and every result for one title. `test/raw/<id>.json`: what the tool got back from the models. The single calls aren't here, so `test-raw.sha256` names files you won't find.
- `test/look.txt`: what the readers saw. `test/ordinary-a.raw.txt` and `test/ordinary-b.raw.txt`: their replies.
- `test-built.sha256` and `test-readers.sha256`: hashes of the results, of what the readers saw and of what they answered.
- `twist/`: the check of the answers that are wrong on purpose. `verdicts-a.raw.txt` and `verdicts-b.raw.txt` are the two agents' replies, `before.sha256` has the hashes from before they judged.
- `python3 run.py count test` counts again, without Docker and without a key. It needs this repo's `proved_wrong/` and `docs/` at the commit named in `frozen.sha256`, in a folder called `tool/`. `freeze.sh` shows how we put them there.

The titles are from [Stack Overflow](https://stackoverflow.com), CC BY-SA. Each file names the author and links to the question.
