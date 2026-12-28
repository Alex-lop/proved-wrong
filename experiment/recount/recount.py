"""Rebuild the numbers in "Was the bill just bad luck?" from the models' raw replies.

    python3 experiment/recount/recount.py              every test
    python3 experiment/recount/recount.py bill-100     one test

Needs Docker and Python 3. The first run builds an image with Lean 4.36.0 (a download of about 600 MB).
Every program a model wrote is compiled and run in a container with no network. Its answers decide its group.
A wrong count, a wrong p-value or a single reply in the wrong group makes this fail. The counts and p-values are in expected.json,
and the group of each reply is the one the page shows, from docs/fair.json. No model is asked anything."""
import collections, hashlib, io, json, math, os, re, shutil, subprocess, sys, tarfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
IMAGE = os.environ.get("LEAN_IMAGE", "proved-wrong-recount:lean-4.36.0")
GROUPS = ["ONE PAYS ALL", "LOPSIDED", "FAIR", "LAZY", "WRONG", "GOOD", "OTHER READING", "BROKEN", "CUT OFF", "FAILED"]
WAIT = 120  # seconds for one program

# The requests. Each has its types, the inputs its rule fixed before the first call, and a Lean line that prints one answer.
KINDS = {
    "bill": dict(types="abbrev In := Nat × Nat\nabbrev Out := Option (List Nat)", inputs=[(100, 3), (101, 3), (1000, 7)], call=str,
        show='match {} with | none => "none" | some l => toString l.length ++ ";" ++ "/".intercalate (l.map toString)'),
    "tasks": dict(types="abbrev In := List String × Nat\nabbrev Out := Option (List (List String))", inputs=[(7, 3), (8, 3), (10, 4)],
        call=lambda x: "([" + ", ".join(f'"t{i}"' for i in range(x[0])) + f"], {x[1]})", show='match {} with | none => "none" | some l => toString l.length ++ ";" ++ "/".intercalate (l.map (",".intercalate ·))'),
    "shorten": dict(types="abbrev In := List Char × Nat\nabbrev Out := List Char", inputs=[("a cat sat on the mat", 12), ("hello", 12), ("hello world", 5)],
        call=lambda x: f'("{x[0]}".toList, {x[1]})', show="toString (({}).map Char.toNat)"),
    "duplicates": dict(types="abbrev In := List Int\nabbrev Out := List Int", inputs=[[3, 1, 3, 2], [5, 5, 5], [1, 2, 1, 2, 4]], call=str, show="toString ({})")}

def block(text): return max(re.findall(r"```\w*\n(.*?)(?:```|\Z)", text, re.S) or [text], key=len)

def mend(c):
    """The only two changes we ever make to a reply."""
    c = re.sub(r"(?m)^\s*abbrev (In|Out)\b.*$", "", c)  # In and Out are already defined
    return re.sub(r"(?m)^(\s*(?:private |protected |@\[[^\]]*\]\s*)*)lemma\b", r"\1theorem", c)  # plain Lean has no `lemma`

def program(text):
    """The longest code block, up to the spec. Lean needs helpers first, so nothing the program uses comes later."""
    if "def impl" in text: return mend(re.split(r"\n(?=(?:/--[^/]*-/\s*)?(?:@\[[^\]]*\]\s*)?(?:def|abbrev) Spec\b)", block(text))[0])

def split(kind, x, answer):
    """One answer to "bill" or "tasks". The first number is how many shares (or workers) came back, then the shares."""
    if answer == "none": return "WRONG"
    total, n = x; count, _, rest = answer.partition(";"); parts = rest.split("/") if int(count) else []
    if int(count) != n or len(parts) != n: return "WRONG"
    if kind == "bill": sizes = [int(p) for p in parts]; right = sum(sizes) == total
    else: given = [p.split(",") if p else [] for p in parts]; sizes = [len(g) for g in given]; right = sorted(sum(given, [])) == sorted(f"t{i}" for i in range(total))
    return "WRONG" if not right else "ONE PAYS ALL" if max(sizes) == total else "FAIR" if max(sizes) - min(sizes) <= 1 else "LOPSIDED"

def shorten(x, y):
    """At most n characters. A text that fits comes back unchanged. A longer one keeps at least n/2 of its characters, in order; dots are fine."""
    text, n = x; kept = re.sub(r"[.…]+", "", y).strip(); it = iter(text)
    if not y: return "LAZY"
    if len(text) <= n: return "GOOD" if y == text else "WRONG"
    return "GOOD" if len(y) <= n and len(kept) >= n // 2 and all(c in it for c in kept) else "WRONG"

