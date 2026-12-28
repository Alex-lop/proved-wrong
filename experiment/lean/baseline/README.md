# Random testing found as much as our free attacks

Counted 28 Dec 2026, 04:48 to 05:19, by the rule in `BASELINE.md` (sha256 a6d8702775b66990…, fixed at 02:27, unchanged). The rule says to publish
this whatever it says. Three groups, never added up. "1 of 9" means that the method ran on 9 Specs and found another accepted answer for 1.

| First Specs of | Ours, free | R1, random answers | R2, Plausible, as many tests as ours | R3, Plausible, default |
|---|---|---|---|---|
| DeepSeek-V4-Pro, blind functions | 1 of 10 | 1 of 10 | 1 of 9 | 1 of 10 |
| DeepSeek-V4.1-Flash, blind functions | 0 of 10 | 0 of 10 | 0 of 9 | 0 of 10 |
| DeepSeek-V4.1-Flash, picked functions | 0 of 15 | 0 of 10 | 0 of 9 | 0 of 13 |

All five seeds gave the same count everywhere.

- **The one find is the same for all four:** `hex2bin` by DeepSeek-V4-Pro. Random answers hit it on the first try.
- **So we can't say that our free attacks find more than random testing.** With one find in all, we can't say that they're equally good either.
- **Couldn't run** means the limit of 60 seconds per Spec and method, on a Mac that was busy with other jobs. R1: 5 picked. R2: 6 picked, and `implode`
  for both models. R3: 2 picked. The results of ours come from the board runs, which have their own limits. Plausible also gave up once, for one seed
  of `cron-range-expand`.
- **Left out by the rule:** the model's own attack. It costs money and only runs when the free attacks find nothing.
- **Which runs:** all 39 that were finished at 04:47:59, and `addslashes` with V4.1-Flash, whose Spec was attacked before the run stopped in the proof
  step because of a fault of ours. 5 of these 40 have no Spec that was attacked. Hashes and times: `TAKEN.txt`. For 15 of them,
  the published file has one more field, `not_reached`, so its hash is another one. The Specs are the same, and `baseline-table.py` checks that.

**The table again,** from the saved counts, with only Python: `python3 baseline-table.py`. It also lists every Spec that couldn't be tested.

**To repeat the count** you need Docker with our image (`docker build -t airtight-lean:4.36.0 experiment/lean/tool`) and Plausible: the `git clone` line in
`build-plausible.sh`, then `sh build-plausible.sh`. Then `python3 baseline.py ../../nebius/runs new-count.json`. It took us about 30 minutes and needs no key.
The published `baseline.py` differs from the one that counted in one line: where it looks for Plausible.
