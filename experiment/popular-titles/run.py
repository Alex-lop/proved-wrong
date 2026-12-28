"""Does the tool have something to ask when programmers ask real questions? See RULE.md.
    python3 run.py ask test|practice    one run of the tool for each request (costs money)
    python3 run.py build test|practice  runs all programs in Docker, looks for the answer that's wrong on purpose (costs money), writes the page's files and the readers' list
    python3 run.py count test|practice  the numbers, from the page's files and the two readers' marks. No calls, no Docker.
"""
import collections, concurrent.futures, json, os, random, re, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/tool")
from proved_wrong import app, ask
CAP, WHO = 0.60, "stack"
# titles that ask for the same thing; the main number is also given with only the first of each group
SAME = [[208105, 3455405], [1098040, 455338, 135448], [4775722, 767486], [1960473, 9229645], [5223, 126100], [1129216, 979256], [18082, 175739]]
MAIN = "MAIN: first question on an ordinary input, two models behind each of two answers"
load = lambda f: json.load(open(f"{HERE}/{f}"))
def save(f, x): os.makedirs(os.path.dirname(f"{HERE}/{f}"), exist_ok=True); json.dump(x, open(f"{HERE}/{f}.tmp", "w"), indent=1); os.replace(f"{HERE}/{f}.tmp", f"{HERE}/{f}")

class Ledger:
    """What the app sees as its Token Factory client: the shared ledger, our own cap, and every reply saved."""
    def __init__(self, folder):
        sys.path.insert(0, os.path.expanduser("~/Desktop/crew/tonight/lab/nebius")); import nebius
        os.makedirs(folder, exist_ok=True); self.real, self.folder, self.lock, self.refused, last = nebius, folder, threading.Lock(), 0, {}
        self.HardStop, self.NebiusError, self.LEDGER, self.HARD_STOP = nebius.HardStop, nebius.NebiusError, nebius.LEDGER, CAP
        for line in open(nebius.LEDGER): e = json.loads(line); last[e["id"]] = e
        self.booked = sum(e["cost"] for e in last.values() if e["who"] == WHO)
    def spent(self): return self.booked
    def chat(self, model, messages, max_tokens, **k):
        p = self.real.price(model); worst = (len(json.dumps([messages, k], default=str).encode()) * p["in"] + max_tokens * p["out"]) / 1e6; cost = worst
        with self.lock:
            if self.booked + worst > CAP: self.refused += 1; raise self.HardStop("our own cap")
            self.booked += worst
        try: r = self.real.chat(model, messages, max_tokens, **{**k, "who": WHO, "save_dir": self.folder}); cost = r["cost"]; return r
        except self.HardStop: self.refused += 1; cost = 0.0; raise
        except self.NebiusError as e:
            if re.match(r"HTTP (4\d\d|503|529)", str(e)): cost = 0.0
            raise
        finally:
            with self.lock: self.booked += cost - worst

def requests(split): return load("requests.json" if split == "test" else "practice.json")

def no_money(events): return any("limit, so we didn't ask" in str(x.get("why", x.get("message"))) for x in events)
def plain(out):
    """A result as the count compares it: the order of an object's keys doesn't matter."""
    try: return json.dumps(json.loads(out), sort_keys=True)
    except ValueError: return out  # "!" and undefined

