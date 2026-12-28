#!/usr/bin/env python3
"""auto.py DIR            DIR holds Task.lean and Model.lean  -> JSON on stdout
auto.py FILE.lean      one self-contained file (Task pasted on top of the model's part)

Proves as much of `meets` as it can with a fixed list of tactics and no model. Per clause: closed or not, the tactic,
the proof text, and for what is left the goals Lean still shows. The model's file only ever runs in the container.
"""
import hashlib, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
VERSION = 7          # of the tactic list; results from different versions must not be mixed
TRY_S = 10            # seconds per tactic try
JOB_S = 75            # seconds per file inside the container; knob, a container run is capped at 170 s
KEEP = "def abbrev instance structure inductive namespace section end open set_option mutual variable attribute deriving".split()
START = re.compile(r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable)\s+)*"
                   r"(def|abbrev|theorem|lemma|instance|structure|inductive|namespace|section|end|open|set_option|mutual"
                   r"|variable|example|attribute|deriving|macro|syntax|notation|#\w+)\b|^@\[")

# ---------------------------------------------------------------- host side: read the file, make the plan

def strip_comments(s):
    s = re.sub(r"/-.*?-/", "", s, flags=re.S)
    return "\n".join(l for l in s.split("\n") if not l.lstrip().startswith(("--", "```")) and not re.match(r"import\b", l))

def chunks(src):
    """Top-level commands as (kind, text). A command starts at column 0 with a keyword."""
    out, cur = [], []
    for l in strip_comments(src).split("\n"):
        if START.match(l) and cur and not re.fullmatch(r"\s*@\[[^\]]*\]\s*", "\n".join(cur)): out.append(cur); cur = []
        cur.append(l)
    if cur: out.append(cur)
    r = []
    for c in out:
        t = "\n".join(c).strip("\n")
        m = re.search(r"\b(def|abbrev|theorem|lemma|instance|structure|inductive|namespace|section|end|open|set_option|mutual"
                      r"|variable|example|attribute|deriving|macro|syntax|notation)\b|^#\w+", t)
        if t.strip() and not t.startswith("import"): r.append((m.group(1) or "#" if m else "?", t))
    return r

