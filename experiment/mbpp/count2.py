"""run.py count, except that a program that takes the container down counts as crashed and no longer takes the others with it. See NOTES.md."""
import json, sys, run
from proved_wrong import ask
whole, alone = ask.run, []
def careful(codes, tests):
    try: return whole(codes, tests)
    except SystemExit:
        out = []
        for k, c in enumerate(codes):
            try: out += whole([c], tests)
            except SystemExit: out.append(["!"] * len(tests)); alone.append(k)
        return out
ask.run = careful; run.count(sys.argv[1])
print("programs that took their own container down, counted as crashed:", alone)
R = json.load(open(f"{run.HERE}/{sys.argv[1]}/results.json"))["tasks"]
for b, a in (("before", "after"), ("before_all_tests", "after_all_tests")): X = [r for r in R if r["id"] != 265]; print("if task 265 counts as failed:", b, sum(r[b] for r in X), a, sum(r[a] for r in X))
