"""python3 board.py [STEP...] : the board, in the order fixed before the first result (experiment/RULES.md). No STEP means all.
Finished functions are skipped, so it can be started again after a stop. No function starts a step once the money for the board is
gone, or from the fixed time in run.py (STOP_AT). The steps after that still run through, only to record what was not reached."""
import json, os, subprocess, sys
import freeze
HERE = freeze.HERE; FLASH, PRO = "deepseek-ai/DeepSeek-V4.1-Flash-1017", "deepseek-ai/DeepSeek-V4-Pro-0813"
dirs = freeze.folders(); blind, picked = dirs[:12], dirs[12:]
STEPS = [("blind-spec", FLASH, "spec", blind), ("blind-prove", FLASH, "prove", blind), ("blind-spec-pro", PRO, "spec", blind),
         ("picked-spec", FLASH, "spec", picked), ("blind-repair", FLASH, "repair", blind),
         ("picked-prove", FLASH, "prove", picked), ("picked-repair", FLASH, "repair", picked)]
assert len(blind) == 12 and all("/blind/" in d for d in blind) and len(picked) == 32 and not any("/blind/" in d for d in picked)
if __name__ == "__main__":
    want = sys.argv[1:] or [s[0] for s in STEPS]
    if set(want) - {s[0] for s in STEPS}: sys.exit("steps: " + " ".join(s[0] for s in STEPS))
    frozen = freeze.check(); over, bad = [], set()
    for name, model, until, ds in STEPS:
        if name not in want: continue
        print("==", name, flush=True)
        r = subprocess.run([sys.executable, HERE + "/run.py", "--model", model, "--until", until, "--who", "run", "--jobs", "8", "--out", HERE + "/runs",
                            *(["--dollars", "0.20"] if model == PRO else []), *over, *ds])  # about the same number of calls as Flash gets for $0.10
        if r.returncode == 3: over = ["--over", "money"]
        elif r.returncode: print(f"!! {name} ended with exit {r.returncode}, going on", flush=True)
        for d in ds:  # nothing may stop without being seen
            slug = json.load(open(d + "/function.json"))["slug"]; f = f"{HERE}/runs/{model.split('/')[1]}/{slug}.json"
            rec = json.load(open(f)) if os.path.exists(f) else {}
            if rec.get("freeze") == frozen and (rec.get("done") or rec.get("not_reached") or rec.get("not_finished")): bad.discard(f); continue
            bad.add(f); print("!! NOT DONE", slug, rec.get("error") or ("made under another freeze" if rec else "no record"), flush=True)
    if bad: sys.exit(f"{len(bad)} functions stopped on a fault of ours; start the board again to retry them")
