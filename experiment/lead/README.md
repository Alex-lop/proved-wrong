# The functions for the board

Small JavaScript functions from other people's open-source projects, for models to rewrite in Lean with a spec. Two models got the 12 in `blind/`. One model worked through the picked ones in `functions/` until the money ended, after 16 of 32. There's nothing to run in here: the scripts in [`../nebius`](../nebius) read these files.

- **`blind/`**: 12 functions from the npm package locutus, chosen by a rule before we opened it. `INDEX.json` lists the files we looked at and why we skipped the others. Not everything in there was unseen: before the freeze, the session that wrote the runner had read three files of `addslashes` and run a format check on the blind functions.
- **`functions/`**: 32 that we picked because the obvious spec forgets something, and `split-the-bill`, our worked example. `PICKED.json` has their order.

Each folder has the project's own code (`original.js`) with its licence, the inputs we tried (`gen.js`), a small file that calls the function (`adapter.js`), and what we fixed before the first run (`function.json`): which inputs are valid and what counts as the same answer.

How the two sets were chosen is in [`../RULES.md`](../RULES.md), what came out in [`../nebius/RESULTS.md`](../nebius/RESULTS.md), and who wrote the code in [`THIRD_PARTY.md`](../../THIRD_PARTY.md).
