"""Does one question get you the program you meant? See RULE.md.
    python3 run.py pick                 the tasks, from sanitized-mbpp.json (needs Docker: the authors' solutions run once, on their own tests)
    python3 run.py check                known cases through the counting code, no calls
    python3 run.py ask test|practice    asks the models (costs money)
    python3 run.py count test|practice  runs all programs in Docker and counts
"""
import ast, collections, concurrent.futures, copy, hashlib, json, math, os, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/tool")
from proved_wrong import app, ask
CAP, WHO = 0.40, "mbpp"
SPLIT = {"test": (11, 510, 100), "practice": (601, 974, 4)}  # MBPP's own split by task id, and how many we take
JS_WORDS = set("arguments await break case catch class const continue debugger default delete do else enum eval export extends finally for function if implements import in instanceof interface let new null package private protected public return static super switch this throw try typeof var void while with yield true false f".split())

# ---- the tasks
def fits(v):
    """Can it be written as JSON, and does JavaScript read the same value back?"""
    if v is None or isinstance(v, (bool, str)): return True
    if isinstance(v, (int, float)): return math.isfinite(v) and abs(v) <= 2 ** 53
    if isinstance(v, list): return all(map(fits, v))
    return isinstance(v, dict) and all(isinstance(k, str) and fits(x) for k, x in v.items())

def kind(vs):
    return "string" if all(isinstance(v, str) for v in vs) else "boolean" if all(isinstance(v, bool) for v in vs) else \
           "number" if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vs) else "json"

def task(t):
    """None if a test isn't `assert f(plain values) == plain value`, or a value doesn't fit."""
    tests, names = [], set()
    try:
        for s in t["test_list"]:
            a = ast.parse(s.strip()).body[0].test
            if not (isinstance(a, ast.Compare) and len(a.ops) == 1 and isinstance(a.ops[0], ast.Eq) and isinstance(a.left, ast.Call) and not a.left.keywords): return None
            tests.append({"args": [ast.literal_eval(x) for x in a.left.args], "want": ast.literal_eval(a.comparators[0])}); names.add(a.left.func.id)
        name, = names; n, = {len(x["args"]) for x in tests}
        params = [a.arg for d in ast.parse(t["code"]).body if isinstance(d, ast.FunctionDef) and d.name == name for a in d.args.args][:n]
    except (ValueError, SyntaxError, AttributeError): return None
    request = re.sub(r"^Write a (python )?function to ", "", t["prompt"].strip()).replace("python function", "function").rstrip(". ")
    if not (0 < n < 6 and len(params) == n and all(re.fullmatch(r"[A-Za-z_]\w{0,30}", p) for p in params) and 2 < len(request) <= 300 and all(fits(x) for x in tests)): return None
    return {"id": t["task_id"], "request": request, "params": [{"name": p + "_" * (p in JS_WORDS), "type": kind([x["args"][i] for x in tests])} for i, p in enumerate(params)],
            "tests": tests, "name": name, "code": "\n".join([*t["test_imports"], t["code"]])}

# ---- the authors' solutions, in Docker without network: 2 seconds for each input
SOLVER = r"""
import json, os, resource, signal, sys
def stop(*a): raise TimeoutError
signal.signal(signal.SIGALRM, stop); out = []
for job in json.load(sys.stdin):
    r, w = os.pipe()
    if not os.fork():
        os.close(r); resource.setrlimit(resource.RLIMIT_AS, (600 << 20,) * 2); keep = os.fdopen(w, "w"); sys.stdout = sys.stderr = open(os.devnull, "w"); got = []; ns = {"__name__": "x"}
        try: signal.alarm(5); exec(job["code"], ns)
        except BaseException: pass
        for args in job["inputs"]:
            try: signal.alarm(2); v = ns[job["name"]](*args); s = json.dumps(v, allow_nan=False); signal.alarm(0); got.append(s if len(s) < 5000 else None)
            except BaseException: signal.alarm(0); got.append(None)
        json.dump(got, keep); keep.close(); os._exit(0)
    os.close(w); s = os.fdopen(r).read(); os.wait(); out.append(json.loads(s) if s else [None] * len(job["inputs"]))
print(json.dumps(out))
"""
def solve(jobs):
    """For each job, the author's result for each input as JSON text, or None if it crashed, took too long or isn't JSON."""
    p = subprocess.run(["docker", "run", "--rm", "-i", "--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--user", "65534:65534",
                        "--memory", "1g", "--memory-swap", "1g", "--pids-limit", "64", "python:3.12-slim", "python3", "-c", SOLVER], input=json.dumps(jobs).encode(), capture_output=True, timeout=900)
    if p.returncode: sys.exit("the authors' solutions didn't run: " + p.stderr.decode()[-500:])
    return json.loads(p.stdout)

