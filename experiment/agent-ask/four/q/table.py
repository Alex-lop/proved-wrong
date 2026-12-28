import collections, glob, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); Q = json.load(open("sorted.json")); P = json.load(open("probe.json")); R = {r["name"]: r for r in (json.load(open(f)) for f in glob.glob("../runs/s[0-9][0-9].json"))}
for k, q in Q.items(): q["real"] = any(len(p["gave"]) > 1 for p in P.get(k, []))
G = ("plain", "ours", "both"); C = {g: collections.Counter(q["label"] for q in Q.values() if q["group"] == g) for g in G}
def row(name, f): print(f"{name:46}" + "".join(f"{f(g):>12}" for g in G))
row("", lambda g: g); row("questions in 9 talks", lambda g: sum(C[g].values()))
for l in ("wish", "again", "ordinary", "broken", "nothing", "unclear"): row(l, lambda g: C[g][l])
for l in ("ordinary", "broken"): row(f"  {l}: the 12 functions really differ", lambda g: sum(q["real"] for q in Q.values() if q["group"] == g and q["label"] == l))
row("idle (again + nothing)", lambda g: f"{C[g]['again'] + C[g]['nothing']} ({100 * (C[g]['again'] + C[g]['nothing']) // sum(C[g].values())}%)")
row("came with an example", lambda g: f"{sum(q['example'] for q in Q.values() if q['group'] == g)} ({100 * sum(q['example'] for q in Q.values() if q['group'] == g) // sum(C[g].values())}%)")
words = lambda r: sum(len(t["agent"].split()) for t in r["turns"] if "asked" in t)
row("words to read before the code, per talk", lambda g: round(sum(words(r) for r in R.values() if r["group"] == g) / 9)); row("replies to give, per talk", lambda g: round(sum(sum("asked" in t for t in r["turns"]) for r in R.values() if r["group"] == g) / 9, 1))
row("questions for each new wish", lambda g: round(sum(C[g].values()) / max(1, C[g]["wish"]), 1))
hit = lambda g: sum(q["label"] == "wish" or (q["label"] == "ordinary" and q["real"]) for q in Q.values() if q["group"] == g)
row("a new wish, or ordinary and really different", lambda g: f"{hit(g)} ({100 * hit(g) // sum(C[g].values())}%)")
row("touched a wish at all, repeats included", lambda g: sum(bool(p) for r in R.values() if r["group"] == g for t in r["turns"] for a in t.get("asked", []) for p in [a["points"]]))
row("idle questions per talk", lambda g: round((C[g]["again"] + C[g]["nothing"]) / 9, 1)); print()
for t in ("removeExtension", "joinNames", "overlaps"): row(f"{t}: idle of all", lambda g: f"{sum(q['label'] in ('again', 'nothing') for q in Q.values() if q['group'] == g and q['task'] == t)} of {sum(q['group'] == g and q['task'] == t for q in Q.values())}")
