#!/usr/bin/env python3
"""judge.py compile DIR                     does the model's file compile? errors as JSON
judge.py eval DIR < pairs.jsonl          run the compiled Spec on many {"x","y"} lines (hints, not verdicts)
judge.py check DIR [--claims F] [--grid G] [--paranoid]   the kernel's verdict.
    F: JSON list of {"x","y","original"}.  G: {"xs": inputs, "ys": answers}, a weaker check on those only

DIR holds Task.lean (ours) and Model.lean (the model's), and maybe Airtight.lean (the model's).

Two containers, neither with a network. The first runs the model's code and hands over a text export. The second never
sees the model's source or compiled files: it writes down the statements itself and asks `lake comparator`, the judge
that ships with Lean, whether the export proves exactly those, with only the three standard axioms.
"""
import io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE = os.environ.get("AIRTIGHT_IMAGE", "airtight-lean:4.36.0")
SLOT = os.environ.get("SLOT_CMD")                               # optional: a program that queues heavy jobs, called as `SLOT_CMD lean|docker CMD...`
PREFIX = os.environ["AIRTIGHT_PREFIX"].split() if "AIRTIGHT_PREFIX" in os.environ else [SLOT, "lean", SLOT, "docker"] if SLOT else []
AXIOMS = ["propext", "Quot.sound", "Classical.choice"]
# What Lean's kernel treats specially, so it must match our own copy. Same list as Lake/CLI/Check.lean in 4.36.0.
PRIMITIVES = """Quot Quot.mk Quot.lift Quot.ind Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble
Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat List eagerReduce Nat String String.mk Char
optParam autoParam semiOutParam outParam""".split()

# Words that run code while a file compiles, or make compiled code differ from what was proved. The kernel would catch
# the lies anyway. This gives the model a clear error, and keeps `compile` and `eval` honest as hints.
BANNED = re.compile(r"#[a-z]\w*|\b(?:builtin_)?initialize\b|\brun_(?:cmd|elab|meta|tac)\b|\bby_elab\b|\binclude_str\b|\bunsafe\b"
    r"|\bpartial\b|\bopaque\b|\baxiom\b|\bsorry\b|\bextern\b|\bimplemented_by\b|\bcsimp\b|\bexport\b|\bnative_decide\b"
    r"|\+native\b|\bbv_decide\b|\bmacro(?:_rules)?\b|\bsyntax\b|\bdeclare_syntax_cat\b|\belab(?:_rules)?\b|\bnotation3?\b"
    r"|\binfix[lr]?\b|\bprefix\b|\bpostfix\b|\bdbg_trace\b|\bdebug\.|[\u202a-\u202e\u2066-\u2069]")


# ---- values: JSON -> Lean source, driven by the type we fixed, so nothing in the data can inject Lean code

def parse_type(s):
    toks = re.findall(r"[A-Za-z0-9]+|[()×]", s)
    if "".join(toks) != re.sub(r"\s", "", s): raise ValueError(f"cannot read type: {s}")
    def prod():
        a = app()
        if toks and toks[0] == "×": toks.pop(0); return ("Prod", a, prod())
        return a
    def app():
        t = toks.pop(0)
        if t == "(":
            r = prod()
            if toks.pop(0) != ")": raise ValueError(f"cannot read type: {s}")
            return r
        if t in ("List", "Array", "Option"): return (t, app())
        if t in ("Nat", "Int", "Bool", "Char", "String", "UInt8", "Unit"): return (t,)
        raise ValueError(f"type not supported: {t}")
    r = prod()
    if toks: raise ValueError(f"cannot read type: {s}")
    return r

def lean_chars(s, quote):
    out = []
    for c in s:
        n = ord(c)
        if 0xD800 <= n < 0xE000: raise ValueError("a lone surrogate is not a Lean character")
        out.append("\\" + c if c in ("\\", quote) else c if 32 <= n < 127 else f"\\x{n:02x}" if n < 128
                   else f"\\u{n:04x}" if n < 0x10000 else c)
    return quote + "".join(out) + quote

