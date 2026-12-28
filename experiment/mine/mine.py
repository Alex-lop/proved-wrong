"""See RULE.md.  python3 mine.py check | draw | read | run | count
draw: the 60 functions, no model.  read: one new Sonnet session for each, without tools.  run: every program in Docker, twice.  count: the numbers."""
import collections, concurrent.futures as cf, json, os, random, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); M = os.environ.get("MBPP", H + "/../mbpp"); sys.path.insert(0, M); HERE = os.getcwd(); os.chdir(M)
import run as mb, count2_run as c2
os.chdir(HERE); SEED = 20261228; load = lambda f: json.load(open(f)); TASKS = {t["id"]: t for t in load(M + "/tasks.json")["test"]}; MARKS = {r["id"]: r for r in load(M + "/test/results.json")["tasks"]}
def save(name, x): json.dump(x, open(f"{H}/{name}", "w"), indent=1, ensure_ascii=False)
def saved(i): E = load(f"{M}/test/{i}.json")["events"]; return next((e["tests"] for e in E if e["type"] == "tests"), []), [e for e in E if e["type"] == "program"]
def right(i, k): return all(MARKS[i]["marks"][k])
def text(v): return json.dumps(v, ensure_ascii=False)

def others(outs, models, k, share=.5, own=True, first=False):
    """The input to show for program k, or None: (input's number, the others' answer, how many gave it)."""
    rest = [i for i, o in enumerate(outs) if i != k and any(x != "!" for x in o) and (own or models[i] != models[k])]; best = None
    for j in range(len(outs[k])):
        n = collections.Counter(outs[i][j] for i in rest)
        if not n: return None
        out, c = n.most_common(1)[0]
        if out == "!" or out == outs[k][j] or c < share * len(rest) or len({models[i] for i in rest if outs[i][j] == out}) < 2: continue
        if first: return j, out, c
        if best is None or c > best[2]: best = (j, out, c)
    return best

def verdict(mine, should, truth):
    """mine, should: results as JSON text. truth: the task's own solution, or None. Gives (real mistake?, and the answer shown is right too?)"""
    real = truth is not None and not mb.same(mine, truth); return real, real and mb.same(should, truth)

def draw():
    r = random.Random(SEED); R = load(H + "/runs.json"); out = []
    for kind in (False, True):
        have = {i: [k for k, o in enumerate(R[str(i)]["outs"]) if right(i, k) is kind and any(x != "!" for x in o)] for i in sorted(TASKS)}
        out += [{"id": i, "k": r.choice(have[i]), "right": kind} for i in sorted(r.sample([i for i in have if have[i]], 30))]
    r.shuffle(out); save("sixty.json", out); print(len(out), "drawn, from", len({x["id"] for x in out}), "tasks")

def run():
    I = {i: saved(i) for i in TASKS}; truth = dict(zip(TASKS, mb.solve([{"code": t["code"], "name": t["name"], "inputs": I[i][0]} for i, t in TASKS.items()]))); R = {}
    for i in TASKS:
        tests, P = I[i]; a, b = ([c2.careful([p["code"] for p in P], tests) if P else [] for _ in range(2)])
        R[i] = {"inputs": tests, "truth": truth[i], "models": [p["model"] for p in P], "outs": [y if y.count("!") < x.count("!") else x for x, y in zip(a, b)]}
    save("runs.json", R); print(sum(len(r["outs"]) for r in R.values()), "programs run")

def reply(s):
    """The last line of JSON with "input" in it, or None."""
    for m in reversed(list(re.finditer(r'\{\s*"input"', s))):
        try: v, _ = json.JSONDecoder().raw_decode(s[m.start():]); return v if v["input"] is None or (isinstance(v["input"], list) and "should_be" in v) else None
        except ValueError: pass

