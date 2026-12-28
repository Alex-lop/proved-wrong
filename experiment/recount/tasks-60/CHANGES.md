# Changes before the first call
- 02:45:13, 28 Dec 2026, with 0 replies on disk. The check on ten known programs failed on one: a program that gives every task to every worker came out BROKEN, not WRONG.
  Cause: Lean breaks printed lines after 120 characters, and the script reads one line. Now `run.py` asks Lean for one long line. A right answer here is at most 69 characters, so
  only wrong answers were ever affected. RULE.md, the prompts and the groups are unchanged. The old script is `run.before-fix.py`, its output `check-1.log`.
