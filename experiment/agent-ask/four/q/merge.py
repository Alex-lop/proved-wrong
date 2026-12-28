import collections, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); Q = json.load(open("questions.json")); V = {t: [json.load(open(f"vote-{t}-{i}.json")) for i in (1, 2, 3)] for t in ("removeExtension", "joinNames", "overlaps")}; full = split = 0
for k, q in Q.items():
    v = [x.get(k[len(q["task"]):], {}) for x in V[q["task"]]]; q["example"] = sum(bool(x.get("example")) for x in v) >= 2
    if q["label"] is None:
        q["votes"] = [x.get("label") for x in v]; top, n = collections.Counter(q["votes"]).most_common(1)[0]; q["label"] = top if n >= 2 else "unclear"; full += n == 3; split += n < 2
        q["inputs"] = [x["input"] for x in v if x.get("label") == q["label"] and isinstance(x.get("input"), list)] if q["label"] in ("ordinary", "broken") else []
print("sorted by vote:", full, "all three agree,", split, "without a majority"); json.dump(Q, open("sorted.json", "w"), indent=1, ensure_ascii=False)
