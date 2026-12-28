"""The counts in BASELINE.md's order, from baseline-count.json. "couldn't run" is never "not found"."""
import collections, hashlib, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "baseline-count.json"))["specs"]
for k, v in d.items():  # the same Specs as in the published runs
    m, slug = k.split("/")[1].split("|"); spec = json.load(open(f"../../nebius/runs/{m}/{slug}.json"))["first_spec"]["lean"]
    assert hashlib.sha256(spec.encode()).hexdigest() == v["spec_sha256"], k
g = collections.defaultdict(list)
for k, v in d.items():
    m, slug = k.split("|"); g["DeepSeek-V4-Pro, blind" if "V4-Pro" in m else "V4.1-Flash, " + v["group"]].append((slug, v))
for name, rows in sorted(g.items()):
    ok = [r for r in rows if "skipped" not in r[1]]
    print(f"\n{name}: {len(rows)} Specs attacked, {len(rows) - len(ok)} with nothing judged\n  ours, free: {sum(v['ours'] for _, v in ok)} of {len(ok)}")
    for m in ("R1", "R2", "R3"):
        ran = [(s, v) for s, v in ok if "couldnt_run" not in v[m]]; per = [sum(bool(v[m]["seeds"][i]["found"]) for _, v in ran) for i in range(5)]
        print(f"  {m}: average {sum(per) / 5:g} (lowest {min(per)}, highest {max(per)}) of {len(ran)}; couldn't run: {[(s, v[m]['couldnt_run'][:40]) for s, v in ok if 'couldnt_run' in v[m]]}; gave up: {sum('gave up' in str(x.get('note')) for _, v in ran for x in v[m]['seeds'])}")
    for s, v in ok:
        f = {m: sum(bool(x["found"]) for x in v[m]["seeds"]) for m in ("R1", "R2", "R3")}
        if v["ours"] or any(f.values()): print("   ", s, "| N", v["n"], "| ours", v["ours_by"], "|", f)
