"""Round 2. read2.py practice|count    both models on every picture, then the pair, by RULE2.md. Uses read.py from round 1 for the calls and the comparison."""
import hashlib, json, sys
from concurrent.futures import ThreadPoolExecutor
import read as R
import nebius
_chat = nebius.chat; nebius.chat = lambda *a, **k: _chat(*a, **{**k, "timeout": 900})     # Token Factory was slow tonight: 170 s for the practice calls
NEM, GLM = "nvidia/Nemotron-3.5-Super-VL", "zai-org/GLM-5.3-Flash"
STOP = 0.085                                    # both rounds together stay under $0.10: up to four calls of $0.004 can still be on their way
R.truth = json.load(open(R.H + "/truth2.json"))
a = '''Reply with JSON only. "input" is the list of arguments, in the order of the signature:
{{"examples": [{{"input": [...], "result": ...}}]}}'''
assert R.PROMPT.count(a) == 1
R.PROMPT = R.PROMPT.replace(a, '''Reply with JSON only. "input" is an object with the parameter names of the signature as keys, for example {{"names": [...]}} for f(names):
{{"examples": [{{"input": {{...}}, "result": ...}}]}}''')
old = R.shape
def shape(sig, x):
    names = sig[sig.index("(") + 1:sig.index(")")].split(", ")
    return isinstance(x, dict) and isinstance(x.get("input"), dict) and list(sorted(x["input"])) == sorted(names) and old(sig, {**x, "input": [x["input"][n] for n in names]})
R.shape = shape

def one(job):
    if R.spent() > STOP: raise SystemExit(f"stopped at ${R.spent():.3f}")
    return R.one(*job)

def tally(rs):
    n = lambda *v: sum(r["verdict"] in v for r in rs)
    return {"right": n("right"), "wrong": n("wrong"), "nothing filled in": sum(r["verdict"] == "refused" and r["want"] is not None for r in rs),
            "no result shown: made up": n("made up"), "no result shown: refused": sum(r["verdict"] == "refused" and r["want"] is None for r in rs)}

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "count":
        for l in open(R.H + "/RULE2.sha256"):
            h, f = l.split()
            if hashlib.sha256(open(f"{R.H}/{f}", "rb").read()).hexdigest() != h: sys.exit(f"{f} changed after the rule was fixed")
    ks = [k for k in R.truth if k.startswith("practice") == (mode == "practice")]
    with ThreadPoolExecutor(4) as ex: rs = list(ex.map(one, [(m, k) for m in (NEM, GLM) for k in ks]))
    nem, glm = rs[:len(ks)], rs[len(ks):]
    pair = []
    for x, y in zip(nem, glm):                  # filled in only if both read exactly the same examples
        got = x["got"] if x["got"] is not None and y["got"] is not None and R.same(x["got"], y["got"]) else None
        v = ("refused" if got is None else "made up") if x["want"] is None else "refused" if got is None else "right" if R.same(got, x["want"]) else "wrong"
        pair.append({"picture": x["picture"], "verdict": v, "got": got, "want": x["want"]})
    T = {"pair": tally(pair), "GLM-5.3-Flash alone": tally(glm), "Nemotron 3.5 Super VL alone": tally(nem)}
    bad = lambda t: t["wrong"] + t["no result shown: made up"]
    p = T["pair"]
    T["pair passes"] = p["right"] >= 16 and p["wrong"] == 0 and p["no result shown: made up"] <= 1
    T["Nemotron goes in"] = T["pair passes"] and bad(p) < bad(T["GLM-5.3-Flash alone"])
    T["cost of this round"] = round(sum(r["cost"] for r in rs), 5); T["both rounds, practice included"] = round(R.spent(), 5)
    T["seconds, median and slowest"] = {m: [sorted(r["seconds"] for r in q)[len(q) // 2], max(r["seconds"] for r in q)] for m, q in (("Nemotron", nem), ("GLM", glm))}
    json.dump({**T, "pictures": {"pair": pair, "glm": glm, "nemotron": nem}}, open(f"{R.H}/{mode}2.json", "w"), indent=1, ensure_ascii=False)
    for name, q in (("Nemotron", nem), ("GLM", glm)):
        for r in q:
            if mode == "practice" or r["verdict"] in ("wrong", "made up") or r["verdict"] == "refused" and r["want"] is not None:
                print(name, r["picture"], r["verdict"], "| got", json.dumps(r["got"], ensure_ascii=False), "| want", json.dumps(r["want"], ensure_ascii=False), "|", r["text"][:160].replace("\n", " "), r["finish"])
    print(json.dumps(T, indent=1))
