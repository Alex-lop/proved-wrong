"""python3 experiment/nebius/attack-command/run.py : runs `python3 -m proved_wrong attack` on every saved first Spec and prints what it says.
Needs Lean 4.36.0 (elan) and no key. Lean runs text that a model wrote, so only do this where you'd open such a file in your editor."""
import collections, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); NEBIUS = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(NEBIUS))
blind = {d.split("-", 1)[1] for d in os.listdir(ROOT + "/experiment/lead/blind") if d[:2].isdigit()}
env = {k: v for k, v in os.environ.items() if k != "NEBIUS_API_KEY"}  # no model is asked
ends = {"No other answer passes": "only one answer passes, proved", "No other answer found": "no other answer found", "Your Spec accepts these answers": "another answer found"}
count = collections.defaultdict(list)
with tempfile.TemporaryDirectory() as d:
    open(d + "/lean-toolchain", "w").write("leanprover/lean4:v4.36.0\n")
    for group in ("blind", "picked"):
        for model in sorted(os.listdir(NEBIUS + "/runs")):
            for name in sorted(n for n in os.listdir(f"{NEBIUS}/runs/{model}") if n.endswith(".json")):
                r = json.load(open(f"{NEBIUS}/runs/{model}/{name}")); first = r.get("first_spec"); slug = name[:-5]
                if not first or (slug in blind) != (group == "blind"): continue
                assert first["lean"].startswith("import Task\n")
                open(d + "/Spec.lean", "w").write(r["task"].rstrip() + "\n\n" + first["lean"][len("import Task\n"):])
                p = subprocess.run([sys.executable, "-m", "proved_wrong", "attack", d + "/Spec.lean"], cwd=ROOT, env=env, capture_output=True, text=True)
                out = (p.stdout + p.stderr).replace(d + "/", "").strip()
                count[group, next((v for k, v in ends.items() if k in out), "couldn't test it")].append(f"{model}/{slug}")
                print(f"=== {group}: {model}/{slug}\n{out}\n(exit {p.returncode})\n", flush=True)
print("=== In all"); [print(f"{g}, {k}: {len(v)}" + (f" ({', '.join(v)})" if len(v) < 5 else "")) for (g, k), v in count.items()]
