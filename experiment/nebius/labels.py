"""python3 labels.py [RUNS_DIR] : the label RULES.md gives each finished result, next to the runner's own. Changes no record; writes labels.json.

Why it exists: RULES.md says that names Lean makes itself don't count as shared between Spec and program. The frozen runner leaves out only
names like `bump.match_1`. Lean also makes names like `joinWith._sparseCasesOn_1`, so some results are called "uses the rewrite" that aren't."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
leans_own = lambda name, lean: bool(re.fullmatch(r"match_\d+|_.*", name.split(".")[-1])) and name.split(".")[-1] not in lean  # a name the model wrote is never Lean's

def by_rules(r):
    """(label, why it differs from the runner's, or None)"""
    if r["label"] != "uses the rewrite": return r["label"], None
    f = r["rounds"][-1]["facts"]; names = f.get("shared_with_impl") or []
    if f.get("spec_uses_impl") or not names or not all(leans_own(n, r["rounds"][-1]["lean"]) for n in names): return r["label"], None
    return "airtight", f"The runner counted {', '.join(names)} as shared, a helper that Lean makes itself. RULES.md leaves such names out."

if __name__ == "__main__":
    t = lambda names, uses=False, lean="def a := 1": by_rules({"label": "uses the rewrite", "rounds": [{"lean": lean, "facts": {"shared_with_impl": names, "spec_uses_impl": uses}}]})[0]
    assert t(["joinWith._sparseCasesOn_1"]) == "airtight" == t(["a.match_2", "b._sparseCasesOn_3"])
    assert {t(["helper"]), t(["a.match_1", "helper"]), t(["a.match_1"], True), t([]), t(["rematch_1"]), t(["_root.helper"]), t(["a._go"], lean="def a._go := 1")} == {"uses the rewrite"} and by_rules({"label": "loophole"}) == ("loophole", None)
    runs, out = sys.argv[1] if sys.argv[1:] else HERE + "/runs", {}
    for p in sorted(glob.glob(runs + "/*/*.json")):
        r = json.load(open(p))
        if not r["done"] and not r.get("not_reached") and not r.get("not_finished"): continue
        label, why = by_rules(r); out.setdefault(p.split("/")[-2], {})[r["slug"]] = {"label": label, "runner_label": r["label"], **({"why": why} if why else {})}
        if why: print(r["slug"], r["label"], "->", label, "|", why)
    json.dump(out, open(HERE + "/labels.json", "w"), indent=1); print({m: len(v) for m, v in out.items()}, "written to labels.json")