def read():
    env = {k: v for k, v in os.environ.items() if not re.match("CLAUDE|ANTHROPIC|NEBIUS", k)}; d = tempfile.mkdtemp(); ask = open(H + "/prompt.txt").read()
    def one(n_x):
        n, x = n_x; f = f"{H}/readers/{n:02}.json"
        if os.path.exists(f): return
        t = TASKS[x["id"]]; q = ask.replace("{request}", t["request"]).replace("{params}", ", ".join(f"{p['name']} ({p['type']})" for p in t["params"])).replace("{code}", saved(x["id"])[1][x["k"]]["code"].strip()); tries = []
        for _ in range(2):
            try: r = subprocess.run(["claude", "-p", "--model", "claude-sonnet-5-6", "--setting-sources", "project", "--strict-mcp-config", "--tools", "", "--output-format", "json", "--no-session-persistence"], input=q, cwd=d, env=env, capture_output=True, text=True, timeout=400)
            except subprocess.TimeoutExpired: tries.append({"text": "", "note": "time ran out"}); continue
            try: j = json.loads(r.stdout); j = j if isinstance(j, dict) else j[-1]
            except ValueError: j = {"result": "", "note": (r.stdout + r.stderr)[:300]}
            tries.append({"text": j.get("result") or "", "models": list(j.get("modelUsage", {})), "turns": j.get("num_turns"), "note": j.get("note")})
            if reply(tries[-1]["text"]): break
        json.dump({"id": x["id"], "k": x["k"], "prompt": q, "tries": tries, "said": reply(tries[-1]["text"])}, open(f, "w"), indent=1, ensure_ascii=False); print(n, end=" ", flush=True)
    with cf.ThreadPoolExecutor(6) as pool: list(pool.map(one, enumerate(load(H + "/sixty.json"))))

def decide(C, D, up, down, p): return C["FOUND of 30"] > D["FOUND of 30"] and up > down and p < .05 and C["FALSE ALARMS of 30"] <= D["FALSE ALARMS of 30"]
def rate(rows): return round(100 * sum(sum(v) / len(v) for v in rows.values()) / len(rows), 1) if rows else None
def count():
    R, X = load(H + "/runs.json"), load(H + "/sixty.json"); S = {}
    for name, how in (("comparing", {}), ("without programs from the same model", {"own": False}), ("the lead's first suggestion", {"share": 0, "first": True})):
        c = {k: collections.defaultdict(list) for k in ("wrong: alarm", "wrong: real mistake", "wrong: and the others are right", "right: alarm", "right: but the solution differs from yours there")}; dead = 0
        for i in TASKS:
            r = R[str(i)]
            for k, o in enumerate(r["outs"]):
                if all(x == "!" for x in o): dead += 1; continue
                s = others(r["outs"], r["models"], k, **how); real, strict = verdict(o[s[0]], s[1], r["truth"][s[0]]) if s else (False, False)
                if right(i, k): c["right: alarm"][i].append(bool(s)); c["right: but the solution differs from yours there"][i].append(real)
                else: c["wrong: alarm"][i].append(bool(s)); c["wrong: real mistake"][i].append(real); c["wrong: and the others are right"][i].append(strict)
        S["all programs, " + name] = {**{k: {"programs": f"{sum(map(sum, v.values()))} of {sum(map(len, v.values()))}", "average over tasks, %": rate(v), "tasks": len(v)} for k, v in c.items()}, "left out, crash on every input": dead}
    said = [load(f"{H}/readers/{n:02}.json")["said"] or {"input": None} for n in range(len(X))]
    fits = lambda x, s: s["input"] is not None and len(s["input"]) == len(TASKS[x["id"]]["params"]); G = [(n, x) for n, x in enumerate(X) if fits(x, said[n])]
    truth = {n: t[0] for (n, _), t in zip(G, mb.solve([{"code": TASKS[x["id"]]["code"], "name": TASKS[x["id"]]["name"], "inputs": [said[n]["input"]]} for n, x in G]))}
    mine = {n: min((c2.careful([saved(x["id"])[1][x["k"]]["code"]], [said[n]["input"]])[0][0] for _ in range(2)), key=lambda o: o == "!") for n, x in G}; rows = []
    for n, x in enumerate(X):
        r = R[str(x["id"])]; row = {**x, "n": n, "request": TASKS[x["id"]]["request"], "model": r["models"][x["k"]]}
        for name, how in (("comparing", {}), ("other models only", {"own": False}), ("lead", {"share": 0, "first": True})):
            s = others(r["outs"], r["models"], x["k"], **how); j = s and s[0]; o = s and r["outs"][x["k"]][j]; real, strict = verdict(o, s[1], r["truth"][j]) if s else (False, False)
            row[name] = {"alarm": bool(s), "real": real, "strict": strict, **({"input": r["inputs"][j], "yours": o, "should_be": s[1], "solution": r["truth"][j], "others": s[2]} if s else {})}
        a = said[n]["input"] is not None; real, strict = verdict(mine[n], text(said[n]["should_be"]), truth[n]) if n in mine else (False, False)
        row["reading"] = {"alarm": a, "real": real, "strict": strict, **({"input": said[n]["input"], "yours": mine.get(n), "should_be": text(said[n]["should_be"]), "solution": truth.get(n)} if a else {})}; rows.append(row)
    bad, good = [r for r in rows if not r["right"]], [r for r in rows if r["right"]]
    for w in ("comparing", "reading", "other models only", "lead"):
        S["the 60, " + w] = {"FOUND of 30": sum(r[w]["real"] for r in bad), "and shows the right answer": sum(r[w]["strict"] for r in bad), "alarm on a wrong one": sum(r[w]["alarm"] for r in bad), "FALSE ALARMS of 30": sum(r[w]["alarm"] for r in good), "of these the solution differs, too": sum(r[w]["real"] for r in good)}
    ok = lambda r, w: not r[w]["alarm"] if r["right"] else r[w]["real"]
    for w in ("comparing", "reading", "other models only", "lead"): S["the 60, " + w]["HANDLED RIGHT of 60"] = sum(ok(r, w) for r in rows)
    only = lambda a, b, of: [r["n"] for r in of if ok(r, a) and not ok(r, b)]; C, D = S["the 60, comparing"], S["the 60, reading"]
    S["mistakes only comparing found"], S["mistakes only reading found"] = only("comparing", "reading", bad), only("reading", "comparing", bad)
    up, down = only("comparing", "reading", rows), only("reading", "comparing", rows); p = mb.mcnemar(len(up), len(down)); S["only comparing right"], S["only reading right"], S["p"] = len(up), len(down), p
    share = [sum(verdict(o, "!", t)[0] for o, t in zip(R[str(r["id"])]["outs"][r["k"]], R[str(r["id"])]["truth"])) / len(R[str(r["id"])]["inputs"]) for r in bad]; S["a random input would find, of 30"] = round(sum(share), 1)
    S["BUILD IT"] = decide(C, D, len(up), len(down), p)
    save("results.json", {"summary": S, "rows": rows}); print(json.dumps(S, indent=1, ensure_ascii=False))

