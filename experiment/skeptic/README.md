# The question for an AI judge

When a spec lets another answer through, that answer is different from the original's, but is it wrong? `blind_judge.py` writes that question for a fresh AI session, which sees the project's documentation, the input and both answers in random order. It doesn't see which answer is the original's.

`DOCS.tsv` has the address and the hash of each documentation page. We didn't copy the pages here, so the script doesn't run from this repo. The rule for it is in [`../RULES.md`](../RULES.md).
