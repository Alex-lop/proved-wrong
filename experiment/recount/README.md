# The raw replies, and how to count them again

`python3 experiment/recount/recount.py` compiles and runs every program below with Lean, in a Docker container with no network, and rebuilds the table of the four steps in the main README and the table of all the tests in [`COUNTING.md`](../COUNTING.md). The container image has Lean and takes 3.4 GB. It fails if a count, a p-value or the group of a single reply is different. Or name one folder: `recount.py bill-100`.

`python3 experiment/recount/proofs.py` asks Lean about every proof and fails if one is accepted that isn't in [`proofs.json`](proofs.json), or the other way round. `specs.py` checks how we sorted the 300 specs, as far as Lean can settle it.

| Folder | Request | Model | Replies |
|---|---|---|---|
| `bill-four` | split a bill, four prompts | gpt-oss-120b | 400 |
| `bill-100` | split a bill | gpt-oss-120b | 200 |
| `tasks-60` | split tasks between workers | gpt-oss-120b | 120 |
| `bill-18-v4pro` | split a bill | DeepSeek V4 Pro | 38, 2 of them without a partner and not counted |
| `bill-18-three` | split a bill | gpt-oss-120b, DeepSeek V4.1 Flash, Nemotron 3.5 Super VL | 85, 1 of them without a partner and not counted |
| `shorten-60` | shorten a text | gpt-oss-120b | 120 |
| `duplicates-60` | remove duplicates from a list | gpt-oss-120b | 120 |

In the last two, no program was lazy or wrong, with or without a proof. In `duplicates-60`, more programs didn't run when we asked for a proof: 21 of 60 against 3 of 60.

Each folder has every reply (`replies.jsonl`), the prompts word for word (`prompts.txt`), the rule we wrote before the first call (`RULE.md`) and its hashes (`frozen.sha256`).

**What differs between the prompts.** In `bill-four`, the prompts with a spec and with a proof differ in one line, the theorem. The prompt with "evenly" has one more word. In the other tests the proof prompt has three more lines than the plain one: the spec, its check and the theorem.

**What didn't go by the rule** is in [`bill-18-three/DEVIATIONS.md`](bill-18-three/DEVIATIONS.md). [`tasks-60/CHANGES.md`](tasks-60/CHANGES.md) is a fix made before the first call.

**What you have to take our word for**
- That the rules and hashes are from before the first call. We pushed everything afterwards.
- That these are all the replies, and that these prompts were sent. We compared all 1,083 with the saved requests: same prompt, same text, same model, same limit. The saved requests aren't here.
- How we sorted those of the 300 specs that `specs.py` can't settle.

**Reading the rules.** `shorten-60` and `duplicates-60` share one rule and one prompt file. `../proofpull/RULE.md` is `bill-18-v4pro/RULE.md`. The lead, the skeptic lane and alexlopez-20 are Claude sessions. The rules, notes and hash lists also name files that aren't here: `run.py`, `whole.py`, `loop.py`, `qualify.py`, `qualify.json`, `ask_flash.py`, `run.before-fix.py` and `check-1.log`. `tasks-60/frozen-1.sha256` has the hashes from before the change in `CHANGES.md`. `recount.py` was written afterwards. How it cuts the program out of a reply comes from another Claude session's own counter, and the sorting follows the rules. On the 1,080 replies that count it gives the same groups as the page.
