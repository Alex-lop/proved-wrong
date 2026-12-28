"""Looked at after counting: does the most common program give the author's answer on the input the tool asked about? For the tasks where it was right already."""
import collections, json, run, count2_run as c2
R = json.load(open("test/results.json"))["tasks"]; N = collections.defaultdict(list)
for r in R:
    if not (r["steps"] and r["before"]): continue
    E = json.load(open(f"test/{r['id']}.json"))["events"]; P = [x for x in E if x["type"] == "program"]; I = next(x["tests"] for x in E if x["type"] == "tests"); s = r["steps"][0]
    a, b = c2.careful([x["code"] for x in P], I), c2.careful([x["code"] for x in P], I); outs = [y if y.count("!") < x.count("!") else x for x, y in zip(a, b)]
    live = [i for i, o in enumerate(outs) if any(x != "!" for x in o)]; got = outs[run.common(outs, live)][I.index(s["input"])]
    N["no result from the author" if s["right"] is None else "same" if run.same(got, s["right"]) else "different"].append(r["id"])
print({k: (len(v), v) for k, v in N.items()})