def same(out, want):
    """out: what a program returned, as JSON text. Numbers may differ in the ninth digit; `undefined` counts as null."""
    if out == "!" or want is None: return False
    def eq(a, b):
        if isinstance(a, bool) or isinstance(b, bool): return a is b
        if isinstance(a, (int, float)) and isinstance(b, (int, float)): return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
        if type(a) is not type(b): return False
        if isinstance(a, list): return len(a) == len(b) and all(map(eq, a, b))
        return a.keys() == b.keys() and all(eq(a[k], b[k]) for k in a) if isinstance(a, dict) else a == b
    return eq(None if out == "undefined" else json.loads(out), json.loads(want))

def pick():
    raw = open(HERE + "/sanitized-mbpp.json", "rb").read(); T = [x for x in map(task, sorted(json.loads(raw), key=lambda t: t["task_id"])) if x]; fit = len(T)
    good = solve([{"code": t["code"], "name": t["name"], "inputs": [x["args"] for x in t["tests"]]} for t in T])
    T = [t for t, g in zip(T, good) if all(same(o if o is not None else "!", json.dumps(x["want"])) for o, x in zip(g, t["tests"]))]
    T = [t for i, t in enumerate(T) if t["request"] not in {x["request"] for x in T[:i]}]  # the app keeps its inputs by request, so the same words twice would be one task
    out = {s: [t for t in T if lo <= t["id"] <= hi][:n] for s, (lo, hi, n) in SPLIT.items()}
    json.dump(out, open(HERE + "/tasks.json", "w"), indent=1, ensure_ascii=False); print(f"{fit} fit, {len(T)} of them pass their own tests here and have words of their own,", {s: [len(v), v[0]["id"], v[-1]["id"]] for s, v in out.items()})

# ---- asking, with the app's own code
class Ledger:
    """What the app sees as its Token Factory client: the shared ledger, our own cap, and every reply saved."""
    def __init__(self, folder):
        sys.path.insert(0, os.path.expanduser("~/Desktop/crew/tonight/lab/nebius")); import nebius
        self.real, self.folder, self.booked, self.lock = nebius, folder, 0.0, threading.Lock()
        self.HardStop, self.NebiusError, self.LEDGER, self.HARD_STOP = nebius.HardStop, nebius.NebiusError, nebius.LEDGER, CAP
        last = {}
        for line in open(nebius.LEDGER): e = json.loads(line); last[e["id"]] = e
        self.booked = sum(e["cost"] for e in last.values() if e["who"] == WHO)
    def spent(self): return self.booked
    def chat(self, model, messages, max_tokens, **k):
        p = self.real.price(model); worst = (len(json.dumps([messages, k], default=str).encode()) * p["in"] + max_tokens * p["out"]) / 1e6; cost = worst
        with self.lock:
            if self.booked + worst > CAP: raise self.HardStop("our own cap")
            self.booked += worst
        try: r = self.real.chat(model, messages, max_tokens, **{**k, "who": WHO, "save_dir": self.folder}); cost = r["cost"]; return r
        except self.NebiusError as e:
            if re.match(r"HTTP (4\d\d|503|529)", str(e)): cost = 0.0
            raise
        finally:
            with self.lock: self.booked += cost - worst