def check():
    m = ["a", "a", "b", "b", "c"]; o = [["1", "9"], ["1", "2"], ["1", "2"], ["1", "2"], ["1", "3"]]
    assert others(o, m, 0) == (1, "2", 3) and others(o, m, 1) is None and others(o, m, 4) == (1, "2", 3)
    assert others(o, m, 0, own=False) is None and others(o, ["a", "a", "b", "c", "c"], 0, own=False) == (1, "2", 2)  # without a's other program: once only b is behind it, once b and c
    assert others([["1"], ["2"], ["2"]], ["a", "b", "b"], 0) is None                         # only one model behind it
    assert others([["1"], ["!"], ["!"]], ["a", "b", "c"], 0) is None                         # a crash isn't an answer; dead programs don't count
    assert others([["!", "1"], ["2", "1"], ["2", "1"]], ["a", "b", "c"], 0) == (0, "2", 2)   # but if yours crashes there, that's an alarm
    q = [["1", "1"], ["2", "2"], ["2", "2"], ["3", "2"], ["4", "2"], ["5", "2"]]; n = list("abcdef"); assert others(q, n, 0) == (1, "2", 5) and others(q, n, 0, share=0, first=True) == (0, "2", 2) # two of five is less than half
    assert others([["1", "1"], ["2", "2"], ["2", "2"]], ["a", "b", "c"], 0)[0] == 0          # a tie goes to the first
    assert verdict("1", "2", "2") == (True, True) and verdict("1", "3", "2") == (True, False) and verdict("2", "3", "2") == (False, False) and verdict("1", "2", None) == (False, False) and verdict("0.30000000000000004", "0.3", "0.3") == (False, False) and verdict("!", "2", "2") == (True, True)
    assert reply('x {"input": [1]} y\n{"input": [[1, 2], "a"], "should_be": {"b": 1}}') == {"input": [[1, 2], "a"], "should_be": {"b": 1}} and reply('{"input": null}') == {"input": None} and reply("none") is None and reply('{"input": 3, "should_be": 1}') is None
    d = lambda f, g, a, b, u, v: decide({"FOUND of 30": f, "FALSE ALARMS of 30": a}, {"FOUND of 30": g, "FALSE ALARMS of 30": b}, u, v, mb.mcnemar(u, v))
    assert d(20, 14, 3, 3, 6, 0) and not d(20, 15, 3, 3, 5, 0) and not d(20, 14, 4, 3, 9, 0) and not d(14, 14, 0, 9, 9, 0)
    print("ok")
if __name__ == "__main__": {"check": check, "draw": draw, "read": read, "run": run, "count": count}[sys.argv[1]]()
