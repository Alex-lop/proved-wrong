import concurrent.futures as cf, glob, json, os, random, re, subprocess, sys
sys.path.insert(0, ".."); os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath("..")); import drive as D
R = [json.load(open(f)) for f in sorted(glob.glob("../runs/s[0-9][0-9].json"))]; R = [r for r in R if r["group"] != "none"]; r_ = random.Random(6); r_.shuffle(R); key, Q, prompts = {}, {}, {}
for task in ("removeExtension", "joinNames", "overlaps"):
    talks = []
    for L, r in zip("ABCDEFGHI", [x for x in R if x["task"] == task]):
        key[task + L] = r["name"]; seen, n, text, todo = set(), 0, [f"=== Talk {L}"], []
        for t in r["turns"]:
            if "asked" not in t: continue
            text.append("AGENT: " + D.re.sub(r"(/private)?/tmp/pw-work/\w+", "/work", t["agent"])); qs = []
            for a in t["asked"]:
                n += 1; new = set(a["points"]) - seen; label = "wish" if new else "again" if a["points"] else None; seen |= set(a["points"])
                Q[f"{task}{L}{n}"] = {"run": r["name"], "group": r["group"], "task": task, "question": a["question"], "label": label}; qs.append(f"{L}{n}. {a['question']}"); todo += [f"{L}{n}"] * (label is None)
            text.append("QUESTIONS IN IT:\n" + "\n".join(qs))
        text.append("Sort these: " + (", ".join(todo) or "none")); talks.append("\n".join(text))
    prompts[task] = open("ask.txt").read().replace("{task}", D.SHEET[task]["task"]).replace("{talks}", "\n\n".join(talks))
json.dump(key, open("key.json", "w"), indent=1)
def vote(j):
    task, i = j; d = f"/tmp/pw-work/v{task}{i}"; os.makedirs(d, exist_ok=True)
    for _ in range(2):
        p = subprocess.run(D.BASE + ["--tools", "", "--output-format", "json", "--no-session-persistence"], input=prompts[task], cwd=d, env=D.ENV, capture_output=True, text=True, timeout=500)
        try: x = json.loads(p.stdout); x = x if isinstance(x, dict) else x[-1]; v = json.loads(re.search(r"\{.*\}", x["result"], re.S)[0]); json.dump(v, open(f"vote-{task}-{i}.json", "w"), indent=1, ensure_ascii=False); return j, len(v)
        except (ValueError, TypeError, KeyError): pass
    return j, "BROKE " + p.stdout[:200]
with cf.ThreadPoolExecutor(9) as pool: print(*pool.map(vote, [(t, i) for t in prompts for i in (1, 2, 3)]), sep="\n")
json.dump(Q, open("questions.json", "w"), indent=1, ensure_ascii=False); print(len(Q), "questions,", sum(q["label"] is None for q in Q.values()), "to sort")
