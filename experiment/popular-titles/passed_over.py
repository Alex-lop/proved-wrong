"""Looked at after counting: the titles with an ordinary input and two models behind each of two answers, where the tool's first question was about something else. Why?"""
import collections, json, run
look = run.load("test/look.json"); A, B = (set(run.load(f"test/ordinary-{x}.json")) for x in "ab"); O = {(x["id"], x["j"]) for x in look if "j" in x and x["n"] in A & B}
main = set(run.load("test/results.json")["MAIN, for"]); why = collections.defaultdict(list)
for t in run.requests("test"):
    p = run.load(f"test/asked/{t['id']}.json"); P = [(x["m"], [run.plain(o) for o in p["readings"][x["c"]]["out"]]) for x in p["programs"]]
    sent = next((x["order"] for x in run.load(f"test/raw/{t['id']}.json")["events"] if x["type"] == "order"), [])
    def two(j): d = collections.defaultdict(set); [d[o[j]].add(m) for m, o in P if o[j] != "!"]; return sum(len(m) > 1 for m in d.values()) > 1
    wide = lambda j: max(collections.Counter(o[j] for _, o in P).values()) <= .75 * len(P)
    good = [j for j in range(len(p["tests"])) if (p["id"], j) in O and two(j)]
    if not good or p["id"] in main: continue
    inside = [j for j in good if j in sent]
    why["left out of the order" if not inside else "in the order with a wide split, but a stranger input came first" if any(map(wide, inside)) else "fewer than a quarter of the programs differ on all of them"].append(p["req"])
for k, v in why.items(): print(len(v), k, v)