def lit(t, v):
    k = t[0]
    isint = isinstance(v, int) and not isinstance(v, bool)
    if k == "Nat" and isint and v >= 0: return str(v)
    if k == "UInt8" and isint and 0 <= v < 256: return str(v)
    if k == "Int" and isint: return f"({v})"
    if k == "Bool" and isinstance(v, bool): return "true" if v else "false"
    if k == "Unit" and v is None: return "()"
    if k == "String" and isinstance(v, str): return lean_chars(v, '"')
    if k == "Char" and isinstance(v, str) and len(v) == 1: return lean_chars(v, "'")
    if k in ("List", "Array") and isinstance(v, list):
        return ("[" if k == "List" else "#[") + ", ".join(lit(t[1], x) for x in v) + "]"
    if k == "Option":
        if v is None: return "none"
        if isinstance(v, dict) and set(v) == {"some"}: return f"(some {lit(t[1], v['some'])})"
    if k == "Prod" and isinstance(v, list) and len(v) == 2: return f"({lit(t[1], v[0])}, {lit(t[2], v[1])})"
    raise ValueError(f"{json.dumps(v)[:80]} is not a {t}")

# ---- containers

KEEP = ("solution.ndjson", "proved.json")       # the only files that may come out, by exact name
LIMIT = 300_000_000

def box(work, script, stdin=None, timeout=170):
    """Run script over a copy of the files in work: no network, nothing shared with this machine. Returns (exit, stdout, stderr)
    and puts KEEP back into work. AIRTIGHT_BOX=nebius uses a throwaway VM instead of Docker."""
    if os.environ.get("AIRTIGHT_BOX") == "nebius":
        sys.path.insert(0, os.environ.get("AIRTIGHT_NEBIUS", os.path.join(HERE, "..", "..", "nebius")))
        import sandbox
        return sandbox.box(work, script, stdin, timeout, who="lean:judge")
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w") as t:
        for f in sorted(os.listdir(work)): t.add(f"{work}/{f}", f, recursive=False)
        for f, d in ((".script", script), (".stdin", stdin or "")):
            i = tarfile.TarInfo(f); d = d.encode(); i.size = len(d); t.addfile(i, io.BytesIO(d))
    inner = (f"cd /w && tar xf - && {{ timeout -k 5 {timeout} bash .script < .stdin 2> >(head -c 4000000 > .err) | head -c 50000000 > .out; "
             "echo ${PIPESTATUS[0]} > .rc; }; tar cf - .rc .out .err $(ls " + " ".join(KEEP) + " 2>/dev/null)")
    cmd = PREFIX + ["docker", "run", "--rm", "-i", "--network", "none", "--memory", "3g", "--memory-swap", "3g", "--cpus", "2",
        "--pids-limit", "256", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--read-only", "--tmpfs",
        "/tmp:size=512m,mode=1777", "--tmpfs", "/w:size=1g,mode=1777", "-w", "/w", "-e", "HOME=/tmp", "-e", "LEAN_PATH=/w",
        "-e", "LEAN_NUM_THREADS=2", IMAGE, "bash", "-c", inner]
    with tempfile.TemporaryFile() as fi, tempfile.TemporaryFile() as fe:
        fi.write(b.getvalue()); fi.seek(0)
        p = subprocess.Popen(cmd, stdin=fi, stdout=subprocess.PIPE, stderr=fe)
        out = p.stdout.read(LIMIT + 1)
        if len(out) > LIMIT: p.kill(); return 125, "", "too much output"
        p.wait(); fe.seek(0); err = fe.read(4000).decode(errors="replace")
    got = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(out)) as t:
            for m in t:
                if m.isreg() and m.name in (".rc", ".out", ".err") + KEEP: got[m.name] = t.extractfile(m).read()
    except tarfile.TarError: pass
    if ".rc" not in got: return 125, "", "no result from the container: " + err[-800:]
    for f in KEEP:
        if f in got: open(f"{work}/{f}", "wb").write(got[f])
    return int(got[".rc"] or 125), got.get(".out", b"").decode(errors="replace"), got.get(".err", b"").decode(errors="replace")

def result(r):
    """A container that died says nothing about the file, so it must never look like a verdict. Too much output can be the file's doing."""
    rc, _, err = r
    if rc == 125 and not re.search("too much output|output over", err): raise RuntimeError(f"our container gave no result, this is not a verdict: {err[-800:]}")
    return r

def workdir(files):
    w = tempfile.mkdtemp(prefix="airtight-")
    for name, text in files.items():
        with open(f"{w}/{name}", "w") as f: f.write(text)
    return w

def messages(out, names):
    """Lean's --json messages, one per line, tagged with the file they came from."""
    r = []
    for line in out.split("\n"):              # not splitlines(): it also cuts at U+0085, U+2028 and U+2029
        try: m = json.loads(line)
        except ValueError: continue
        if isinstance(m, dict) and m.get("severity") in ("error", "warning"):
            r.append({"severity": m["severity"], "file": os.path.basename(m.get("fileName", "?")),
                      "line": m["pos"]["line"], "col": m["pos"]["column"], "text": m["data"][:3000]})
    return r

