"""Do our three groups for the 300 specs agree with Lean?     python3 experiment/recount/specs.py

Two AIs sorted the specs by reading them. Here Lean gets one bill, $1 for three people, and two answers: one person pays everything, and
the even split. A spec in the group "asks for less" has to accept the first, and one in the other two groups has to refuse it.
Not every spec can be settled this way: some need a real proof, and we only try a few standard tactics. Needs what recount.py needs."""
import collections, json, re, sys
from recount import HERE, KINDS, ROOT, block, lean, mend

GROUPS = ["repeats the program", "in its own words", "asks for less"]
SETS = {2: ("bill-four", "proof"), 3: ("bill-four", "evenly"), 4: ("bill-100", "proof")}  # the numbers in docs/change-data.js
HEAD = r"(?:@\[[^\]]*\]\s*)?(?:private |protected |noncomputable )*"
TRY = "first | decide | (simp [Spec] <;> decide) | (unfold Spec; decide) | (simp [Spec, impl] <;> decide) | (unfold Spec; simp <;> decide) | (unfold Spec impl; decide) | (simp (config := {decide := true}) [Spec, impl])"

def upto_spec(c):
    """The program and the spec, without the instance and the proof that follow."""
    s = re.search(rf"(?m)^{HEAD}(?:def|abbrev) Spec\b", c); rest = c[s.start() + 5:]
    end = re.search(rf"(?m)^(?:/--|--|{HEAD}(?:instance|theorem|def|abbrev|example)\b)", rest)
    return c[:s.start() + 5 + end.start()] if end else c

def ask(c, y): return f"{KINDS['bill']['types']}\n\n{upto_spec(c)}\nexample : Spec (100, 3) ({y}) := by {TRY}\n"

sorted_as = {(*SETS[k], i): g for g, row in enumerate(json.loads(re.search(r"window\.THROUGH=(.*?);\s*(?:window|$)", open(ROOT + "/docs/change-data.js", encoding="utf-8").read(), re.S)[1])) for _, _, k, i in row}
texts = {(t, r["arm"], r["i"]): mend(block(r["text"])) for t in ("bill-four", "bill-100") for r in map(json.loads, open(f"{HERE}/{t}/replies.jsonl")) if (t, r["arm"], r["i"]) in sorted_as}
files = {}
for k, key in enumerate(sorted(texts)):
    for name, y in {"one": "some [100, 0, 0]", "even": "some [34, 33, 33]"}.items():
        yes = ask(texts[key], y); files[f"s{k}_{name}_yes"], files[f"s{k}_{name}_no"] = yes, yes.replace("example : Spec (100, 3)", "example : ¬ Spec (100, 3)")
names, out = list(files), {}
for i in range(0, len(names), 200): out |= lean({n: files[n] for n in names[i:i + 200]})
n, bad = collections.Counter(), []
for k, key in enumerate(sorted(texts)):
    g = sorted_as[key]; says = {name: next((v for v in ("yes", "no") if "EXIT 0" in out[f"s{k}_{name}_{v}"]), "not settled") for name in ("one", "even")}
    n[g, says["one"]] += 1
    if says["one"] == ("no" if g == 2 else "yes"): bad.append((*key, GROUPS[g], says))
for g, name in enumerate(GROUPS): print(f"{name:20}", ", ".join(f"{v} {n[g, v]}" for v in ("yes", "no", "not settled")), "  <- accepts one person paying everything")
print(f"\n{len(texts)} specs, settled {sum(v for (_, s), v in n.items() if s != 'not settled')}, against our groups: {len(bad)}", *bad, sep="\n"); sys.exit(bool(bad) or len(texts) != 300)
