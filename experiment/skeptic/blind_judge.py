"""Written 28 Dec before the first board run, so the question can't be fitted to an answer.
python3 blind_judge.py ask RUN.json...   one question file per function in blind/, for a fresh Claude Fable 5.2 session
python3 blind_judge.py count [OUT]       reads blind/<model>.<slug>.answer.json, the judge's raw reply, and writes OUT (default: the
                                         repo's runs/judge.json): {model: {slug: ["wrong" or "different", ...]}}, in the order of first_spec.loopholes
The judge gets the project's own documentation, the input and two answers in random order. Not the source, not which answer is the
original's, not our description of the function, not the spec. "wrong" needs both: it picks the original's answer and calls the other one wrong."""
import glob, hashlib, json, os, re, sys
REPO = os.path.expanduser("~/Desktop/proved-wrong")
H = os.path.dirname(os.path.abspath(__file__)); B = H + "/blind/"; LAB = os.path.dirname(H)
def folder(slug):
    return next(d for d in glob.glob(f"{LAB}/lead/functions/{slug}/") + glob.glob(f"{LAB}/lead/blind/??-{slug}/"))
def text(v):  # a list of one-character strings is a text
    if isinstance(v, list) and v and all(isinstance(c, str) and len(c) == 1 for c in v): return json.dumps("".join(v), ensure_ascii=False) + " (a text)"
    if isinstance(v, dict) and list(v) == ["some"]: return text(v["some"])
    if v is None: return "no answer"
    if isinstance(v, list): return "[" + ", ".join(text(e) for e in v) + "]"
    return json.dumps(v, ensure_ascii=False)
ASK = """Below is the public documentation of a function called {name}, then {n} cases. Each case has an input and two answers, A and B.
Say which answer the documentation asks for. Use only the documentation and ordinary knowledge of the subject it describes.
Don't look up or recall the function's source code. If the documentation doesn't settle a case, say so: that's a useful answer.

How inputs are written: {how}

{cases}

Reply with one JSON object per case, one per line, and nothing else:
{{"case": 1, "right": "A" or "B" or "both" or "neither" or "can't tell", "other_is_wrong": true or false, "why": "one short sentence that quotes the documentation"}}

=== DOCUMENTATION ===
{docs}
"""
sha = lambda ps: hashlib.sha256(json.dumps([[p["x"], p["y"], p["original"]] for p in ps], sort_keys=True).encode()).hexdigest()
def ask(files):
    os.makedirs(B, exist_ok=True)
    for f in files:
        r = json.load(open(f)); ps = (r.get("first_spec") or {}).get("loopholes") or []; s = r["slug"]; name_ = r["model"].split("/")[-1] + "." + s  # two models write the blind 12, so the slug alone would mix them up
        if not ps: print(s, "no loophole in the first Spec, nothing to judge"); continue
        d = folder(s); j = json.load(open(d + "function.json")); docs = open(f"{H}/docs/{os.path.basename(d[:-1])}.txt").read()[:120000]
        cases, key = [], []
        for i, p in enumerate(ps, 1):
            first = int(hashlib.sha256(f"{s}|{i}|{json.dumps(p['x'])}".encode()).hexdigest(), 16) % 2  # fixed by the case, unknown to the judge
            a, b = (p["original"], p["y"]) if first else (p["y"], p["original"])
            cases.append(f"Case {i}\n  input: {text(p['x'])}\n  A: {text(a)}\n  B: {text(b)}"); key.append("A" if first else "B")
        name = re.sub(r"^\d\d-", "", os.path.basename(d[:-1]))
        open(B + name_ + ".ask.md", "w").write(ASK.format(name=name, n=len(ps), how=j.get("input_json", ""), cases="\n\n".join(cases), docs=docs))
        json.dump({"model": r["model"].split("/")[-1], "slug": s, "record": os.path.abspath(f), "original_is": key, "pairs": sha(ps)}, open(B + name_ + ".key.json", "w")); print(name_, len(ps), "cases")
def reply(f, n):
    """The judge's raw reply: one JSON object per line, maybe inside a code block. Every case must be there exactly once."""
    got = [json.loads(l.strip().rstrip(",")) for l in open(f) if l.strip().startswith("{")]
    if sorted(g["case"] for g in got) != list(range(1, n + 1)): sys.exit(f"{f}: expected cases 1 to {n}, ask again")
    return {g["case"]: g for g in got}
def count(out=REPO + "/runs/judge.json"):
    done = {}
    for f in sorted(glob.glob(B + "*.key.json")):
        k = json.load(open(f)); a = f[:-9] + ".answer.json"; who = os.path.basename(f)[:-9]
        if sha(json.load(open(k["record"]))["first_spec"]["loopholes"]) != k["pairs"]: sys.exit(f"{who}: the pairs changed after the question was written")
        if not os.path.exists(a): print(who, "not judged yet"); continue
        got = reply(a, len(k["original_is"]))
        ours = sum(got[i]["right"] in ("A", "B") and got[i]["right"] != o for i, o in enumerate(k["original_is"], 1))
        v = ["wrong" if got[i]["right"] == o and got[i]["other_is_wrong"] is True else "different" for i, o in enumerate(k["original_is"], 1)]
        done.setdefault(k["model"], {})[k["slug"]] = v
        print(who, v, f"| the judge preferred ours in {ours}" if ours else "")
    json.dump(done, open(out, "w"), indent=1)
    for m, d in done.items(): print(m, f"{sum('wrong' in v for v in d.values())} of {len(d)} judged Specs accept an answer the judge calls wrong")
if __name__ == "__main__": ask(sys.argv[2:]) if sys.argv[1] == "ask" else count(*sys.argv[2:3])
