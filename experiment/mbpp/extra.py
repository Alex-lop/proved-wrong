"""The extra analysis in EXTRA.md: five tries from one model against one try from each of five."""
import collections, itertools, json, random, run
from proved_wrong import app, ask
import count2_run as c2
T = json.load(open("tasks.json"))["test"]; R = {r["id"]: r for r in json.load(open("test/results.json"))["tasks"]}
E = {t["id"]: json.load(open(f"test/{t['id']}.json"))["events"] for t in T}; I = {i: next((x["tests"] for x in e if x["type"] == "tests"), []) for i, e in E.items()}
right = dict(zip(E, run.solve([{"code": t["code"], "name": t["name"], "inputs": I[t["id"]]} for t in T]))); rows = []
def two(codes, i):
    a, b = c2.careful(codes, i), c2.careful(codes, i); return [y if y.count("!") < x.count("!") else x for x, y in zip(a, b)]
def one(outs, marks, idx, inputs, want, tests, memo):
    """The set of tries idx: do they disagree, and is the most common program right before and after one answer? The same steps as run.walk."""
    idx = sorted(i for i in idx if i is not None); key = tuple((tuple(outs[i]), tuple(marks[i])) for i in idx)
    if key not in memo:
        r = run.walk([outs[i] for i in idx], inputs, want, [marks[i] for i in idx], tests); live = [outs[i] for i in idx if any(x != "!" for x in outs[i])]
        memo[key] = (any(len({o[j] for o in live}) > 1 for j in range(len(inputs))), r["before"], r["after"])
    return memo[key]
for t in T:
    k = t["id"]; P = [x for x in E[k] if x["type"] == "program"]; outs = two([x["code"] for x in P], I[k]) if P else []; marks = R[k]["marks"]; memo = {}; tests = [x["args"] for x in t["tests"]]
    assert [x["model"] for x in P] == R[k]["models"]
    tries = {m: ([i for i, x in enumerate(P) if x["model"] == m] + [None] * n)[:n] for m, n in app.MODELS.items()}; f = lambda idx: one(outs, marks, idx, I[k], right[k], tests, memo)
    sets = {"gpt-oss-120b": [f(tries["openai/gpt-oss-120b"])], "Qwen3-30B": [f(tries["Qwen/Qwen3-30B-A3B-Instruct-2507"])], "mixed": [f(c) for c in itertools.product(*tries.values())]}
    row = {"id": k}
    for s, v in sets.items(): n = len(v); row[s] = {"disagree": sum(x[0] for x in v) / n, "before": sum(x[1] for x in v) / n, "after": sum(x[2] for x in v) / n, "up": sum(x[2] and not x[1] for x in v) / n, "down": sum(x[1] and not x[2] for x in v) / n}
    rows.append(row)
S = {s: {q: round(sum(r[s][q] for r in rows), 2) for q in ("disagree", "before", "after", "up", "down")} for s in ("gpt-oss-120b", "Qwen3-30B", "mixed")}
rng = random.Random(1); draws = [[rng.randrange(len(rows)) for _ in rows] for _ in range(10000)]
for s in ("gpt-oss-120b", "Qwen3-30B"):
    for q in ("disagree", "up", "after"):
        d = [r["mixed"][q] - r[s][q] for r in rows]; b = sorted(sum(d[i] for i in w) for w in draws); S[f"mixed minus {s}, {q}"] = [round(sum(d), 2), round(b[250], 2), round(b[9749], 2)]
json.dump({"summary": S, "tasks": rows}, open("test/extra.json", "w"), indent=1); print(json.dumps(S, indent=1))
