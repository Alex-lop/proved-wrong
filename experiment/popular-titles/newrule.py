"""Chosen after counting, so this is not a test: which first question would these 50 titles get if the tool took the first input in its order with at least two models behind each of two answers?
Falls back to the tested rule if there's no such input."""
import collections, json, run
look = run.load("test/look.json"); A, B = (set(run.load(f"test/ordinary-{x}.json")) for x in "ab"); O = {(x["id"], x["j"]) for x in look if "j" in x and x["n"] in A & B}
main = set(run.load("test/results.json")["MAIN, for"]); hit, ordinary, moved = [], 0, []
for t in run.requests("test"):
    p = run.load(f"test/asked/{t['id']}.json")
    if p["first"] is None: continue
    P = [(x["m"], [run.plain(o) for o in p["readings"][x["c"]]["out"]]) for x in p["programs"]]
    def two(j): d = collections.defaultdict(set); [d[o[j]].add(m) for m, o in P if o[j] != "!"]; return sum(len(m) > 1 for m in d.values()) > 1
    q = next((j for j in p["order"] or [] if two(j)), p["first"]); ordinary += (p["id"], q) in O
    if (p["id"], q) in O and two(q): hit.append(p["id"])
    if q != p["first"]: moved.append(p["req"][:40])
print("first question on an ordinary input:", ordinary, "| with two models behind each of two answers:", len(hit), "| lost:", main - set(hit), "| new:", [i for i in hit if i not in main]); print(len(moved), "first questions change:", moved)