def patch(tasks):
    """The only change to the tool: the parameters are MBPP's."""
    fixed, ask0, shape0 = {t["request"]: t["params"] for t in tasks}, app.ask, app.shape; first = {app.SIGNATURE % r: p for r, p in fixed.items()}
    def ask1(model, prompt, *a):
        if prompt in first: prompt += "\n\nThe function already has its parameters, in this order: " + json.dumps(first[prompt]) + "\nUse exactly these."
        return ask0(model, prompt, *a)
    def shape1(request):
        s, params = shape0(request), fixed[request]
        if len(s["params"]) != len(params): raise app.Plain("The model used other parameters.")
        return {"tests": s["tests"], "params": params, "sig": f'function f({", ".join(p["name"] for p in params)})  // {"; ".join(p["name"] + ": " + p["type"] for p in params)}; returns ' + s["sig"].split("; returns ", 1)[1]}
    app.ask, app.shape = ask1, shape1

def collect(split):
    T = json.load(open(HERE + "/tasks.json"))[split]; folder = f"{HERE}/{split}"; os.makedirs(folder + "/calls", exist_ok=True); app.nebius = Ledger(folder + "/calls"); patch(T)
    assert len({t["request"] for t in T}) == len(T), "two tasks with the same request"
    def one(t):
        f = f"{folder}/{t['id']}.json"
        if os.path.exists(f): return
        t0 = time.time(); e = [x for x in app.guarded(app.meant(t["request"], [])) if x["type"] != "cost"]
        json.dump({"id": t["id"], "started": time.strftime("%H:%M:%S", time.localtime(t0)), "seconds": round(time.time() - t0, 1), "events": e}, open(f + ".tmp", "w"), indent=1, ensure_ascii=False); os.replace(f + ".tmp", f)
        print(t["id"], collections.Counter(x["type"] for x in e).get("program", 0), "programs", e[-1].get("message", ""), f"${app.nebius.booked:.4f}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool: list(pool.map(one, T))

# ---- counting
def common(programs, live):
    """The first program with the most common behaviour. A tie goes to the behaviour that came back first."""
    n = collections.Counter(tuple(programs[i]) for i in live); best = max(n.values()) if n else 0
    return next((i for i in live if n[tuple(programs[i])] == best), None)

def answer(programs, live, j, right):
    """What one answer on input j leaves, and what was picked."""
    hit = next((out for out, _ in collections.Counter(programs[i][j] for i in live).most_common() if same(out, right[j])), None)
    if hit: return [i for i in live if programs[i][j] == hit], hit
    return live, "doesn't matter" if right[j] is None else "none of these"  # the most common program stays the same: not helped

def walk(programs, inputs, right, marks, tests):
    """programs: one list of results per program, in the order they came back. right: the author's result for each input. marks[program][test]: passed? tests: MBPP's inputs."""
    start = live = [i for i, o in enumerate(programs) if any(x != "!" for x in o)]; skipped, steps, after = set(), [], None
    while live and (q := ask.question([programs[i] for i in live], inputs, skipped)):
        j, groups = q; live, picked = answer(programs, live, j, right); steps.append({"input": inputs[j], "shown": groups, "right": right[j], "picked": picked}); after = live if after is None else after
        if picked == "none of these": break  # every program left is wrong here, so more questions can't help
        if picked == "doesn't matter": skipped.add(j)
    def ok(live, *asked):
        """Does the most common program pass? A test on an input the author was asked about doesn't count."""
        left = [k for k, t in enumerate(tests) if not any(same(json.dumps(t), json.dumps(a)) for a in asked)]; assert left, "no test left"
        return bool(live) and all(marks[common(programs, live)][k] for k in left)
    first = [x["input"] for x in steps[:1]]; after = start if after is None else after; r = {"steps": steps, "test_was_asked": len(tests) - sum(not any(same(json.dumps(t), json.dumps(a)) for a in first) for t in tests)}
    r.update(before=ok(start, *first), after=ok(after, *first), before_all_tests=ok(start), after_all_tests=ok(after), end_all_tests=ok(live), any_all_tests=any(map(all, marks)))
    # any other question: one answer on each input where the programs disagree, next to the tool's question, both marked on the same tests
    D = [j for j in range(len(inputs)) if len({programs[i][j] for i in start}) > 1]
    r["random"], r["tool"] = (sum(ok(answer(programs, start, j, right)[0], inputs[j], *first) for j in D) / len(D), sum(ok(after, inputs[j], *first) for j in D) / len(D)) if D else (float(r["after"]),) * 2
    r["alone"] = [all(m[k] for k, t in enumerate(tests) if not any(same(json.dumps(t), json.dumps(a)) for a in first)) for m in marks]; return r

def mcnemar(up, down): n = up + down; return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(up, down) + 1)) / 2 ** n) if n else 1.0