def collect(split):
    app.nebius = Ledger(f"{HERE}/{split}/calls")
    def one(t):
        f = f"{split}/raw/{t['id']}.json"
        if os.path.exists(f"{HERE}/{f}"): return
        t0 = time.time(); e = [x for x in app.guarded(app.meant(t["request"], [])) if x["type"] != "cost"]
        save(f, {"id": t["id"], "started": time.strftime("%H:%M:%S", time.localtime(t0)), "seconds": round(time.time() - t0, 1), "events": e, "shape": app.shapes.get(t["request"])})
        print(t["id"], sum(x["type"] == "program" for x in e), "programs", e[-1].get("message", ""), f"${app.nebius.booked:.4f}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool: list(pool.map(one, requests(split)))

def twice(codes, tests):
    """Two full passes; of each program the one with fewer crashes, so a busy machine doesn't count against it."""
    a, b = ask.run(codes, tests), ask.run(codes, tests); return [y if y.count("!") < x.count("!") else x for x, y in zip(a, b)]

def build(split):
    app.nebius = Ledger(f"{HERE}/{split}/calls"); index, look, rng = [], [], random.Random(1)
    for t in requests(split):
        try: r = load(f"{split}/raw/{t['id']}.json"); E = r["events"]
        except FileNotFoundError: r, E = {}, []
        broke = not E or no_money(E); P = [x for x in E if x["type"] == "program"]; I = next((x["tests"] for x in E if x["type"] == "tests"), []); start = next((x for x in E if x["type"] == "start"), {})
        page = {"req": t["request"], "sig": start.get("sig", ""), "params": start.get("params", []), "asked": start.get("asked", 0), "tests": I, "hand": 0, "readings": [], "programs": [], "twist": None, "twist_ran": False, **{k: t[k] for k in ("id", "title", "link", "author", "author_link", "votes", "license")}}
        outs, seen = twice([x["code"] for x in P], I) if P and I and not broke else [], {}
        for x, o in zip(P, outs):
            if all(v == "!" for v in o): continue  # it never ran: the page leaves it out too
            c = seen.setdefault(tuple(o), len(seen))
            if c == len(page["readings"]): page["readings"].append({"out": o, "n": 0, "say": None})
            page["readings"][c]["n"] += 1; page["programs"].append({"m": x["model"], "code": x["code"], "c": c})
        live = [page["readings"][p["c"]]["out"] for p in page["programs"]]; sent = next((x["order"] for x in E if x["type"] == "order"), None)
        order = sent if live and sent and ask.question(live, I, (), sent) else None; q = ask.question(live, I, (), order) if live else None; page.update(order=order, order_came=bool(sent))  # as in ask.main()
        if broke: page["failed"] = "The money for this test ran out first."
        elif not live: page["failed"] = E[-1].get("message") or "None of the programs ran."
        else:
            app.shapes[t["request"]], before = r["shape"], app.nebius.refused; w = ask.twisted(t["request"], live, I); page["twist_ran"] = app.nebius.refused == before
            if w: page["twist"] = {"j": w[0], "out": w[1]}
        page["first"] = q[0] if q else None; result = "not run" if broke else "failed" if not live else "asked" if q else "agreed"
        differ = [j for j in range(len(I)) if len({plain(o[j]) for o in live} - {"!"}) > 1]; page["result"] = result
        look += [{"n": 0, "id": t["id"], "j": j} for j in differ]; save(f"{split}/asked/{t['id']}.json", page)
        index.append({k: page[k] for k in ("id", "title", "req", "votes")} | {"result": result}); print(t["id"], result, len(live), "programs", len(differ), "inputs", f"${app.nebius.booked:.4f}", flush=True)
    look += [{"n": 0, "id": c["id"], "input": c["input"], "ordinary": c["ordinary"]} for c in load("controls.json")]; rng.shuffle(look)  # 20 lines we know the answer to
    for n, x in enumerate(look, 1): x["n"] = n
    save(f"{split}/asked/index.json", index); save(f"{split}/look.json", look)
    name = {t["id"]: t["request"] for t in load("requests.json") + requests(split)}
    with open(f"{HERE}/{split}/look.txt", "w", errors="replace") as f:
        for x in look:
            if "input" not in x: p = load(f"{split}/asked/{x['id']}.json")
            f.write(f"{x['n']}\t{name[x['id']]}\t" + (x["input"] if "input" in x else ", ".join(f"{a['name']} = {json.dumps(v, ensure_ascii=False)}" for a, v in zip(p["params"], p["tests"][x["j"]]))) + "\n")

def numbers(pages, ordinary):
    """ordinary: the (request, input) pairs both readers said yes to. A crash is never a result here, and the order of keys never a difference."""
    N = collections.Counter({"requests": len(pages), MAIN: 0, "nothing to ask": 0, "failed": 0, "not run, no money left": 0}); hit = []
    for p in pages:
        if p["result"] == "not run": N["not run, no money left"] += 1; continue
        if p["result"] == "failed": N["failed"] += 1; continue
        N["looked for an answer that's wrong on purpose"] += p["twist_ran"]; N["found one"] += bool(p["twist"]); P = [(x["m"], [plain(o) for o in p["readings"][x["c"]]["out"]]) for x in p["programs"]]
        def answers(j): d = collections.defaultdict(set); [d[o[j]].add(m) for m, o in P if o[j] != "!"]; return d
        two = lambda j: sum(len(ms) > 1 for ms in answers(j).values()) > 1
        hits, q = [j for j in range(len(p["tests"])) if (p["id"], j) in ordinary and len(answers(j)) > 1], p["first"]
        if q is None: N["nothing to ask"] += 1; continue
        if len(answers(q)) < 2: N["first question is only about a crash or the order of keys"] += 1
        N["asked something"] += 1; N["of these, no order of the inputs came back"] += not p["order_came"]; N["of these, only unusual inputs were left to ask about"] += p["order_came"] and p["order"] is None; N["first question on an ordinary input"] += q in hits; N["disagreed on any ordinary input"] += bool(hits); N["the same with two models behind each of two answers"] += any(map(two, hits))
        if q in hits and two(q): N[MAIN] += 1; hit.append(p["id"])
    return N, hit

def controls(look, said):
    """How many of the 20 lines we know the answer to a reader got wrong."""
    return sum((x["n"] in said) != x["ordinary"] for x in look if "ordinary" in x)

def count(split):
    look = load(f"{split}/look.json"); A, B = (set(load(f"{split}/ordinary-{x}.json")) for x in "ab"); assert A | B <= {x["n"] for x in look}
    wrong = [controls(look, A), controls(look, B)]; assert max(wrong) <= 3, f"a reader got {wrong} of the 20 control lines wrong: that reading doesn't count (RULE.md)"
    real = [x for x in look if "j" in x]; T = [t["id"] for t in requests(split)]; pages = [load(f"{split}/asked/{i}.json") for i in T]
    N, hit = numbers(pages, {(x["id"], x["j"]) for x in real if x["n"] in A & B}); later = {i for g in SAME for i in sorted(g, key=lambda i: T.index(i) if i in T else 0)[1:]}
    save(f"{split}/results.json", {**N, "MAIN, for": hit, "without the later ones of nearly the same requests": [sum(i not in later for i in hit), "of", sum(i not in later for i in T)], "inputs shown to the readers": len(real), "yes from a, b, both": [sum(x["n"] in S for x in real) for S in (A, B, A & B)], "readers agree on": sum((x["n"] in A) == (x["n"] in B) for x in real), "control lines wrong, a and b": wrong}); print(open(f"{HERE}/{split}/results.json").read())

def check():
    P = lambda outs, programs, first, **k: {"id": 1, "result": "asked", "twist_ran": True, "tests": [[0], [1]], "readings": [{"out": o} for o in outs], "programs": [{"m": m, "c": c} for c, m in programs], "first": first, "twist": None, "order": [1, 0], "order_came": True, **k}
    AB, ANY, F, K = [(0, "a"), (0, "b"), (1, "a"), (1, "c")], "disagreed on any ordinary input", "first question on an ordinary input", "first question is only about a crash or the order of keys"
    n = numbers([P([["1", "2"], ["1", "3"]], AB, 1)], {(1, 1)})[0]; assert (n[MAIN], n[F], n[ANY]) == (1, 1, 1)
    n = numbers([P([["1", "2"], ["1", "3"]], AB[:3], 1)], {(1, 1)})[0]; assert (n[MAIN], n[F]) == (0, 1), "one model alone"
    n = numbers([P([["1", "2"], ["1", "3"]], AB, 1)], set())[0]; assert (n[MAIN], n[ANY], n["asked something"]) == (0, 0, 1), "an odd input only"
    n = numbers([P([["1", "2"], ["4", "3"]], AB, 1)], {(1, 0)})[0]; assert (n[MAIN], n[F], n[ANY]) == (0, 0, 1), "ordinary, but not the first question"
    n = numbers([P([["1", '{"a":1,"b":[{"c":1,"d":2}]}'], ["1", '{"b":[{"d":2,"c":1}],"a":1}']], AB, 1)], {(1, 1)})[0]; assert (n[MAIN], n[F], n[ANY], n[K]) == (0, 0, 0, 1), "the same object, other order of keys"
    n = numbers([P([["1", "[1,2]"], ["1", "[2,1]"]], AB, 1)], {(1, 1)})[0]; assert n[MAIN] == 1, "the order of a list does matter"
    n = numbers([P([["1", "2"], ["1", "!"]], AB, 1)], {(1, 1)})[0]; assert (n[MAIN], n[K]) == (0, 1), "a crash isn't an answer"
    n = numbers([P([["1", "2"]], AB[:1], None, result="agreed"), P([], [], None, result="failed"), P([], [], None, result="not run", twist_ran=False)], set())[0]; assert (n["nothing to ask"], n["failed"], n["not run, no money left"], n["looked for an answer that's wrong on purpose"]) == (1, 1, 1, 1)
    n = numbers([P([["1", "2"], ["1", "3"]], AB, 1, order=None), P([["1", "2"], ["1", "3"]], AB, 1, order=None, order_came=False)], set())[0]; assert (n["of these, no order of the inputs came back"], n["of these, only unusual inputs were left to ask about"]) == (1, 1)
    look = [{"n": i, "id": 1, "ordinary": i < 11} for i in range(1, 21)] + [{"n": 21, "id": 1, "j": 0}]; assert controls(look, set(range(1, 11))) == 0 and controls(look, set(range(1, 22))) == 10
    assert no_money([{"type": "failed", "why": "This would go past the $0.60 limit, so we didn't ask."}]) and not no_money([{"type": "failed", "why": "Too slow."}, {"type": "done"}])
    T = [t["id"] for t in load("requests.json")]; assert len(T) == 50 and sum(len(g) - 1 for g in SAME) == 8 and all(i in T for g in SAME for i in g) and sum(c["ordinary"] for c in load("controls.json")) == 10 == len(load("controls.json")) / 2; print("ok")

if __name__ == "__main__": {"ask": collect, "build": build, "count": count}[sys.argv[1]](sys.argv[2]) if sys.argv[1] != "check" else check()
