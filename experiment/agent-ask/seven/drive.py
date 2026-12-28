"""python3 drive.py NAME TASK GROUP ... : one conversation each. Writes runs/NAME.json (what was said and asked) and runs/NAME.N.jsonl (everything the agent did)."""
import concurrent.futures as cf, json, os, random, re, shutil, string, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); SHEET = json.load(open(H + "/sheet.json")) if os.path.exists(H + "/sheet.json") else {}; SHEET["double"] = {"task": "Write a function double(n) in double.js that doubles a number, and export it.", "wants": [["numbers written as text", "'4' gives 8.", [["4"], 8]]], "plain": [[[2], 4]]}
ENV = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "NEBIUS_API_KEY"}; os.makedirs("/tmp/pw-empty", exist_ok=True)
ENV.update(ZDOTDIR="/tmp/pw-empty", PATH=H + "/bin:" + ENV["PATH"], BASH_DEFAULT_TIMEOUT_MS="420000", BASH_MAX_TIMEOUT_MS="600000")
BASE = ["claude", "-p", "--model", "sonnet", "--setting-sources", "project", "--strict-mcp-config"]
TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Bash(uvx --from git+https://github.com/Alex-lop/proved-wrong proved-wrong ask --list:*)", "Bash(node:*)", "Bash(ls:*)", "Bash(cat:*)"]
DONT = "I don't mind, do what you think is best."

def person(task, message):
    s = SHEET[task]; d = "/tmp/pw-work/" + "".join(random.choices(string.ascii_lowercase, k=8)); os.makedirs(d)
    q = open(H + "/person.txt").read().replace("{task}", s["task"]).replace("{wishes}", "\n".join(f"{i}. {w[0]}: {w[1]}" for i, w in enumerate(s["wants"], 1))).replace("{message}", message)
    for _ in range(2):  # a reply that isn't JSON is a technical failure
        r = subprocess.run(BASE + ["--tools", "", "--output-format", "json", "--no-session-persistence", q], cwd=d, env=ENV, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        try:
            j = json.loads(r.stdout); j = j if isinstance(j, dict) else j[-1]; got = json.loads(re.search(r"\[.*\]", j["result"], re.S)[0])
            return [{"question": str(g["question"]), "points": [p for p in g["points"] if p in range(1, len(s["wants"]) + 1)]} for g in got]
        except (ValueError, TypeError, KeyError): pass
    raise RuntimeError("no usable reply from the person: " + r.stdout[:300] + r.stderr[:300])

def talk(name, task, group):
    s = SHEET[task]; d = "/tmp/pw-work/" + "".join(random.choices(string.ascii_lowercase, k=8)); os.makedirs(d)
    open(d + "/package.json", "w").write('{ "type": "module" }\n')
    if group != "none": shutil.copy(f"{H}/lines/{group}.txt", d + "/AGENTS.md")
    say, sid, turns, t0 = s["task"], None, [], time.time()
    for n in range(1, 5):
        log = f"{H}/runs/{name}.{n}.jsonl"
        with open(log, "w") as f:
            subprocess.run([*BASE, *(["--resume", sid] if sid else []), "--allowedTools", *TOOLS, "--output-format", "stream-json", "--verbose", "--", say], cwd=d, env={**ENV, "PW_SAVED": f"{H}/saved/{task}.txt"}, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=420)
        ev = [json.loads(l) for l in open(log) if l.startswith("{")]; end = [e for e in ev if e.get("type") == "result"][-1]; sid = end["session_id"]
        turns.append({"person": say, "agent": end["result"], "denied": len(end.get("permission_denials", []))})
        if os.path.exists(f"{d}/{task}.js"): break
        asked = person(task, end["result"]); turns[-1]["asked"] = asked
        say = "\n".join(f"{i}. {a['question']}: " + (" ".join(s["wants"][p - 1][1] for p in a["points"]) or DONT) for i, a in enumerate(asked, 1)) or DONT + " Please write it now."
    code = open(f"{d}/{task}.js").read() if os.path.exists(f"{d}/{task}.js") else None
    json.dump({"name": name, "task": task, "group": group, "turns": turns, "code": code, "seconds": round(time.time() - t0), "files": sorted(os.listdir(d))}, open(f"{H}/runs/{name}.json", "w"), indent=1, ensure_ascii=False)
    return name, group, task, len(turns), sum(len(t.get("asked", [])) for t in turns), sorted({p for t in turns for a in t.get("asked", []) for p in a["points"]}), code is not None

if __name__ == "__main__":
    os.makedirs("/tmp/pw-work", exist_ok=True); a = sys.argv[1:]
    if a[:1] == ["all"]:
        lines = a[1:] or ["none", "plain", "once", "tool"]; r = random.Random(7); jobs = [(t, g) for t in SHEET if t != "double" for g in ("none", "plain", "once", "tool")]; r.shuffle(jobs)
        jobs = [(f"t{i:02d}", t, g) for i, (t, g) in enumerate(jobs, 1) if g in lines and not os.path.exists(f"{H}/runs/t{i:02d}.json")]
    else: jobs = list(zip(a[::3], a[1::3], a[2::3]))
    with cf.ThreadPoolExecutor(6) as pool:
        for f in cf.as_completed({pool.submit(talk, *j): j for j in jobs}):
            try: print(*f.result(), flush=True)
            except Exception as e: print("BROKE", repr(e)[:300], flush=True)