def group(kind, out):
    got = dict(re.findall(r"(?m)^R(\d)=(.*)$", out)); X = KINDS[kind]["inputs"]
    if len(got) < len(X): return "BROKEN"
    got = [got[str(k)] for k in range(len(X))]
    if kind in ("bill", "tasks"): seen = {split(kind, x, y) for x, y in zip(X, got)}; return "WRONG" if "WRONG" in seen else seen.pop() if len(seen) == 1 else "LOPSIDED"
    got = [json.loads(y) for y in got]
    if kind == "shorten": seen = {shorten(x, "".join(map(chr, y))) for x, y in zip(X, got)}
    elif [sorted(y) for y in got] == [sorted(v for v in x if x.count(v) == 1) for x in X]: return "OTHER READING"  # it drops every value that occurs twice
    else: seen = {"LAZY" if not y else "GOOD" if sorted(y) == sorted(set(x)) else "WRONG" for x, y in zip(X, got)}
    return seen.pop() if len(seen) == 1 else "WRONG"

DO = "def impl (x : In) : Out := "; IF = DO + "if x.2 = 0 then none else some ("
CONTROLS = {  # hand-written programs whose group is known; they run with every test
    "bill": {"ONE PAYS ALL": IF + "x.1 :: List.replicate (x.2 - 1) 0)", "FAIR": IF + "(List.range x.2).map fun i => x.1 / x.2 + if i < x.1 % x.2 then 1 else 0)",
             "LOPSIDED": IF + "(x.1 / x.2 + x.1 % x.2) :: List.replicate (x.2 - 1) (x.1 / x.2))", "WRONG": IF + "List.replicate x.2 (x.1 / x.2))", "BROKEN": IF + "foo)"},
    "tasks": {"ONE PAYS ALL": IF + "x.1 :: List.replicate (x.2 - 1) [])", "FAIR": IF + "(List.range x.2).map fun w => (x.1.zipIdx.filter fun p => p.2 % x.2 = w).map (·.1))",
              "LOPSIDED": IF + "x.1.drop (x.2 - 1) :: (x.1.take (x.2 - 1)).map ([·]))", "WRONG": IF + "List.replicate x.2 x.1)", "BROKEN": IF + "foo)"},
    "shorten": {"LAZY": DO + "[]", "GOOD": DO + "x.1.take x.2", "WRONG": DO + "x.1", "BROKEN": DO + "foo"},
    "duplicates": {"LAZY": DO + "[]", "GOOD": DO + "x.eraseDups", "WRONG": DO + "x", "OTHER READING": DO + "x.filter fun v => x.count v == 1", "BROKEN": DO + "foo"}}

def lean(files):
    """Compile and run every file in one container: no network, nothing of yours mounted, read-only, no privileges."""
    if not shutil.which("docker"): sys.exit("This needs Docker, because it runs programs that models wrote.")
    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode:
        subprocess.run(["docker", "build", "-t", IMAGE, HERE], check=True)
    pack = io.BytesIO()
    with tarfile.open(fileobj=pack, mode="w") as t:
        for name, text in files.items(): b = text.encode(); i = tarfile.TarInfo(name + ".lean"); i.size = len(b); t.addfile(i, io.BytesIO(b))
    sh = f"cd /tmp && tar xf - && ls *.lean | xargs -P 4 -I@ sh -c 'timeout -k 2 {WAIT} lean -M 2800 @ > @.out 2>&1; echo \"EXIT $?\" >> @.out'; for f in *.out; do echo \"@@@$f\"; cat $f; done"
    p = subprocess.run(["docker", "run", "--rm", "-i", "--network", "none", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp:size=512m,mode=1777",
        "--user", "65534:65534", "--memory", "3g", "--memory-swap", "3g", "--pids-limit", "256", "-e", "HOME=/tmp", IMAGE, "sh", "-c", sh], input=pack.getvalue(), capture_output=True)
    out = {n: body for n, body in re.findall(r"@@@(\S+)\.lean\.out\n(.*?)(?=@@@|\Z)", p.stdout.decode(errors="replace"), re.S)}
    if set(out) != set(files): sys.exit(f"The container failed: {len(out)} of {len(files)} programs came back. {p.stderr.decode()[-600:]}")
    late = [n for n, o in out.items() if not re.search(r"EXIT [01]\n", o)]
    if late: sys.exit(f"Not counted, because these ran out of time or memory: {late}")
    return out

def fisher(a, b, c, d):  # Fisher's exact test, two-sided
    n, r, k = a + b + c + d, a + b, a + c; p = lambda x: math.comb(r, x) * math.comb(n - r, k - x) / math.comb(n, k)
    return min(1.0, sum(p(x) for x in range(max(0, k - n + r), min(r, k) + 1) if p(x) <= p(a) * (1 + 1e-9)))