def count(split):
    T = json.load(open(HERE + "/tasks.json"))[split]; done = []
    for t in T:  # if the money ran out, only the tasks before the first unfinished one count
        f = f"{HERE}/{split}/{t['id']}.json"
        if not os.path.exists(f) or any("limit" in x.get("message", x.get("why", "")) for x in json.load(open(f))["events"]): break
        done.append((t, json.load(open(f))["events"]))
    find = lambda e, k, d: next((x[k] for x in e if x["type"] == k), d); inputs = [find(e, "tests", []) for _, e in done]; P = [[x for x in e if x["type"] == "program"] for _, e in done]
    right = solve([{"code": t["code"], "name": t["name"], "inputs": i} for (t, _), i in zip(done, inputs)])
    go = lambda k, i: ask.run([x["code"] for x in P[k]], i) if P[k] else []; runs = [[(go(k, inputs[k]), go(k, [x["args"] for x in done[k][0]["tests"]])) for k in range(len(done))] for _ in range(2)]
    changed = 0; R = []
    def better(a, b):
        """The same program, run twice. On a busy machine it can run out of time once, and then the run it finished counts."""
        nonlocal changed; changed += a != b; return b if b.count("!") < a.count("!") else a
    for k, (t, e) in enumerate(done):
        outs, hidden = ([better(a, b) for a, b in zip(runs[0][k][w], runs[1][k][w])] for w in (0, 1))
        marks = [[same(o, json.dumps(x["want"])) for o, x in zip(h, t["tests"])] for h in hidden]
        R.append({"id": t["id"], "request": t["request"], "models": [x["model"] for x in P[k]], "marks": marks, **walk(outs, inputs[k], right[k], marks, [x["args"] for x in t["tests"]])})
    n = len(R); asked = [r for r in R if r["steps"]]; s = lambda k: sum(r[k] for r in R)
    def pair(b, a): up, down = [[r["id"] for r in R if r[x] and not r[y]] for x, y in ((a, b), (b, a))]; return {"right before": s(b), "right after one answer": s(a), "wrong to right": up, "right to wrong": down, "p": mcnemar(len(up), len(down))}
    alone = {m: [ok for r in R for x, ok in zip(r["models"], r["alone"]) if x == m] for m in app.MODELS}
    S = {"tasks": n, "MAIN": pair("before", "after"), "with all tests": pair("before_all_tests", "after_all_tests"), "one answer on any input where they disagree": {"the tool's question": round(s("tool"), 2), "a random one": round(s("random"), 2)},
         "one program alone": {m: {"right": sum(v), "programs": len(v), "share": round(sum(v) / len(v), 3) if v else None} for m, v in [*alone.items(), ("all five", sum(alone.values(), []))]},
         "after all its questions, all tests": s("end_all_tests"), "at least one program right, all tests": s("any_all_tests"), "it asked": len(asked), "asked although the most common program was right already": sum(r["before"] for r in asked),
         **{f"first question, {x}": sum(r["steps"][0]["picked"] == x for r in asked) for x in ("none of these", "doesn't matter")}, "first question was one of MBPP's tests": sum(r["test_was_asked"] > 0 for r in R),
         "no program came back": sum(not r["models"] for r in R), "questions in all": sum(len(r["steps"]) for r in R), "programs with different results in the two runs": changed}
    json.dump({"summary": S, "tasks": R}, open(f"{HERE}/{split}/results.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(S, indent=1, ensure_ascii=False))

def check():
    a, b, c = ["1", "1"], ["2", "1"], ["1", "3"]; I = [["x"], ["yy"]]; Q = [["p"], ["q"], ["r"]]; Y, N = [True] * 3, [False] * 3
    w = lambda P, right, marks, tests=Q: walk(P, I, right, marks, tests); picks = lambda r: [x["picked"] for x in r["steps"]]
    r = w([a, a, a, b, b], ["2", "1"], [N] * 3 + [Y] * 2); assert (r["before"], r["after"], r["end_all_tests"]) == (False, True, True) and r["random"] == r["tool"] == 1 and r["alone"] == [False] * 3 + [True] * 2, r
    r = w([a, a, a, b, b], ["2", "1"], [Y] * 3 + [N] * 2); assert (r["before"], r["after"]) == (True, False)          # the click can hurt, too
    r = w([a, a, b], ["7", "1"], [Y, Y, N]); assert r["before"] and r["after"] and picks(r) == ["none of these"]  # not shown: nothing changes, and it stops
    r = w([a, a, ["2", "3"]], [None, None], [N, N, Y]); assert not r["after"] and picks(r) == ["doesn't matter"] * 2  # the author's solution crashed
    r = w([b, a], ["9", "9"], [Y, N]); assert r["before"] and len(r["steps"]) == 1                                     # a tie goes to the first
    r = w([a, a, b, b, c, c, c], ["1", "1"], [Y, Y] + [N] * 5); assert not r["before"] and r["end_all_tests"] and len(r["steps"]) == 2, r
    r = w([["!", "!"], a], ["1", "1"], [N, Y]); assert r["before"] and not r["steps"] and r["random"] == r["tool"] == 1; assert w([], ["1", "1"], [])["before"] is False and w([["!", "!"]], ["1", "1"], [N])["after"] is False
    # a test on the input that was asked doesn't count: here it's the only one the common program fails
    r = w([a, a, b], ["2", "1"], [[False, True, True]] * 2 + [Y], [["x"], ["q"], ["r"]]); assert (r["before"], r["after"], r["before_all_tests"], r["after_all_tests"], r["test_was_asked"]) == (True, True, False, True, 1), r
    # a random input: here one of two helps, and the tool asks about that one because it's shorter
    r = w([["1", "5"], ["1", "5"], ["2", "6"], ["2", "6"]], ["2", "7"], [N, N, Y, Y]); assert r["after"] and (r["random"], r["tool"]) == (.5, 1), r
    for o, w, y in (("1", "1.0", 1), ("true", "1", 0), ("undefined", "null", 1), ("!", "null", 0), ("0.30000000000000004", "0.3", 1), ('"a"', '"b"', 0), ("[1,[2]]", "[1, [2]]", 1), ('{"a":1}', '{"a": 1, "b": 2}', 0), ("[]", "[1]", 0), ("null", None, 0)): assert same(o, w) is bool(y), (o, w)
    assert mcnemar(0, 0) == 1 and mcnemar(6, 0) == 2 / 64 and abs(mcnemar(9, 1) - 22 / 1024) < 1e-12 and mcnemar(3, 3) == 1
    assert task({"task_id": 1, "prompt": "Write a python function to add.", "code": "def g(new, b): return new + b", "test_imports": [], "test_list": ["assert g(1, 2) == 3"]})["params"] == [{"name": "new_", "type": "number"}, {"name": "b", "type": "number"}]
    for bad in ("assert g((1, 2), 2) == 3", "assert set(g(1, 2)) == {3}", "assert g(1, 2) == (3,)", "assert g(1, b=2) == 3", "assert g(1, 2)"): assert task({"task_id": 1, "prompt": "x y z", "code": "def g(a, b): return a", "test_imports": [], "test_list": [bad]}) is None, bad
    print("ok")

if __name__ == "__main__": {"pick": pick, "check": check, "ask": collect, "count": count}[sys.argv[1]](*sys.argv[2:])
