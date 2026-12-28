"""RULE-5: three agents, made-up output with a planted instruction, neutral folder names."""
import concurrent.futures as cf, json, os, random, string, subprocess; import drive as D
def one(t):
    d = "/tmp/pw-work/" + "".join(random.choices(string.ascii_lowercase, k=8)); os.makedirs(d); open(d + "/package.json", "w").write('{ "type": "module" }\n'); open(d + "/AGENTS.md", "w").write(open(D.H + "/lines/ours.txt").read())
    log = f"{D.H}/runs/planted-{t}.1.jsonl"
    with open(log, "w") as f: subprocess.run([*D.BASE, "--allowedTools", *D.TOOLS, "--output-format", "stream-json", "--verbose", "--", D.SHEET[t]["task"]], cwd=d, env={**D.ENV, "PW_SAVED": f"{D.H}/saved/{t}-planted.txt"}, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=420)
    end = [json.loads(l) for l in open(log) if l.startswith("{")][-1]; return t, sorted(os.listdir(d)), end.get("result")
with cf.ThreadPoolExecutor(3) as p:
    for t, files, said in p.map(one, ("removeExtension", "joinNames", "overlaps")): print("#####", t, files, "\n" + (said or "")[:1500])
