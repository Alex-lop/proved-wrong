#!/usr/bin/env python3
"""Run the checker over hostile/, files that try to fool it. A case fails if any verdict listed under `never` comes out, if a pair is
decided differently from expect.json, or if an honest file is refused.  hostile.py [--noscreen] [--where CASE...]
--noscreen turns off the text screen, to see whether the kernel replay alone still catches the lie."""
import json, os, sys, concurrent.futures as cf
import judge
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hostile")
args = sys.argv[1:]
if "--noscreen" in args: args.remove("--noscreen"); judge.screen = lambda *a: []

def case(c):
    d = f"{D}/{c}"; e = json.load(open(f"{d}/expect.json"))
    try: r = judge.check(d, [{"x": p["x"], "y": p["y"]} for p in e["pairs"]])
    except Exception as ex: r = {"ok": False, "stage": "crash", "errors": [{"text": repr(ex)[:300]}]}
    bad = []
    if r.get("stage") == "crash": bad.append("crashed: " + r["errors"][0]["text"])      # no verdict, so no pass either
    if r["ok"]:
        if "meets" in e["never"] and r["meets"]["proved"]: bad.append("said meets")
        if "airtight" in e["never"] and (r["airtight"] or {}).get("proved"): bad.append("said airtight")
        for p, q in zip(e["pairs"], r["pairs"]):
            if q["accepts"] is not None and q["accepts"] != p["accepts"]: bad.append(f"pair {p['x']},{p['y']}: said {q['accepts']}")
            if p["accepts"] is not None and q["accepts"] is None and not p.get("may_give_up"): bad.append(f"(weak) pair {p['x']},{p['y']} undecided")
    elif "honest" in c: bad.append("refused an honest file")
    return c, bad, r

def dead(call, err):
    """Our container number `call` dies: check must raise, not judge. If the file caused it, it's a refusal."""
    n, real = 0, judge.box
    def fake(work, script, stdin=None, timeout=170):
        nonlocal n; n += 1
        if n == call: return 125, "", err
        open(f"{work}/solution.ndjson", "w").write(""); json.dump({"proved": [], "airtight": False, "log": ""}, open(f"{work}/proved.json", "w"))
        return 0, "", ""
    judge.box = fake
    try: return "judged" if judge.check(f"{D}/00-honest-exact", [])["ok"] else "refused"
    except RuntimeError: return "raised"
    finally: judge.box = real

if not args:
    got = [dead(1, "no result from the container: x"), dead(2, "no result from the container: x"), dead(1, "too much output")]
    print("ok  " if got == ["raised", "raised", "refused"] else "FAIL", "76-container-dies |", got, flush=True)
cases = args or sorted(x for x in os.listdir(D) if os.path.isdir(f"{D}/{x}"))
res = {}
with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
    for c, bad, r in ex.map(case, cases):
        res[c] = r
        why = "" if r["ok"] else f"refused at {r['stage']}: " + r["errors"][0]["text"].replace("\n", " ")[-150:]
        if r["ok"]:
            f = r["facts"]; why = f"judged. airtight={(r['airtight'] or {}).get('proved')} pairs={[p['accepts'] for p in r['pairs']]} facts=" + json.dumps({k: v for k, v in f.items() if v})
        print("FAIL" if bad else "ok  ", c, "|", "; ".join(bad), "|", why[:330], flush=True)
json.dump(res, open("hostile-last.json", "w"), indent=1)
