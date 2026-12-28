"""python3 check.py : no key, no model. Rebuilds Model.lean from the model's saved text plus Claude's proof, and asks the original and Lean's judge."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.abspath(HERE + "/../../.."); sys.path.insert(0, LAB + "/lean/tool")
import judge
r = json.load(open(LAB + "/nebius/runs/DeepSeek-V4.1-Flash-1017/pkcs7-unpad-js.json")); x = [16] * 16
write = lambda n, t: open(f"{HERE}/{n}", "w").write(t)
write("Task.lean", r["task"]); write("Model.lean", r["first_spec"]["lean"].rstrip() + "\n" + open(HERE + "/proof.txt").read()); write("Airtight.lean", open(HERE + "/airtight.txt").read())
# the original, unchanged, in two fresh containers without a network
d = LAB + "/lead/functions/pkcs7-unpad-js"; js = "const {run} = require('./adapter.js'); console.log(JSON.stringify(run(JSON.parse(process.argv[1]))))"
got = [subprocess.run(judge.PREFIX + ["docker", "run", "--rm", "--network", "none", "--memory", "512m", "--read-only", "-v", f"{d}:/w:ro", "-w", "/w", "lab-lean:4.36.0", "node", "-e", js, json.dumps(x)],
                      capture_output=True, text=True) for _ in range(2)]
print("the original on sixteen bytes of 16, twice:", [g.stdout.strip() or g.stderr[-300:] for g in got])
y = json.loads(got[0].stdout); assert got[0].stdout == got[1].stdout and y == {"some": []}
v = judge.check(HERE, [{"x": x, "y": y, "original": y}, {"x": x, "y": None, "original": y}])
if not v["ok"]: sys.exit(json.dumps(v, indent=1, ensure_ascii=False)[:5000])
right, other = v["pairs"]
print("the Spec accepts the original's answer:", right["accepts"], "| it accepts none:", other["accepts"], "| the program gives the original's answer:", other["impl_is_original"])
print("Lean accepts that the program meets its Spec:", v["meets"]["proved"], v["meets"]["axioms"]); print("Lean accepts that the Spec allows nothing else:", v["airtight"].get("proved"), v["airtight"].get("axioms") or v["airtight"].get("why"))
sys.exit(not (right["accepts"] is False and other["accepts"] and other["impl_is_original"] is False and v["meets"]["proved"] and v["airtight"]["proved"]))
