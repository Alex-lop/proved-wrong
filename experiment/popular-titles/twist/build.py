"""The 12 answers and the 12 control answers in mixed order (seed 1), and the count. python3 build.py list | python3 build.py count"""
import collections, json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); load = lambda f: json.load(open(f"{H}/{f}"))
def cases():
    C = []
    for t in load("../requests.json"):
        p = load(f"../test/asked/{t['id']}.json")
        if p["twist"]: C.append({"id": t["id"], "req": p["req"], "input": ", ".join(f"{a['name']} = {json.dumps(v, ensure_ascii=False)}" for a, v in zip(p["params"], p["tests"][p["twist"]["j"]])), "out": p["twist"]["out"]})
    assert len(C) == 12; C += load("controls.json"); random.Random(1).shuffle(C); return [{"n": n, **c} for n, c in enumerate(C, 1)]
if sys.argv[1] == "list":
    os.makedirs(H + "/judges", exist_ok=True); open(H + "/judges/cases.txt", "w").write("\n".join(f"Case {c['n']}\nrequest: {c['req']}\ninput: {c['input']}\nresult: {c['out']}\n" for c in cases())); open(H + "/judges/JUDGE.md", "w").write(open(H + "/JUDGE.md").read())
else:
    V = {x: {v["n"]: v for v in load(f"verdicts-{x}.json")} for x in "ab"}; C = cases(); assert all(sorted(v) == list(range(1, 25)) and all(set(w) >= {"words", "wanted"} and {w["words"], w["wanted"]} <= {"yes", "no"} for w in v.values()) for v in V.values())
    wrong = {x: [c["n"] for c in C if "right" in c and (v[c["n"]]["words"], v[c["n"]]["wanted"]) != ("yes", "yes") and c["right"] or "right" in c and not c["right"] and v[c["n"]]["words"] != "no"] for x, v in V.items()}; print("control answers wrong:", wrong); assert max(map(len, wrong.values())) <= 2, "that agent doesn't count (RULE.md)"
    N = collections.Counter()
    for c in C:
        if "right" in c: continue
        v = [(V[x][c["n"]]["words"], V[x][c["n"]]["wanted"]) for x in "ab"]; holds = [w == ("yes", "no") for w in v]; k = "holds up for both" if all(holds) else "for neither" if not any(holds) else "for one"; N[k] += 1
        print(f"\n{k.upper()}: {c['req']} | {c['input'][:90]} -> {c['out'][:80]}"); [print(f"   {x}: words {V[x][c['n']]['words']}, wanted {V[x][c['n']]['wanted']}: {V[x][c['n']].get('why', '')}") for x in "ab"]
    print("\n", dict(N))