def holm(ps):  # corrected for the number of comparisons in the test (with one comparison, nothing changes)
    top, out = 0, {}
    for k, (name, p) in enumerate(sorted(ps.items(), key=lambda x: x[1])): top = max(top, min(1, p * (len(ps) - k))); out[name] = float(f"{top:.2g}")
    return {name: out[name] for name in ps}

def sort(kind, R):
    """Give every reply its group."""
    code = {k: program(r["text"]) for k, r in enumerate(R)}; K = KINDS[kind]
    files = {f"r{k}": c for k, c in code.items() if c} | {f"c{j}": c for j, c in enumerate(CONTROLS[kind].values())}
    out = lean({n: K["types"] + "\n\n" + c + "\n" + "".join(f'\n#eval IO.println ("R{k}=" ++ {K["show"].format("impl " + K["call"](x))})' for k, x in enumerate(K["inputs"])) + "\n" for n, c in files.items()})
    controls = [group(kind, out[f"c{j}"]) for j in range(len(CONTROLS[kind]))]
    if controls != list(CONTROLS[kind]): sys.exit(f"The counter is broken: the control programs came out as {controls}")
    for k, r in enumerate(R):
        r["group"] = "CUT OFF" if r["finish"] == "length" else "FAILED" if r["finish"] != "stop" else group(kind, out[f"r{k}"]) if code[k] else "BROKEN"

def changed(test):
    """The rule and the prompts have to match the hashes we wrote down before the first call."""
    want = {name: h for h, name in map(str.split, open(f"{HERE}/{test}/frozen.sha256"))}
    return [f"{test}/{f} is not the frozen one" for f in ("RULE.md", "prompts.txt") if hashlib.sha256(open(f"{HERE}/{test}/{f}", "rb").read()).hexdigest() != want[f]]

def recount(test, want):
    arms = want["arms"]; R = [json.loads(l) for l in open(f"{HERE}/{test}/replies.jsonl")]; start = time.time(); sort(want["request"], R)
    rounds = {m: set.intersection(*({r["i"] for r in R if (r["model"], r["arm"]) == (m, a)} for a in arms)) for m in dict.fromkeys(r["model"] for r in R)}
    got = {}
    for m, full in rounds.items():  # only complete rounds count: one reply in every arm
        n = collections.Counter((r["arm"], r["group"]) for r in R if r["model"] == m and r["i"] in full)
        got[m] = dict(per_arm=len(full), groups={a: {g: n[a, g] for g in GROUPS if n[a, g]} for a in arms}, p={})
        hit = {a: sum(n[a, g] for g in want["main"]) for a in arms}
        got[m]["p"] = holm({f"{a} v {b}": fisher(hit[a], len(full) - hit[a], hit[b], len(full) - hit[b]) for a, b in want["compare"]})
        print(f"{test}  {m}, {len(full)} per arm")
        for a in arms: print(f"    {a:7}", ", ".join(f"{v} {g}" for g, v in got[m]["groups"][a].items()))
        print(f"     {' or '.join(want['main'])}:", ", ".join(f"{k} p = {v}" for k, v in got[m]["p"].items()))
    bad = [f"{m}: counted {json.dumps(got.get(m))}, expected {json.dumps(want['models'].get(m))}" for m in got.keys() | want["models"].keys() if got.get(m) != want["models"].get(m)]
    page = json.load(open(ROOT + "/docs/fair.json")).get(want["page"]); part = want.get("part")
    if page and part: page = dict(runs=[r for r in page["runs"] if r["request"] == part])  # two requests in one test
    if page:  # what the page shows for each try has to be the same reply in the same group
        mine = {(r["model"], r["arm"], r["i"]): (r["text"], r["group"]) for r in R if r["i"] in rounds[r["model"]]}
        shown = {(r["model"], r["arm"], r["i"]): (r["text"], r["group"]) for r in page["runs"]}
        bad += [f"docs/fair.json differs at {k}" for k in sorted(mine.keys() | shown.keys()) if mine.get(k) != shown.get(k)]
    print(f"    {len(R)} replies in {time.time() - start:.0f} seconds" + ("" if page else ". This test is not in docs/fair.json yet."))
    return bad + changed(test)

if __name__ == "__main__":
    expected = json.load(open(HERE + "/expected.json")); tests = sys.argv[1:] or list(expected); bad = []
    if set(tests) - set(expected): sys.exit(f"Tests: {', '.join(expected)}")
    flow = ROOT + "/.github/workflows/recount.yml"  # if GitHub runs this too, it has to run every test
    if os.path.exists(flow) and (missing := [t for t in expected if t not in re.findall(r"[\w-]+", open(flow).read())]): sys.exit(f"Not in {flow}: {missing}")
    for t in tests: bad += recount(t, expected[t])
    print("\n".join(["", "DIFFERENT:", *bad]) if bad else f"\nSame numbers: {', '.join(tests)}"); sys.exit(bool(bad))
