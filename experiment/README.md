# The experiments behind the page

These are the tests behind the numbers on the page and in the main README, each with its rule and what the models replied. Open a folder to see what came out and how to count it again. None of that needs a key, but some of it needs Docker.

| Folder | What we wanted to know |
|---|---|
| [`recount/`](recount) | Does asking for a proof make a model write a program where one person pays everything? How we counted is in [`COUNTING.md`](COUNTING.md). |
| [`wrong-on-purpose/`](wrong-on-purpose) | Can a model give an answer that keeps to your words and still isn't what you meant? |
| [`meant/`](meant) | Where do the sentences on the page come from that say what a request left out? |
| [`mbpp/`](mbpp) | Does one question from the tool get you the right program more often? |
| [`popular-titles/`](popular-titles) | Does the tool have something to ask about popular Stack Overflow titles? |
| [`agent-ask/`](agent-ask) | Is our tool better than simply telling a coding agent to ask? |
| [`notes/`](notes) | What did the models write to themselves before they answered? |
| [`mine/`](mine) | You already have a function from an AI. Do 19 others show you its mistake? |
| [`pictures/`](pictures/RESULTS.md) | Can a model read the result you meant from a picture? |
| [`nebius/`](nebius/RESULTS.md) | Do specs that a model writes for real functions let other answers through? We call this one the board. Its rules are in [`RULES.md`](RULES.md). |

The board uses three more folders: [`lead/`](lead) has the functions, [`lean/`](lean) checks the proofs, and [`skeptic/`](skeptic) has the question for an AI judge. [`FREEZE.sha256`](FREEZE.sha256) has the hashes of the board's files from before its first run. [`bill-runs.json`](bill-runs.json) has the runs around the one at the top of the page, which [`COUNTING.md`](COUNTING.md) explains.
