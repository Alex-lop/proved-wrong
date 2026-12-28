"""Counts the sentences we tried for each request again, and compares them with the numbers on the page. python3 count.py"""
import collections, json, os
H = os.path.dirname(os.path.abspath(__file__)); load = lambda f: json.load(open(f"{H}/{f}")); runs = load("runs.json"); tried = collections.Counter()
s = open(f"{H}/../../docs/meant-data.js").read(); page = json.loads(s[s.index("["):].rstrip().rstrip(";"))
says = {d["req"]: {r["say"]["s"] for r in d["readings"] if r.get("say") and r["say"].get("s")} for d in page}
for f in ("say.runs.json", "say2.runs.json", "say3.runs.json"):
    for o in load(f):
        if any(p.get("out") for p in o["programs"]) and not all(x.lstrip('"').startswith("!") for x in o["key"]): tried[runs[o["i"]]["req"]] += 1  # a group that only crashes gets no sentence on the page
tried[load("say-fix.json")[0]["req"]] += load("say-fix.json")[0]["more"]
for d in page:
    n = sum(r["say"].get("tried") or 0 for r in d["readings"] if r.get("say"))
    if d["req"] in tried: assert n == tried[d["req"]], (d["req"], "page", n, "files", tried[d["req"]]); print(n, "sentences:", d["req"])