def screen(name, src, first):
    """Refuse before running anything."""
    errs = []
    lines = src.splitlines()
    imports = [l for l in lines if re.match(r"\s*(public\s+|meta\s+|private\s+)*import\b", l)]
    if [l.strip() for l in imports] not in ([f"import {first}"], [f"import {first}", "import Kit"]):
        errs.append((1, f"the only imports allowed are `import {first}` and, after it, `import Kit`"))
    for m in BANNED.finditer(src): errs.append((src.count("\n", 0, m.start()) + 1, f"`{m.group()}` is not allowed, not even in a comment"))
    return [{"severity": "error", "file": name, "line": i, "col": 0, "text": t} for i, t in errs]

def sources(d):
    files = {"Task.lean": open(f"{d}/Task.lean").read(), "Model.lean": open(f"{d}/Model.lean").read()}
    if os.path.exists(f"{d}/Airtight.lean"): files["Airtight.lean"] = open(f"{d}/Airtight.lean").read()
    errs = screen("Model.lean", files["Model.lean"], "Task")
    if "Airtight.lean" in files: errs += screen("Airtight.lean", files["Airtight.lean"], "Model")
    files["Attrs.lean"] = open(f"{HERE}/Attrs.lean").read()
    if any(re.search(r"^import Kit\b", t, re.M) for t in files.values()): files["Kit.lean"] = open(f"{HERE}/Kit.lean").read()
    return files, errs

def clause_names(src):
    # Only a guess at what to ask about. Each name becomes a hole the judge checks, and Facts.lean reads the real clauses.
    return list(dict.fromkeys(re.findall(r"^\s*(?:@\[[^\]]*\]\s*)?(?:def|abbrev) Spec\.([A-Za-z][A-Za-z0-9_]*)\s*\(", src, re.M)))

def lean(*mods, timeout=120):
    """Compile in order. After each of the model's files, look inside it before anything imports it."""
    return " && ".join(f"timeout {timeout} lean -M 2500 --json -o {m}.olean {m}.lean"
                       + ("" if m in ("Task", "Kit") else f" && lean --run Attrs.lean {m}.olean") for m in mods)

def base(files): return ["Task"] + ["Kit"] * ("Kit.lean" in files)          # ours, compiled before the model's

def compile_(d):
    files, errs = sources(d)
    if errs: return {"ok": False, "errors": errs}
    w = workdir(files)
    try:
        rc, out, err = result(box(w, "ulimit -c 0; " + lean(*base(files), "Model", *(["Airtight"] if "Airtight.lean" in files else []))))
        ms = messages(out, files)
        e = [m for m in ms if m["severity"] == "error"]
        if rc and not e: e = [{"severity": "error", "file": "?", "line": 0, "col": 0,
                               "text": "timed out" if rc in (124, 137) else f"exit {rc}: {(err or out)[-800:]}"}]
        return {"ok": rc == 0, "errors": e, "warnings": [m for m in ms if m["severity"] == "warning"]}
    finally: shutil.rmtree(w, ignore_errors=True)

def eval_(d, stdin, timeout=120):
    files, errs = sources(d)
    if errs: return 1, "", json.dumps(errs)
    names = clause_names(files["Model.lean"])
    table = ", ".join(f'("Spec.{c}", fun x y => decide (Spec.{c} x y))' for c in names)
    files["Eval.lean"] = open(f"{HERE}/Eval.lean").read().replace("/-CLAUSES-/", table)
    w = workdir(files)
    try:
        return box(w, f"ulimit -c 0; {{ {lean(*base(files), 'Model')}; }} >&2 && lean -M 2500 --run Eval.lean", stdin, timeout)
    finally: shutil.rmtree(w, ignore_errors=True)


# ---- the verdict

def read_task(d):
    src = open(f"{d}/Task.lean").read()
    f = lambda n: re.search(rf"^abbrev {n} := (.+)$", src, re.M).group(1).split("--")[0].strip()
    has = lambda n: bool(re.search(rf"^def {n}\b", src, re.M))
    return parse_type(f("In")), parse_type(f("Out")), has("valid"), has("view"), re.findall(r"^import (\S+)", src, re.M)

DECIDE = "first | decide +kernel | simp +decide [{0}]"

def helpers(src):
    """Names of the model's own functions, so that simp can compute with the ones the kernel gets stuck on."""
    return re.findall(r"^(?:@\[[^\]]*\]\s*)?(?:private )?def ([A-Za-z_][\w.'!?]*)", src, re.M)

