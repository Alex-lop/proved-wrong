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
def walk(programs, inputs, right, passes):
    """programs: one list of results per program, in the order they came back. right: the author's result for each input. passes: does each program pass the hidden tests?"""
    def handed(live):
        """The first program with the most common behaviour. A tie goes to the behaviour that came back first."""
        n = collections.Counter(tuple(programs[i]) for i in live); best = max(n.values()) if n else 0
        return next((i for i in live if n[tuple(programs[i])] == best), None)
    live = [i for i, o in enumerate(programs) if any(x != "!" for x in o)]; skipped, steps = set(), []
    ok = lambda live: bool(live) and passes[handed(live)]; share = lambda live: sum(passes[i] for i in live) / len(live) if live else 0.0
    r = {"before": ok(live), "after": ok(live), "end": ok(live), "one_before": share(range(len(programs))), "one_after": share(live) if live else 0.0, "any": any(passes)}
    while live and (q := ask.question([programs[i] for i in live], inputs, skipped)):
        j, groups = q; hit = next((out for out, _ in groups if same(out, right[j])), None)
        steps.append({"input": inputs[j], "shown": groups, "right": right[j], "picked": hit or ("doesn't matter" if right[j] is None else "none of these")})
        if hit: live = [i for i in live if programs[i][j] == hit]
        else: skipped.add(j)  # the program you'd be handed stays the same: not helped
        if len(steps) == 1: r["after"], r["one_after"] = ok(live), share(live)
        if not hit and right[j] is not None: break  # none of these: every program left is wrong here, so more questions can't help
    r["end"] = ok(live); r["steps"] = steps; return r

def mcnemar(up, down): n = up + down; return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(up, down) + 1)) / 2 ** n) if n else 1.0

def count(split):
    T = json.load(open(HERE + "/tasks.json"))[split]; done = []
    for t in T:  # if the money ran out, only the tasks before the first unfinished one count
        f = f"{HERE}/{split}/{t['id']}.json"
        if not os.path.exists(f) or any("limit" in x.get("message", x.get("why", "")) for x in json.load(open(f))["events"]): break
        done.append((t, json.load(open(f))["events"]))
    find = lambda e, k, d: next((x[k] for x in e if x["type"] == k), d); inputs = [find(e, "tests", []) for _, e in done]
    right = solve([{"code": t["code"], "name": t["name"], "inputs": i} for (t, _), i in zip(done, inputs)]); R = []
    for (t, e), i, w in zip(done, inputs, right):
        codes = [x["code"] for x in e if x["type"] == "program"]; outs = ask.run(codes, i) if codes else []; hidden = ask.run(codes, [x["args"] for x in t["tests"]]) if codes else []
        passes = [all(same(o, json.dumps(x["want"])) for o, x in zip(h, t["tests"])) for h in hidden]
        R.append({"id": t["id"], "request": t["request"], "programs": len(codes), "passes": passes, **walk(outs, i, w, passes)})
    n = len(R); up = [r["id"] for r in R if r["after"] and not r["before"]]; down = [r["id"] for r in R if r["before"] and not r["after"]]; asked = [r for r in R if r["steps"]]; s = lambda k: sum(r[k] for r in R)
    S = {"tasks": n, "MAIN": {"right before": s("before"), "right after one answer": s("after"), "wrong to right": up, "right to wrong": down, "p": mcnemar(len(up), len(down))},
         "one program from one model": {"before": round(s("one_before") / n, 4), "after": round(s("one_after") / n, 4)}, "after all its questions": s("end"), "at least one program right": s("any"),
         "it asked": len(asked), "asked although the program was right already": sum(r["before"] for r in asked), **{f"first question, {x}": sum(r["steps"][0]["picked"] == x for r in asked) for x in ("none of these", "doesn't matter")}, "no program came back": sum(not r["programs"] for r in R), "questions in all": sum(len(r["steps"]) for r in R)}
    json.dump({"summary": S, "tasks": R}, open(f"{HERE}/{split}/results.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(S, indent=1, ensure_ascii=False))

def check():
    a, b, c = ["1", "1"], ["2", "1"], ["1", "3"]; I = [["x"], ["yy"]]
    r = walk([a, a, a, b, b], I, ["2", "1"], [False] * 3 + [True] * 2); assert (r["before"], r["after"], r["end"]) == (False, True, True) and r["one_before"] == .4 and r["one_after"] == 1, r
    r = walk([a, a, a, b, b], I, ["2", "1"], [True] * 3 + [False] * 2); assert (r["before"], r["after"]) == (True, False)          # the click can hurt, too
    r = walk([a, a, b], I, ["7", "1"], [True, True, False]); assert r["before"] and r["after"] and [x["picked"] for x in r["steps"]] == ["none of these"]  # not shown: nothing changes
    r = walk([a, a, ["2", "3"]], I, [None, None], [False, False, True]); assert not r["after"] and [x["picked"] for x in r["steps"]] == ["doesn't matter"] * 2  # the author's solution crashed
    r = walk([b, a], I, ["9", "9"], [True, False]); assert r["before"] and len(r["steps"]) == 1                                     # a tie goes to the first
    r = walk([a, a, b, b, c, c, c], I, ["1", "1"], [True, True, False, False, False, False, False]); assert not r["before"] and r["end"] and len(r["steps"]) == 2, r
    r = walk([["!", "!"], a], I, ["1", "1"], [False, True]); assert r["before"] and not r["steps"] and r["one_before"] == .5; assert walk([], I, ["1", "1"], [])["before"] is False
    assert walk([["!", "!"]], I, ["1", "1"], [False])["end"] is False
    for o, w, y in (("1", "1.0", 1), ("true", "1", 0), ("undefined", "null", 1), ("!", "null", 0), ("0.30000000000000004", "0.3", 1), ('"a"', '"b"', 0), ("[1,[2]]", "[1, [2]]", 1), ('{"a":1}', '{"a": 1, "b": 2}', 0), ("[]", "[1]", 0), ("null", None, 0)): assert same(o, w) is bool(y), (o, w)
    assert mcnemar(0, 0) == 1 and mcnemar(6, 0) == 2 / 64 and abs(mcnemar(9, 1) - 22 / 1024) < 1e-12 and mcnemar(3, 3) == 1
    assert task({"task_id": 1, "prompt": "Write a python function to add.", "code": "def g(new, b): return new + b", "test_imports": [], "test_list": ["assert g(1, 2) == 3"]})["params"] == [{"name": "new_", "type": "number"}, {"name": "b", "type": "number"}]
    for bad in ("assert g((1, 2), 2) == 3", "assert set(g(1, 2)) == {3}", "assert g(1, 2) == (3,)", "assert g(1, b=2) == 3", "assert g(1, 2)"): assert task({"task_id": 1, "prompt": "x y z", "code": "def g(a, b): return a", "test_imports": [], "test_list": [bad]}) is None, bad
    print("ok")

if __name__ == "__main__": {"pick": pick, "check": check, "ask": collect, "count": count}[sys.argv[1]](*sys.argv[2:])
