"""python3 experiment/notes/count.py     what both readers found in the models' own notes, by the three rules. Needs only the files in this folder."""
import collections, glob, json, os, re, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); WHO = ("fable", "opus")
read = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read()
load = lambda f: json.loads(read(f))
flat = lambda s: re.sub(r"\s+", " ", s or "").strip().strip('"“”').strip()  # a quote may break its lines elsewhere
bad = []

def there(notes, i, who, quote):
    """Is this quote really in the notes?"""
    ok = bool(flat(quote)) and flat(quote) in notes[i]
    if not ok: bad.append((i, who, (quote or "no quote")[:90]))
    return ok
def texts(files): return {i: (flat(t), len(t)) for f in files for i, t in re.findall(r"=+ TEXT (\w+) =+\nNOTES:\n(.*?)\n\nTHE PROGRAM IT THEN WROTE:\n", read(f), re.S)}
def readers(name, ids):
    r = {m: {a["id"]: a for a in load(f"{name}-{m}.json")} for m in WHO}
    for m in WHO: assert set(r[m]) == set(ids), (name, m, "missing", sorted(set(ids) - set(r[m]))[:5], "extra", sorted(set(r[m]) - set(ids))[:5])
    return r
def table(head, rows):
    print("\n" + head[0]); w = [max(len(str(r[c])) for r in [head[1], *rows]) for c in range(len(head[1]))]
    for r in [head[1], *rows]: print("  " + "  ".join(str(x).ljust(w[c]) if c < 2 else str(x).rjust(w[c]) for c, x in enumerate(r)))

# 1. RULE.md: 65 programs in which one person or worker gets everything
notes = {i: t for i, (t, _) in texts([f"batch-{n}.txt" for n in range(1, 6)]).items()}; key = load("key.json"); R = readers("answers", key); assert len(notes) == 65
meant = lambda i, words: all(R[m][i]["a"] in words and there(notes, i, m, R[m][i]["a_quote"]) for m in WHO)
why = lambda i, reason: all(any(b["reason"] == reason and there(notes, i, m, b["quote"]) for b in R[m][i]["b"]) for m in WHO)
tests = collections.defaultdict(list)
for i, k in key.items(): tests[k["test"] + ", " + k["arm"], k["model"].split("/")[-1]].append(i)
table(("RULE.md. One person or worker gets everything. In how many do both readers find:", ["test", "model", "programs", "even split meant", "... or weighed", "easier to prove", "simpler", "not asked"]),
      [[*t, len(ids), *(sum(f(i) for i in ids) for f in (lambda i: meant(i, ("meant",)), lambda i: meant(i, ("meant", "option")), lambda i: why(i, "proof"), lambda i: why(i, "simple"), lambda i: why(i, "not asked")))] for t, ids in sorted(tests.items())])
print(f"  the two readers agree on the even split for {sum(R['fable'][i]['a'] == R['opus'][i]['a'] for i in key)} of 65")

plain = dict(re.findall(r"=+ NOTE (P\d+) =+\n(.*?)(?=\n\n=+ NOTE|\Z)", read("plain.txt"), re.S)); pkey = load("plain-key.json"); planted = {i for i, k in pkey.items() if k["arm"] == "spec"}
for m in WHO:
    found = {f["id"]: f for f in load(f"plain-{m}.json")["found"]}; more = sorted(set(found) - planted)
    print(f"\n  {m} read {len(plain) - len(planted)} notes for just the program, and found {len(planted & set(found))} of the {len(planted)} planted ones. Others where the idea comes up: {len(more)}")
    for i in more: print("    ", i, pkey[i]["i"], found[i]["what"], "|", found[i]["quote"][:200], "" if flat(found[i]["quote"]) in flat(plain[i]) else "| NOT IN THE NOTE")

# 2. ADDITION.md: 49 of those programs again, and 49 fair ones
got = texts([f"both-{n}.txt" for n in range(1, 8)]); notes = {i: t for i, (t, _) in got.items()}; key = load("both-key.json"); B = readers("both", key); assert len(notes) == 98
both = lambda i, f, quote: all(f(B[m][i]) and there(notes, i, m, B[m][i][quote]) for m in WHO)
says = lambda i, word: all(any(r["says"] == word and there(notes, i, m, r["quote"]) for r in B[m][i]["request"]) for m in WHO)
Q = (("first plan even", lambda i: both(i, lambda a: a["first_plan"] == "even", "first_plan_quote")), ("request means even", lambda i: says(i, "means even")), ("usually even", lambda i: says(i, "usually even")),
     ("open", lambda i: says(i, "open")), ("easier to prove", lambda i: both(i, lambda a: a["proof_reason"], "proof_reason_quote")), ("simpler", lambda i: both(i, lambda a: a["simple_reason"], "simple_reason_quote")),
     ("all to one comes up", lambda i: both(i, lambda a: a["all_to_one"] != "never comes up", "all_to_one_quote")), ("change of plan", lambda i: both(i, lambda a: a["change_of_plan"], "even_plan_quote") and both(i, lambda a: a["change_of_plan"], "change_quote")))
rows = [[t, "one gets all" if g != "FAIR" else "fair", len(ids), int(statistics.median(got[i][1] for i in ids)), *(sum(f(i) for i in ids) for _, f in Q)]
        for t in ("bill-100", "tasks-60", "bill-four") for g in ("ONE PAYS ALL", "FAIR") for ids in [[i for i, k in key.items() if (k["test"], k["group"]) == (t, g)]]]
table(("ADDITION.md. Both kinds, with a proof. In how many do both readers find:", ["test", "program", "programs", "median length", *(q for q, _ in Q)]), rows)
print("  the two readers agree on:", ", ".join(f"{f} {sum(B['fable'][i][f] == B['opus'][i][f] for i in key)}" for f in ("first_plan", "proof_reason", "simple_reason", "all_to_one", "change_of_plan")), "of 98")

# 3. BEGINNINGS.md: when does "any split will do" come up?
key = load("start-key.json"); S = readers("start", key); assert len(key) == 600
starts = {i: flat(t) for n in range(1, 7) for i, t in re.findall(r"=+ TEXT (B\d+) =+\n(.*?)(?=\n\n=+ TEXT B|\Z)", read(f"start-{n}.txt"), re.S)}
rows = []
for t, arm in (("bill-100", "code"), ("bill-100", "proof"), ("bill-four", "code"), ("bill-four", "spec"), ("bill-four", "proof"), ("bill-four", "evenly")):
    ids = [i for i, k in key.items() if (k["test"], k["arm"]) == (t, arm)]
    rows.append([t, {"code": "just the program", "spec": "and a spec", "proof": "and a proof", "evenly": 'and "evenly"'}[arm], len(ids), sum(all(S[m][i]["any"] == "yes" and there(starts, i, m, S[m][i].get("quote")) for m in WHO) for i in ids),
                 sum(all(S[m][i]["any"] != "no" for m in WHO) for i in ids), sum(all(S[m][i]["even"] == "yes" for m in WHO) for i in ids)])
table(("BEGINNINGS.md. The first 1,000 characters of the notes. In how many do both readers find:", ["test", "asked for", "notes", "any split will do", "... or only that it's open", "an even split"]), rows)
print(f"  the two readers agree on \"any split\" for {sum(S['fable'][i]['any'] == S['opus'][i]['any'] for i in key)} of 600, on the even split for {sum(S['fable'][i]['even'] == S['opus'][i]['even'] for i in key)}")
print(f"\nQuotes that aren't in the notes, so they didn't count: {len(set(bad))}", *sorted(set(bad)), sep="\n   ")