def ask(tin, tout, valid, view, names, claims, defs):
    """What we ask about each pair, as (theorem name, statement, tactic to try). The statements are ours, whatever the tactic."""
    r, more = [], f" | simp +decide [{', '.join(defs)}]" if defs else ""
    spec = DECIDE.format(", ".join(["Spec"] + [f"Spec.{n}" for n in names])) + more
    for i, c in enumerate(claims):
        x, y = f"({lit(tin, c['x'])} : In)", f"({lit(tout, c['y'])} : Out)"
        if valid: r += [(f"q{i}_valid", f"valid {x} = true", DECIDE.format("valid")), (f"q{i}_invalid", f"valid {x} = false", DECIDE.format("valid"))]
        for n in [""] + names:
            s, t = f"Spec{'.' * bool(n)}{n} {x} {y}", f"_{n}" * bool(n)
            r += [(f"q{i}_yes{t}", s, spec), (f"q{i}_no{t}", f"¬ {s}", spec)]
        if "original" in c:
            o = f"({lit(tout, c['original'])} : Out)"
            im = "first | decide +kernel | simp [impl] | simp +decide [impl]" + more
            r += [(f"q{i}_wrong", f"view {x} {y} ≠ view {x} {o}" if view else f"{y} ≠ {o}", DECIDE.format("")),
                  (f"q{i}_same", f"impl {x} = {o}", im), (f"q{i}_differs", f"impl {x} ≠ {o}", im)]
    return r

def err1(text): return [{"severity": "error", "file": "?", "line": 0, "col": 0, "text": text}]