def plan(task, model):
    """The definitions (theorems and lemmas left out), and what we need to know to state the goals."""
    cs = chunks(task + "\n" + model)
    keep = [t for k, t in cs if k in KEEP]
    defs = "\n\n".join(keep)
    names = re.findall(r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable)\s+)*(?:def|abbrev)\s+([^\s:({\[]+)", defs, re.M)
    clauses = [n for n in names if n.startswith("Spec.")] or ["Spec"]
    valid = bool(re.search(r"^def valid\s*\(\w+\s*:\s*In\)\s*:\s*Bool\b", defs, re.M))        # ours; anything else called valid is a helper
    helpers = [n for n in names if n not in ("In", "Out", "impl", "Spec", "decSpec") + ("valid",) * valid and not n.startswith("Spec.")]
    for t in keep:                                                  # `let rec go` and `where go` inside `def f` are f.go
        m = re.match(r"(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable)\s+)*def\s+([^\s:({\[]+)", t)
        if m: helpers += [f"{m.group(1)}.{n}" for n in re.findall(r"\blet rec\s+(\w+)|\bwhere\s+(\w+)", t) for n in n if n]
    m = re.search(r"^abbrev In\s*:=\s*(.+)$", defs, re.M)
    tin = m.group(1).split("--")[0].strip() if m else "?"
    # the model's own lemmas: kept only if they compile without `sorry` (decided in the container)
    theirs = [re.sub(r"^((?:@\[[^\]]*\]\s*)?)(?:private\s+|protected\s+)*(?:lemma|theorem)\b", r"\1theorem", t, count=1) for k, t in cs if k in ("theorem", "lemma")
              and not re.search(r"\b(theorem|lemma)\s+(meets|check_meets|airtight|one_answer)\b", t) and "sorry" not in t]
    return {"defs": keep, "clauses": clauses, "helpers": helpers, "in": tin, "valid": valid,
            "theirs": theirs, "inputs": small_inputs(tin)}

def small_inputs(tin, cap=250):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tool"))
    try:
        import judge
        t = judge.parse_type(tin)
    except Exception: return []
    def small(t):
        k = t[0]
        if k == "Nat": return [0, 1, 2, 3, 7]
        if k == "Int": return [0, 1, -1, 2, -3]
        if k == "UInt8": return [0, 1, 2, 255]
        if k == "Bool": return [False, True]
        if k == "Unit": return [None]
        if k == "Char": return ["a", "b", " ", "0"]
        if k == "String": return ["", "a", "ab", "ba", "a b", "aab", "abc", "-", "a-b", "a-b-c", "--"]
        if k in ("List", "Array"):
            e = small(t[1])[:3]
            return [[]] + [[a] for a in e] + [[a, b] for a in e for b in e] + [[a, b, c] for a in e[:2] for b in e[:2] for c in e]
        if k == "Option": return [None] + [{"some": v} for v in small(t[1])]
        if k == "Prod": return [[a, b] for a in small(t[1]) for b in small(t[2])]
    vs = small(t)
    step = max(1, len(vs) // cap)
    return [judge.lit(t, v) for v in vs[::step]][:cap]

def run(jobs, seconds=JOB_S, total=150):
    """jobs: {id: plan}. One container for all of them. Returns {id: result}."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tool"))
    import importlib, judge
    importlib.reload(judge)                                  # PREFIX is read at import
    w = judge.workdir({"plan.json": json.dumps({"jobs": jobs, "seconds": seconds, "total": total}), "auto.py": open(os.path.abspath(__file__)).read()})
    try:
        rc, out, err = judge.box(w, "ulimit -c 0; python3 -I auto.py --inside", timeout=min(170, total + 18))
    finally:
        import shutil; shutil.rmtree(w, ignore_errors=True)
    try: return json.loads(out)
    except ValueError: return {i: {"ok": False, "error": f"container exit {rc}: {(err or out)[-600:]}"} for i in jobs}

def load(path):
    if os.path.isdir(path): return open(f"{path}/Task.lean").read(), open(f"{path}/Model.lean").read()
    return "", open(path).read()

# ---------------------------------------------------------------- inside the container

def lean(d, name, src, timeout, olean=False):
    open(f"{d}/{name}.lean", "w").write(src)
    cmd = ["timeout", "-k", "2", str(int(timeout)), "lean", "-M", "2500", "--json"] + (["-o", f"{d}/{name}.olean"] if olean else []) + [f"{d}/{name}.lean"]
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, LEAN_PATH=d))
    ms = []
    for l in r.stdout.split("\n"):
        try: m = json.loads(l)
        except ValueError: continue
        if isinstance(m, dict) and "severity" in m: ms.append(m)
    return r.returncode, ms, round(time.time() - t, 1)

def errs(ms): return [m for m in ms if m["severity"] == "error"]
def short(ms, n=3): return [f"{m['pos']['line']}: {m['data'][:400]}" for m in errs(ms)[:n]]

def arrows(t):
    """Split a type at top-level arrows."""
    parts, depth, cur, i = [], 0, "", 0
    while i < len(t):
        c = t[i]
        if c in "([{": depth += 1
        if c in ")]}": depth -= 1
        if depth == 0 and t.startswith(" → ", i): parts.append(cur.strip()); cur = ""; i += 3; continue
        cur += c; i += 1
    return parts + [cur.strip()]

def candidates(f, args, ret):
    """Guesses at simple true facts about helper f. Lean throws away the ill-typed and the unprovable ones."""
    vs = [f"a{i}" for i in range(len(args))]
    app = "(" + " ".join([f] + vs) + ")"
    L = [v for v, t in zip(vs, args) if t.startswith("List")]
    N = [v for v, t in zip(vs, args) if t == "Nat"]
    X = [v for v in vs if v not in L]
    c = []
    if ret.startswith("List"):
        lens = [f"{l}.length" for l in L] + N + [f"{l}.length + 1" for l in L] + [f"{a}.length + {b}.length" for a in L for b in L if a < b] \
             + [f"{n} + {l}.length" for n in N for l in L] + ["0"] + [f"{a} * {b}" for a in N for b in N if a < b]
        c += [f"{app}.length = {r}" for r in lens] + [f"{app}.length ≤ {l}.length" for l in L]
        eqs = L + [f"{l}.reverse" for l in L] + [f"{a} ++ {b}" for a in L for b in L if a != b] \
            + [f"{a}.reverse ++ {b}" for a in L for b in L if a != b] + [f"{a} ++ {b}.reverse" for a in L for b in L if a != b] \
            + [f"List.replicate {n} {x}" for n in N for x in X + ["0"] if x != n] + [f"{x} :: {l}" for x in X for l in L] \
            + [f"{l} ++ [{x}]" for x in X for l in L] + [f"{l}.take {n}" for l in L for n in N] + [f"{l}.drop {n}" for l in L for n in N]
        c += [f"{app} = {r}" for r in eqs]
        sums = ["0"] + [f"{l}.sum" for l in L] + N + [f"{a}.sum + {b}.sum" for a in L for b in L if a < b] + [f"{n} + {l}.sum" for n in N for l in L] + [f"{a} * {b}" for a in N for b in N if a < b]
        c += [f"{app}.sum = {r}" for r in sums]
        mem = [f"v ∈ {l}" for l in L] + [f"v ∈ {a} ∨ v ∈ {b}" for a in L for b in L if a < b] + [f"v = {x} ∨ v ∈ {l}" for x in X for l in L]
        c += [f"∀ v, v ∈ {app} ↔ {r}" for r in mem] + [f"∀ v, v ∈ {app} → v ∈ {l}" for l in L] + [f"∀ v, v ∈ {app} → v = {x}" for x in X]
        perm = L + [f"({x} :: {l})" for x in X for l in L] + [f"({a} ++ {b})" for a in L for b in L if a < b]
        c += [f"{app}.Perm {r}" for r in perm]
        for rel in ("· ≤ ·", "· < ·", "· ≠ ·", "· ≥ ·"):
            c += [f"{app}.Pairwise ({rel})"] + [f"{l}.Pairwise ({rel}) → {app}.Pairwise ({rel})" for l in L]
        c += [f"{app}.Sublist {l}" for l in L] + [f"{app}.Sublist ({a} ++ {b})" for a in L for b in L if a != b] \
           + [f"{app}.Nodup"] + [f"{l}.Nodup → {app}.Nodup" for l in L]
        c += [f"∀ v, {app}.count v = {l}.count v" for l in L] + [f"∀ v, {app}.count v = ({x} :: {l}).count v" for x in X for l in L]
    if ret == "Nat":
        r = [f"{l}.length" for l in L] + [f"{l}.sum" for l in L] + [f"{l}.count {x}" for l in L for x in X] \
          + [f"{l}.length + {n}" for l in L for n in N] + [f"{l}.sum + {n}" for l in L for n in N] \
          + [f"{a} + {b}" for a in N for b in N if a < b] + [f"{a} * {b}" for a in N for b in N if a < b]
        c += [f"{app} = {x}" for x in r] + [f"{app} ≤ {l}.length" for l in L] + [f"{app} ≤ {n}" for n in N]
    if ret in ("Bool", "Prop"):
        T = " = true" if ret == "Bool" else ""
        r = [f"{l}.contains {x}" for l in L for x in X] + [f"{l}.isEmpty" for l in L] + [f"({a} == {b})" for a in L for b in L if a < b] \
          + [f"decide ({a} {o} {b})" for a in N for b in N if a != b for o in ("≤", "<", "=")]
        if ret == "Bool": c += [f"{app} = {x}" for x in r]
        p = [f"{x} ∈ {l}" for l in L for x in X] + [f"{l}.Pairwise ({rel})" for l in L for rel in ("· ≤ ·", "· < ·", "· ≠ ·", "· ≥ ·")] \
          + [f"∀ v ∈ {l}, {x} {o} v" for l in L for x in X for o in ("≤", "<", "≠", "≥", ">")] + [f"{l}.Nodup" for l in L] \
          + [f"{a} = {b}" for a in L for b in L if a < b]
        c += [f"{app}{T} ↔ {x}" for x in p]
    binder = " ".join(f"({v} : {t})" for v, t in zip(vs, args))
    proofs = [f"(intro {' '.join(vs)}; fun_induction {f} <;> intros <;> CLOSE)"]
    for v in L + N:
        gen = " ".join(x for x in vs if x != v)
        proofs.append(f"(intro {' '.join(vs)}; induction {v}{' generalizing ' + gen if gen else ''} <;> intros <;> CLOSE)")
    proofs.append(f"(intros; CLOSE)")
    tac = "first\n  | " + "\n  | ".join(proofs)
    return [(f"∀ {' '.join(vs)}, {s}" if vs else s, binder, tac) for s in c]

def lemma_close(f, known, rnd):
    a = f"(simp_all [{f}]; done) | (simp_all [{f}] <;> omega) | omega"
    if rnd: a += f" | (simp_all [{f}] <;> grind [{', '.join([f] + known)}]) | grind [{', '.join([f] + known)}] | (simp_all [{f}, List.perm_iff_count]; done)"
    return f"all_goals (first | {a})"

def portfolio(p, lemmas, clause):
    """(tactic text) to try in order on  ∀ x, [valid x = true →] clause x (impl x)."""
    hs = p["helpers"]
    U = ", ".join(dict.fromkeys(["impl", clause, "Spec"] + (["valid"] if p["valid"] else []) + hs))
    G = ", ".join(["impl"] + hs + lemmas)
    K = (f"all_goals (first | (simp_all [{U}]; done) | (simp_all [{U}] <;> omega) | (simp_all [{U}] <;> grind [{G}]) "
         f"| grind [{G}] | grind | omega | (simp_all [{U}, List.perm_iff_count]; done) | (simp_all [{U}, List.perm_iff_count] <;> grind [{G}]))")
    intro = "intro x" + (" hv" if p["valid"] else "")
    comps = [c.strip() for c in arrows(p["in"].replace(" × ", " → "))]            # same top-level split
    names = [f"x{i+1}" for i in range(len(comps))] if len(comps) > 1 else ["x"]
    D = f"rcases x with ⟨{', '.join(names)}⟩; " if len(comps) > 1 else ""
    pre = ["", ]
    if D: pre.append(D.rstrip("; "))
    for v, t in zip(names, comps):
        t = t.strip("()")
        if t.startswith(("List", "Nat")):
            gen = " ".join(n for n in names if n != v)
            pre.append(f"{D}induction {v}{' generalizing ' + gen if gen else ''}")
        if t.startswith(("List", "Nat", "Option", "Bool")): pre.append(f"{D}cases {v}")
    pre.append("fun_induction impl")
    pre.append(f"{D}fun_induction impl")
    for h in p.get("funs", hs): pre.append(f"simp only [{clause}, impl]; fun_induction {h}")
    pre.append(f"simp only [{clause}, impl]; split")
    pre.append(f"{D}simp only [{clause}, impl]; repeat' split")
    tacs = ["decide", f"{intro}; {D}simp_all [{U}]", f"{intro}; simp only [{clause}]; grind [{G}]"]
    if lemmas:                                                      # from the found facts alone, impl left folded so facts about impl still match
        S, F = ", ".join(dict.fromkeys([clause, "Spec"] + (["valid"] if p["valid"] else []))), ", ".join(lemmas)
        tacs.append(f"{intro}; first | (simp_all [{S}]; done) | (simp_all [{S}] <;> grind [{F}]) | (simp only [{S}]; grind [{F}])")
    tacs += [f"{intro}; {x + ' <;> ' if x.rstrip('; ') and not x.endswith('; ') else x}{K}" for x in dict.fromkeys(pre)]
    T = f"(try ({K}))"
    reveal = [f"{intro}; {D}simp only [{clause}, impl]; and_intros <;> {T}", f"{intro}; {D}simp_all [{U}]", f"{intro}; {D}simp only [{clause}, impl]"] \
           + [f"{intro}; {x} <;> {T}" for x in pre if "induction" in x][:2]
    return list(dict.fromkeys(tacs)), reveal

def job(d, p, deadline):
    os.makedirs(d, exist_ok=True)
    r = {"ok": True, "version": VERSION, "in": p["in"], "valid": p["valid"], "helpers": [], "lemmas": [], "clauses": [], "meets": {"closed": False}}
    keep, r["dropped"] = list(p["defs"]), []
    for _ in range(4):
        rc, ms, _ = lean(d, "Defs", "\n\n".join(keep), 40, olean=True)
        if not rc: break
        line, bad = 1, []
        for t in keep:
            n = t.count("\n") + 2
            if any(line <= m["pos"]["line"] < line + n for m in errs(ms)): bad.append(t)
            line += n
        need = [t for t in bad if re.match(r"(def|abbrev)\s+(In|Out|impl|Spec)\b", t)]
        if need or not bad: break
        keep = [t for t in keep if t not in bad]; r["dropped"] += [t.split("\n")[0][:120] for t in bad]
    r["defs_compile"] = rc == 0
    if rc:
        r["defs_errors"] = short(ms, 6) or [f"exit {rc}"]
        return r
    v = "valid x = true → " if p["valid"] else ""
    # helper signatures
    hs = ["_root_." + h for h in p["helpers"]]                     # a helper called `insert` or `count` clashes with core names otherwise
    p = dict(p, helpers=hs)
    rc, ms, _ = lean(d, "Sig", "import Defs\n" + "".join(f"#check @{h}\n" for h in hs), 20)
    sig = {}
    for m in ms:
        if m["severity"] == "information" and " : " in m["data"] and 2 <= m["pos"]["line"] < 2 + len(hs):
            t = m["data"].split(" : ", 1)[1]
            a = [re.sub(r"^\(\w+ : (.*)\)$", r"\1", x) for x in arrows(" ".join(t.split())) if not x.startswith(("{", "[", "⦃"))]
            sig[hs[m["pos"]["line"] - 2]] = ([x.replace("In", f"({p['in']})") if x == "In" else x for x in a[:-1]], a[-1])
    out = re.search(r"^abbrev Out\s*:=\s*(.+)$", "\n".join(keep), re.M)
    if out and " × " not in p["in"]: sig["impl"] = ([p["in"]], out.group(1).split("--")[0].strip())
    r["helpers"] = [{"name": h, "type": " → ".join(sig[h][0] + [sig[h][1]])} for h in hs if h in sig]
    # lemma discovery: every guess in one file, keep the ones Lean proves
    cand = [(i, h, s, tac) for i, (h, s, tac) in enumerate((h, s, tac) for h in hs + ["impl"] if h in sig for s, _, tac in candidates(h, *sig[h]))]
    proved, r["lemma_search"], lemma_end = [], [], time.time() + 0.45 * (deadline - time.time())
    for rnd in (0, 1, 2):
        if not cand or rnd == 2 and len(proved) == before: break
        before = len(proved)
        known = [re.match(r"theorem (\S+)", t).group(1) for t in proved]
        src, at = "import Defs\nset_option maxHeartbeats 20000\n" + "".join("@[simp] " + t for t in proved), []
        for i, h, s, tac in cand:
            text = f"theorem auto_{h.replace('.', '_')}_{i} : {s} := by\n  {tac.replace('CLOSE', lemma_close(h, known, rnd))}\n"
            at.append((src.count("\n") + 1, text, (i, h, s, tac))); src += text
        rc, ms, sec = lean(d, f"Cand{rnd}", src, max(4, min(35, lemma_end - time.time())))
        r["lemma_search"].append(f"round {rnd}: {len(cand)} guesses, {sec}s" + (", timed out" if rc in (124, 137) else ""))
        if rc in (124, 137): break                                  # ponytail: a round is all or nothing; bisect if this shows up in the numbers
        bad, left = sorted({m["pos"]["line"] for m in errs(ms)}), []
        for j, (line, text, c) in enumerate(at):
            end = at[j + 1][0] if j + 1 < len(at) else 10 ** 9
            if any(line <= b < end for b in bad): left.append(c)
            else: proved.append(text)
        cand = left
    prelude = "".join("@[simp] " + t for t in proved)
    rc, ms, _ = lean(d, "Lem", "import Defs\n" + prelude, 40, olean=True)
    if rc: prelude, proved = "", []; lean(d, "Lem", "import Defs\n", 40, olean=True)
    theirs = list(p["theirs"])
    for _ in range(4):                                              # dropping one can break the ones that used it, so repeat
        if not theirs: break
        src, at = "import Defs\n" + prelude, []
        for t in theirs: at.append((src.count("\n") + 1, t)); src += t + "\n"
        rc, ms, _ = lean(d, "Theirs", src, 30)
        if rc in (124, 137): theirs = []; break
        bad = [m["pos"]["line"] for m in errs(ms)]
        good = [t for j, (line, t) in enumerate(at) if not any(line <= b < (at[j + 1][0] if j + 1 < len(at) else 10 ** 9) for b in bad)]
        if len(good) == len(theirs): break
        theirs = good
    their_names = [m.group(1) for t in theirs for m in [re.search(r"theorem\s+([^\s:({\[]+)", t)] if m]
    if theirs:
        prelude += "".join(t + "\n" for t in theirs)
        rc, ms, _ = lean(d, "Lem", "import Defs\n" + prelude, 40, olean=True)
    r["model_lemmas_kept"] = their_names
    lem_names = [re.match(r"theorem (\S+)", t).group(1) for t in proved]
    r["lemmas"] = [{"name": n, "statement": t.split(" : ", 1)[1].split(" := by")[0]} for n, t in zip(lem_names, proved)]
    r["prelude"] = prelude
    # is each clause even true on small inputs?
    xs = p["inputs"]
    def falsify(c):
        if not xs: return None, "no small inputs for this type"
        body = f"def autoXs : List In := [{', '.join(xs)}]\n#eval autoXs.map fun x => " + ("!(valid x) || " if p["valid"] else "") + f"decide ({c} x (impl x))\n"
        for inst in ("", f"instance (x : In) (y : Out) : Decidable ({c} x y) := by unfold {c}; infer_instance\n"):
            rc, ms, _ = lean(d, "Ev" + c.replace(".", "_"), "import Defs\n" + inst + body, 20)
            for m in ms:
                if m["severity"] == "information" and m["data"].startswith("["):
                    bs = re.findall(r"true|false", m["data"])
                    return ([x for x, b in zip(xs, bs) if b == "false"][:3] or None), f"{len(bs)} inputs run"
        return None, "could not run: " + "; ".join(short(ms, 1))[:300]
    def close(c):
        e = {"name": c, "statement": f"∀ x : In, {v}{c} x (impl x)", "closed": False, "tactic": None, "proof": None, "tried": 0}
        e["false_on"], e["false_check"] = falsify(c)
        if e["false_on"]: return e
        thm = c.replace(".", "_")
        head = f"theorem auto_{thm} : {e['statement']} := by\n  " if c != "Spec" else f"theorem meets : {e['statement']} := by\n  "
        tacs, reveal = portfolio(p, lem_names, c)
        if their_names:                                             # the same list again with the model's lemmas handed to simp and grind
            more, _ = portfolio(dict(p, helpers=p["helpers"] + their_names, funs=p["helpers"]), lem_names, c)
            tacs = list(dict.fromkeys(tacs[:6] + more[1:] + tacs[6:]))
        for t in tacs:
            if time.time() > deadline - TRY_S: e["out_of_time"] = True; break
            e["tried"] += 1
            rc, ms, s = lean(d, "T" + thm, "import Lem\n" + head + t + "\n", TRY_S)
            if rc == 0 and not errs(ms):
                e.update(closed=True, tactic=t, proof=head + t + "\n", seconds=s); return e
        e["remaining"] = []
        for t in reveal:
            if time.time() > deadline: break
            rc, ms, s = lean(d, "T" + thm, "import Lem\n" + head + t + "\n", TRY_S)
            g = [m["data"] for m in errs(ms) if "unsolved goals" in m["data"]]
            if g and all(g[0] != x["goals"] for x in e["remaining"]): e["remaining"].append({"after": t, "goals": g[0][:2500]})
        return e
    with ThreadPoolExecutor(2) as ex: r["clauses"] = list(ex.map(close, p["clauses"]))
    # put it together and ask Lean for the axioms
    done = [e for e in r["clauses"] if e["closed"]]
    text = prelude + "".join(e["proof"] for e in done)
    if len(done) == len(r["clauses"]) and p["clauses"] != ["Spec"]:
        text += (f"theorem meets : ∀ x : In, {v}Spec x (impl x) := by\n  intro x{' hv' if p['valid'] else ''}; unfold Spec\n  and_intros <;> first "
                 + " ".join(f"| exact auto_{e['name'].replace('.', '_')} x{' hv' if p['valid'] else ''}" for e in done) + "\n")
    names = [re.match(r"theorem (\S+)", e["proof"]).group(1) for e in done] + (["meets"] if "theorem meets" in text and p["clauses"] != ["Spec"] else [])
    if names:
        rc, ms, _ = lean(d, "Final", "import Defs\n" + text + "".join(f"#print axioms {n}\n" for n in names), 60)
        ax = {}
        for m in ms:
            a = re.match(r"'(\S+)' depends on axioms: \[(.*)\]", " ".join(m["data"].split()))
            b = re.match(r"'(\S+)' does not depend on any axioms", m["data"])
            if a: ax[a.group(1)] = a.group(2).split(", ")
            if b: ax[b.group(1)] = []
        for e, n in zip(done, names):
            e["axioms"] = ax.get(n)
            if e["axioms"] is None or not set(e["axioms"]) <= ALLOWED: e.update(closed=False, why="axioms: " + str(e["axioms"]))
        m_ok = "meets" in ax and set(ax["meets"]) <= ALLOWED and all(e["closed"] for e in r["clauses"])
        r["meets"] = {"closed": m_ok, "axioms": ax.get("meets"), "proof": text if m_ok else None}
        if not m_ok and "meets" in names: r["meets"]["why"] = short(ms, 2)
    return r

def inside():
    P = json.load(open("plan.json"))
    out, t0 = {}, time.time()
    for n, (i, p) in enumerate(P["jobs"].items()):
        t = time.time()
        if n and t - t0 > P["total"] - 25: out[i] = {"ok": False, "not_run": True}; continue
        try: out[i] = job(f"/w/j{n}", p, min(t + P["seconds"], t0 + P["total"]))
        except Exception as e: out[i] = {"ok": False, "error": repr(e)[:500]}
        out[i]["budget"] = P["seconds"]
        out[i]["seconds"] = round(time.time() - t, 1)
    print(json.dumps(out))

def main():
    if sys.argv[1:] == ["--inside"]: return inside()
    if len(sys.argv) != 2: sys.exit(__doc__)
    r = run({"x": plan(*load(sys.argv[1]))}, seconds=120)["x"]
    print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(0 if r.get("ok") else 1)

if __name__ == "__main__": main()
