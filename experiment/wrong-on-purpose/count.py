"""Counts both numbers again from the files next to this one: python3 experiment/wrong-on-purpose/count.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda name: json.load(open(os.path.join(HERE, name), encoding="utf-8"))

# 1. The three readers, by the rule in RULE.md
key, run = load("key.json"), load("run.json")["requests"]
readers = {r["reader"]: {a["id"]: (a["q1"] == "yes", a["q2"] == "yes") for a in r["answers"]} for r in load("readers.json")}
want = {"normal": lambda fits, meant: fits and meant, "breaks": lambda fits, meant: not fits, "shown": lambda fits, meant: fits and not meant}
ok = {(request, kind): sum(want[kind](*r[i]) for r in readers.values()) for i, (request, kind) in key.items()}
passed = [q for (q, kind), n in ok.items() if kind == "shown" and n >= 2]
for r in run:
    s = r["shown"]
    print(f"{r['req']:42}", f"{ok[r['req'], 'shown']} of 3 readers: " + s["text"].replace("\n", ", ") if s else "nothing to show")
right = sum(n >= 2 for (_, kind), n in ok.items() if kind != "shown")
print(f"passed: {len(passed)} of {len(run)}, controls right: {right} of {sum(kind != 'shown' for _, kind in ok)}")

# 2. The bill without a proof: does a program split every ordinary bill evenly, to the cent?
def even(tests, out):
    for (cents, n), o in zip(tests, out):
        if cents >= 0 and n > 0:
            try: shares = json.loads(o)
            except ValueError: return False
            if len(shares) != n or sum(shares) != cents or max(shares) - min(shares) > 1: return False
    return True
first, second = load("bill-first-run.json")[0], run[0]
a = [even([t["args"] for t in first["tests"]], p["out"]) for p in first["programs"]]
b = [even(second["tests"], o) for o in second["out"]]
print(f"the bill, split evenly: {sum(a)} of {len(a)} and {sum(b)} of {len(b)}, together {sum(a + b)} of {len(a + b)}")
assert (len(passed), right, sum(a + b), len(a + b)) == (6, 18, 39, 40), "not what the README says"
