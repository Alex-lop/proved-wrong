"""Runs inside the hostile container. Tries to prove each claim, keeps the ones that work, exports them as text.
Nothing here is trusted: a wrong or missing answer only means the judge gets less, or refuses."""
import json, subprocess, time
END = time.time() + 75      # stop trying then, so one looping Spec can't cost the file its other verdicts
C = json.load(open("Claims.json"))
# Lean 4.36.0's replay adds constants in order of their names' hashes, and forgets that a string literal needs
# String.ofList. This name has a tiny hash, so what it mentions goes in first. Without it, good string proofs are refused.
FIRST = "theorem first2962012 : @String.ofList = @String.ofList ∧ @Char.ofNat = @Char.ofNat := ⟨rfl, rfl⟩\n"
LEAN = ["lean", "-M", "2500", "--json", "-o"]
head, tight, log = "import Model\n", False, ""
if C["airtight"]:
    try: r = subprocess.run(LEAN + ["Airtight.olean", "Airtight.lean"], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired: r = None
    if r and r.returncode == 0:
        r = subprocess.run(["lean", "--run", "Attrs.lean", "Airtight.olean"], capture_output=True, text=True)
    tight = bool(r and r.returncode == 0)
    if tight: head = "import Airtight\n"
    log = r.stdout[-20000:] if r else "timed out"

def run(claims, seconds):
    src, at = head + FIRST, {}
    for n, s, tac in claims:
        at[src.count("\n") + 1] = n
        src += f"theorem {n} : {s} := by {tac}\n"
    open("Solution.lean", "w").write(src)
    try: r = subprocess.run(LEAN + ["Solution.olean", "Solution.lean"], capture_output=True, text=True, timeout=seconds)
    except subprocess.TimeoutExpired: return None
    bad = set()
    for l in r.stdout.split("\n"):         # not splitlines(): it also cuts at U+0085, U+2028 and U+2029, which Lean prints as they are
        try: m = json.loads(l)
        except ValueError: continue
        if m.get("severity") == "error": bad.add(at.get(m["pos"]["line"]))
    if r.returncode and not bad: return None
    return [c for c in claims if c[0] not in bad]

def settle(claims):
    """Together first. If that runs out of time or memory, halve, so one bad claim can't sink the rest."""
    left = END - time.time()
    if left < 3: return []
    good = run(claims, min(left, 25 if len(claims) > 1 else 8))
    if good is not None: return good
    if len(claims) <= 1: return []
    h = len(claims) // 2
    return settle(claims[:h]) + settle(claims[h:])

good = settle(C["ask"])
if len(good) != len(C["ask"]) and run(good, 40) != good: good = []; run(good, 40)
json.dump({"proved": [c[0] for c in good], "airtight": tight, "log": log}, open("proved.json", "w"))
with open("solution.ndjson", "w") as f:
    subprocess.run(["leanexport", "Solution", "--"] + C["export"] + ([C["airtight"]] if tight else []) + ["first2962012"]
                   + [c[0] for c in good], stdout=f, check=True)