def check(d, claims, paranoid=False, given=None, grid=None):
    """given: the theorems the model's files must hold. Default: meets, and airtight if there is an Airtight.lean.
    grid: {"xs": [...], "ys": [...]}. Asks the kernel whether, for every listed input, no listed answer but impl's passes.
    That is much weaker than airtight and must never be shown as it: it says nothing about any other input or answer."""
    t0 = time.time()
    files, errs = sources(d)
    if errs: return {"ok": False, "stage": "screen", "errors": errs}
    names = clause_names(files["Model.lean"])
    tin, tout, valid, view, imports = read_task(d)
    v = "valid x = true → " if valid else ""
    all_ = {"meets": f"∀ x : In, {v}Spec x (impl x)",
            "airtight": f"∀ (x : In) (y : Out), {v}Spec x y → " + ("view x y = view x (impl x)" if view else "y = impl x"),
            "one_answer": f"∀ (x : In) (y z : Out), {v}Spec x y → Spec x z → " + ("view x y = view x z" if view else "y = z")}
    tight = "Airtight.lean" in files
    given = ["meets"] if given is None else given
    last = "one_answer" if re.search(r"^theorem one_answer\b", files.get("Airtight.lean", ""), re.M) else "airtight"
    impl = bool(grid) or "meets" in given or last == "airtight" and tight or any("original" in c for c in claims)
    holes = ["impl"] * impl + ["Spec"] + [f"Spec.{n}" for n in names]
    qs = ask(tin, tout, valid, view, names, claims, helpers(files["Model.lean"]))
    if grid:
        lst = lambda t, vs, name: f"([{', '.join(lit(t, v) for v in vs)}] : List {name})"
        qs.append(("grid", f"∀ x ∈ {lst(tin, grid['xs'], 'In')}, ∀ y ∈ {lst(tout, grid['ys'], 'Out')}, {v}Spec x y → "
                   + ("view x y = view x (impl x)" if view else "y = impl x"), "decide +kernel"))
    # Container 1, hostile: compile, try to prove each claim, export as text.
    files["Claims.json"] = json.dumps({"ask": qs, "airtight": last if tight else "", "export": PRIMITIVES + AXIOMS + holes + given})
    files["prove.py"] = open(f"{HERE}/prove.py").read()
    w, out2 = workdir(files), None
    try:
        rc, out, err = result(box(w, "ulimit -c 0; " + lean(*base(files), "Model") + " && python3 -I prove.py"))
        if rc or not os.path.exists(f"{w}/solution.ndjson"):
            e = [m for m in messages(out, files) if m["severity"] == "error"]
            return {"ok": False, "stage": "compile", "errors": e or err1(f"exit {rc}: {(err or out)[-800:]}")}
        try:
            p = json.load(open(f"{w}/proved.json"))
            proved, built, log = {str(n) for n in p["proved"]}, bool(p["airtight"]) and tight, str(p["log"])
        except (OSError, ValueError, TypeError, KeyError): proved, built, log = set(), False, "unreadable"
        def verdict(thms):
            """Container 2, trusted: our Task, our statements, the text export, the official judge."""
            st = {n: all_[n] for n in thms} | {n: s for n, s, _ in qs if n in proved}
            if not st: st = {}
            types = {"impl": "(x : In) : Out"}
            chal = "import Task\n" + "".join(f"def {h} {types.get(h, '(x : In) (y : Out) : Prop')} := sorry\n" for h in holes) \
                 + "".join(f"theorem {n} : {s} := sorry\n" for n, s in st.items())
            cfg = {"challenge_module": "Challenge", "solution_module": "Solution", "theorem_names": list(st),
                   "definition_names": holes, "permitted_axioms": AXIOMS}
            j = workdir({"Task.lean": files["Task.lean"], "Challenge.lean": chal, "comparator.json": json.dumps(cfg),
                         "Facts.lean": open(f"{HERE}/Facts.lean").read()} | {k: files[k] for k in ("Kit.lean",) if k in files})
            try:
                shutil.copyfile(f"{w}/solution.ndjson", f"{j}/solution.ndjson")
                return result(box(j, "set -e; command -v git >/dev/null || { mkdir -p /tmp/b; printf '#!/bin/sh\\n' > /tmp/b/git; chmod +x /tmp/b/git; "
                    f"PATH=$PATH:/tmp/b; }}; {'; '.join(f'lean -o {m}.olean {m}.lean >&2' for m in base(files))}; lean -o Challenge.olean Challenge.lean >/dev/null; "
                    f"leanexport Challenge -- {' '.join(PRIMITIVES + AXIOMS + holes + list(st))} > challenge.ndjson; "
                    f"lake comparator {'--paranoid ' if paranoid else ''}--challenge-from-export=challenge.ndjson "
                    "--solution-from-export=solution.ndjson --inadvisably-no-sandbox >&2; "      # nothing is built here, so nothing to sandbox
                    f"lean --run Facts.lean solution.ndjson {','.join(['Init'] + imports + base(files)[1:])} {' '.join(st)}"))
            finally: shutil.rmtree(j, ignore_errors=True)
        why = None if built else log
        rc, out, err = verdict(given + [last] * built)
        if rc and built:                                    # a bad airtight proof must not cost the file its other verdicts
            why, built = err[-1500:], False
            rc, out, err = verdict(given)
        if rc: return {"ok": False, "stage": "judge", "errors": err1(err.replace("WARNING: Sandbox disabled, this run is not trustworthy.\n", "")[-1500:])}
        facts = json.loads(out)
    finally: shutil.rmtree(w, ignore_errors=True)
    ax, kit = facts.pop("axioms"), facts.pop("kit")
    def tri(yes, no): return True if yes in ax else False if no in ax else None
    pairs = []
    for i, c in enumerate(claims):
        p = dict(c, valid=tri(f"q{i}_valid", f"q{i}_invalid") if valid else True, accepts=tri(f"q{i}_yes", f"q{i}_no"),
                 clauses={f"Spec.{n}": tri(f"q{i}_yes_{n}", f"q{i}_no_{n}") for n in names})
        if "original" in c:
            p["wrong"] = True if f"q{i}_wrong" in ax else None
            p["impl_is_original"] = tri(f"q{i}_same", f"q{i}_differs")
            p["loophole"] = bool(p["valid"] and p["accepts"] and p["wrong"])
        p["axioms"] = sorted({a for n in ax if n.startswith(f"q{i}_") for a in ax[n]})
        pairs.append(p)
    r = {"ok": True, "judge": "lake comparator, Lean 4.36.0", "kernels": 6 if paranoid else 1}
    for n in given: r[n] = {"proved": True, "axioms": ax[n], "kit": kit[n], "statement": all_[n]}
    r[last] = {"proved": True, "axioms": ax[last], "kit": kit[last], "statement": all_[last]} if built else {"proved": False, "why": why} if tight else None
    if grid: r["grid"] = {"proved": "grid" in ax, "inputs": len(grid["xs"]), "answers": len(grid["ys"]), "axioms": ax.get("grid")}
    return r | {"facts": facts, "pairs": pairs, "seconds": round(time.time() - t0, 1)}


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("compile", "eval", "check"): sys.exit(__doc__)
    if a[0] == "eval":
        rc, out, err = eval_(a[1], sys.stdin.read())
        sys.stdout.write(out)
        if rc: sys.stderr.write(err)
        sys.exit(rc)
    if a[0] == "compile": r = compile_(a[1])
    else:
        load = lambda flag, no: json.load(open(a[a.index(flag) + 1])) if flag in a else no
        r = check(a[1], load("--claims", []), "--paranoid" in a, grid=load("--grid", None))
    print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(0 if r["ok"] else 1)

if __name__ == "__main__": main()
