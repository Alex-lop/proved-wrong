# Does one question get you the program you meant?

[The rule](RULE.md) was public before the first counted call. The result comes here once it's counted, whatever it shows.

Another Claude session attacked the first version ([rule](RULE.v1.md), [script](run.v1.py), [hashes](frozen.v1.sha256)), and four things changed before any counted call: hidden tests can't leak through the question, a random question is the comparison, the five models are shown separately, and the rule says that "the program you get" is a stand-in.

`frozen.sha256` also names two things that aren't here. `sanitized-mbpp.json` is [Google's file](https://github.com/google-research/google-research/blob/master/mbpp/sanitized-mbpp.json), unchanged. `tool/` is this repo's own app, right after the commit "Count only settled calls as spent, and say who is asked and that up to 20 programs come back". `run.py` expects both in its folder. Its `ask` step goes through our own spending ledger, so it only runs on our Mac. `count` needs Docker.
