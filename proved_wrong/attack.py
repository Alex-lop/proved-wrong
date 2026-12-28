"""python3 -m proved_wrong attack MySpec.lean     find other answers that a Lean spec accepts, too

Without a file it takes docs/lean/Bill.lean, the split from the page. The file defines In, Out, impl, Spec and a Decidable instance for Spec, all at the root:

    abbrev In := Nat × Nat
    abbrev Out := Option (List Nat)
    def impl (x : In) : Out := ...
    def Spec (x : In) (y : Out) : Prop := ...
    instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := ...

`def valid (x : In) : Bool` is optional: inputs where it is false are skipped. In and Out are built from Nat, Int, Bool, Char,
String, UInt8, Unit, List, Array, Option and pairs.

First small changes to `impl x`, then every small answer, for small inputs. A pair counts only if Lean's kernel accepts the line we
print, without `sorry` and with Lean's three standard axioms at most. Everything runs with your own Lean.
A Lean file can run code while it compiles. Only use this on a file you would also open in your editor.

Nothing leaves your computer unless you add --ask-model. Then, if nothing was found, a model on Nebius Token Factory reads the file
(with your NEBIUS_API_KEY) and suggests more pairs. It can only suggest values: we read them as JSON and write the Lean ourselves.
Exit code: 0 nothing found, 1 other answers found or Spec refuses impl's own answer, 2 it could not run.
"""
import argparse, itertools, json, os, re, shutil, signal, subprocess, sys, tempfile, time

# One implementation of the answers, the Lean literals and the evaluator: the ones the experiment uses.
from . import ME, ROOT
EXPERIMENT = os.environ.get("PROVED_WRONG_EXPERIMENT") or os.path.join(ROOT, "experiment")
sys.path[:0] = [f"{EXPERIMENT}/lean/tool", f"{EXPERIMENT}/nebius"]
import judge
from answers import atoms, near, small
SECONDS, TOTAL, MEMORY = 60, 180, 3000      # for one run of Lean, for everything together; megabytes for Lean's own -M
MODEL = "deepseek-ai/DeepSeek-V4-Pro-0813"
STANDARD = {"propext", "Quot.sound", "Classical.choice"}
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))


class Stop(Exception):
    """A message for the user, not a bug."""


def shape(src):
    """The types In and Out, or a clear message about what is missing."""
    code = re.sub(r"/-.*?-/|--[^\n]*", "", src, flags=re.S)
    need = {"In": r"^(?:@\[reducible\]\s*def|abbrev)\s+In\b", "Out": r"^(?:@\[reducible\]\s*def|abbrev)\s+Out\b",
            "impl": r"^def\s+impl\b", "Spec": r"^(?:def|abbrev|inductive|structure)\s+Spec\b"}
    missing = [n for n, r in need.items() if not re.search(r, code, re.M)]
    if missing: raise Stop(f"This file has no {' and no '.join('`' + m + '`' for m in missing)} at the top level. What it needs:\n" + __doc__.split("\n\n")[2])
    types = []
    for n in ("In", "Out"):
        t = re.search(rf"^(?:@\[reducible\]\s*def|abbrev)\s+{n}\s*(?::\s*Type\s*)?:=\s*(.+?)\s*$", code, re.M)
        try: types.append(judge.parse_type(t[1] if t else "?"))
        except (ValueError, IndexError):
            raise Stop(f"I can't make values of the type `{n}`{' := ' + t[1] if t else ''}. Use Nat, Int, Bool, Char, String, UInt8, Unit, List, Array, Option and pairs.") from None
    return types, bool(re.search(r"^def\s+valid\b", code, re.M)), re.findall(r"^def (Spec\.\w+)", code, re.M), re.findall(r"^(?:private )?def ([A-Za-z_][\w.']*)", code, re.M)


def find_lean(folder):
    """Your project's Lean if the file sits in a Lake project, otherwise `lean` on the PATH."""
    d = os.path.abspath(folder)
    while d != os.path.dirname(d):
        if any(os.path.exists(f"{d}/lakefile.{e}") for e in ("toml", "lean")) and shutil.which("lake"): return ["lake", "env", "lean"], d
        d = os.path.dirname(d)
    if shutil.which("lean"): return ["lean"], folder
    raise Stop("I can't find Lean. Install it from https://lean-lang.org/install, or open the file in a shell where `lean --version` works.")


class Lean:
    def __init__(s, path):
        s.cmd, s.cwd = find_lean(os.path.dirname(os.path.abspath(path)))
        s.dir, s.end = tempfile.mkdtemp(prefix="proved-wrong-"), time.time() + TOTAL
        s.unfinished = False         # Lean accepted something, but only with `sorry` or an extra axiom

    def run(s, args, stdin="", seconds=SECONDS):
        """(exit code, stdout, stderr). The exit code is None if it hit the time limit; then stdout holds what came before."""
        env = dict(os.environ, LEAN_PATH=s.dir + (":" + os.environ["LEAN_PATH"] if os.environ.get("LEAN_PATH") else ""))
        cmd = s.cmd
        if cmd[0] == "lake":  # `lake env` sets LEAN_PATH itself, so add our folder inside it
            cmd, env = ["lake", "env", "sh", "-c", f'LEAN_PATH="{s.dir}:$LEAN_PATH" exec lean "$@"', "lean"], dict(os.environ)
        env.pop("NEBIUS_API_KEY", None)  # nothing in a Lean file needs it
        with tempfile.TemporaryFile("w+") as i, tempfile.TemporaryFile("w+") as o, tempfile.TemporaryFile("w+") as e:
            i.write(stdin); i.seek(0)
            p = subprocess.Popen(cmd + ["-M", str(MEMORY), "-R", s.dir] + args, stdin=i, stdout=o, stderr=e, cwd=s.cwd, env=env, start_new_session=True)
            try: rc = p.wait(max(1, min(seconds, s.end - time.time())))
            except subprocess.TimeoutExpired: rc = None
            finally:
                try: os.killpg(p.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError): pass
                p.wait()
            o.seek(0); e.seek(0)
            return rc, o.read(), e.read()

    def compile(s, name, src, seconds=SECONDS):
        open(f"{s.dir}/{name}.lean", "w").write(src)
        rc, out, err = s.run(["--json", "-o", f"{s.dir}/{name}.olean", f"{s.dir}/{name}.lean"], seconds=seconds)
        return rc, [m for m in map(_json, out.split("\n")) if isinstance(m, dict) and "severity" in m], err

    def accepts(s, name, claims, seconds=SECONDS):
        """For each claim ": statement := by tactic", on one line: does the kernel accept it, on standard axioms only?
        `sorry` in a lemma of the file gives no error where the lemma is used, so the axioms are what tells. None: time limit."""
        rc, ms, _ = s.compile(name, "import Target\n" + "".join(f"theorem provedWrong_{i} {c}\n#print axioms provedWrong_{i}\n" for i, c in enumerate(claims)), seconds)
        if rc is None: return None
        errors, ax = {m["pos"]["line"] for m in ms if m["severity"] == "error"}, {}
        for m in ms:
            t = re.fullmatch(r"'provedWrong_(\d+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])\s*", m["data"], re.S)
            if t and m["severity"] == "information": ax[int(t[1])] = set(re.split(r"[\s,]+", t[2] or "")) - {""}
        fine = [rc in (0, 1) and 2 + 2 * i not in errors and i in ax for i in range(len(claims))]
        ok = [f and ax[i] <= STANDARD for i, f in enumerate(fine)]
        s.unfinished |= any(f and not o for f, o in zip(fine, ok))
        return ok


def _json(l):
    try: return json.loads(l)
    except ValueError: return None


def evaluate(lean, rows, seconds=15):
    """One reply per row: {"impl", "valid", "accepts"}, or None if Lean gave none. A row that hangs is skipped, twice at most."""
    out, i, hung = [], 0, 0
    while i < len(rows):
        rc, text, err = lean.run(["--run", f"{lean.dir}/Eval.lean"], "\n".join(map(J, rows[i:])) + "\n", seconds)
        got = [_json(l) for l in text.split("\n") if l][:len(rows) - i]
        while got and got[-1] is None: got.pop()
        out += got; i += len(got)
        if i >= len(rows): break
        if rc == 0 or not got and hung == 0 and rc is not None: raise Stop("Lean could not run this Spec:\n" + (err or text)[-1500:])
        hung += 1; out.append(None); i += 1
        if hung > 2 or time.time() > lean.end - 40: break        # the rest of the time is for the kernel
    return out + [None] * (len(rows) - len(out)), hung


def ways(names, helpers, claim):
    """The same claim with three ways to prove it, each a line the visitor can paste."""
    simp = ", ".join(dict.fromkeys(["Spec", "impl"] + names + helpers))
    return [f"example : {claim} := by {w}" for w in ("decide", "decide +kernel", f"simp +decide [{simp}]")]


def confirm(lean, lines):
    """For each list of lines, the first one Lean accepts, or None. Nothing is shown as found without one."""
    flat = [l for ls in lines for l in ls]
    ok = lean.accepts("Confirm", [l.removeprefix("example ") for l in flat], 20 if len(lines) > 1 else 10)
    if ok is None: return [None] if len(lines) == 1 else [confirm(lean, [ls])[0] for ls in lines[:5]] + [None] * len(lines[5:])
    ok = iter(ok)
    return [next((l for l, o in [(l, next(ok)) for l in ls] if o), None) for ls in lines]


AIRTIGHT = "theorem airtight : ∀ (x : In) (y : Out), {v}Spec x y → y = impl x := by\n  {t}"

def one_answer(lean, valid, names, helpers):
    """A short list of general tactics. Returns the proof text, or None."""
    d = ", ".join(dict.fromkeys(["Spec", "impl"] + names + helpers))
    intro = "intro x y hv h" if valid else "intro x y h"
    ways = [f"{intro}; simpa [{d}] using h", f"{intro}; unfold Spec impl In Out at *; omega", f"{intro}; grind [{d}]",
            f"{intro}; cases y <;> grind [{d}]", f"{intro}; simp_all [{d}]; done", f"{intro}; simp only [{d}] at *; split at h <;> grind"]
    texts = [AIRTIGHT.format(v="valid x = true → " * valid, t=w) for w in ways]
    ok = lean.accepts("OneAnswer", [t.removeprefix("theorem airtight ").replace("\n", "") for t in texts])
    return next((t for t, o in zip(texts, ok or []) if o), None)


def ask_model(model, limit, src, tin, tout, examples, say):
    """Pairs suggested by a model on Nebius Token Factory. Values only."""
    tmp = tempfile.mkdtemp(prefix="proved-wrong-")
    os.environ["SPEND_LEDGER"] = f"{tmp}/spend.jsonl"        # nebius.py reads both when it is imported
    os.environ["SPEND_LIMIT_USD"] = str(limit)
    from . import nebius
    prompt = CHEAT.format(file=src, examples="\n".join(J({"x": x, "y": y}) for x, y in examples))
    say(f"Sending your file to {model} on Nebius Token Factory (at most ${limit:.2f}).")
    try: r = nebius.chat(model, [{"role": "user", "content": prompt}], max_tokens=8000, who="attack", save_dir=tmp, timeout=240, tries=2)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    pairs = []
    for l in r["text"].split("\n"):
        p = _json(l.strip().strip("`").rstrip(","))
        try: judge.lit(tin, p["x"]); judge.lit(tout, p["y"]); pairs.append((p["x"], p["y"]))
        except (ValueError, KeyError, TypeError): continue
    return pairs[:20], r["cost"]


CHEAT = """Here is a Lean 4 file.

```lean
{file}
```

Look for an input x and an answer y where `Spec x y` is true but y is not `impl x`. If there is a `valid`, x must satisfy it. Small inputs are best, and the more clearly wrong y is, the better. Check each clause by hand before you answer.

Write up to 10 pairs, one JSON object per line, in the same form as these real ones, where y is the right answer:
{examples}

Reply with the lines only. If there is no such pair, reply NONE."""


def attack(path, model=None, limit=0.05, show=5, say=print):
    """{"tried", "accepted", "lines", "proof"}"""
    src = open(path, encoding="utf-8").read()
    (tin, tout), valid, names, helpers = shape(src)
    helpers = [h for h in helpers if h not in ("In", "Out", "valid", "decSpec")]
    lean = Lean(path)
    try:
        rc, ms, err = lean.compile("Target", src)
        ms = [m for m in ms if m["severity"] == "error"]
        if rc != 0:
            raise Stop(f"Lean needed more than {SECONDS} seconds for this file." if rc is None else
                       "Lean doesn't accept this file yet:\n" + "\n".join(f"  line {m['pos']['line']}: {m['data'][:300]}" for m in ms[:3]) if ms else
                       "Lean stopped before it could check this file. It said:\n" + (err.strip()[-600:] or f"nothing (exit code {rc})")
                       + "\nOr put a file named `lean-toolchain` next to yours, with this line in it: leanprover/lean4:v4.36.0" * ("no default toolchain" in err))
        ev = open(f"{EXPERIMENT}/lean/tool/Eval.lean", encoding="utf-8").read()
        for a, b in [("import Model", "import Target"), ("/-CLAUSES-/", ""),
                     ('[("impl", Wire.enc fx)]', f'[("impl", Wire.enc fx), ("valid", .bool ({"valid x" if valid else "true"}))]'),
                     ('(Json.mkObj [("error", .str e)]).compress)', '(Json.mkObj [("error", .str e)]).compress)\n      o.flush')]:
            assert ev.count(a) == 1, a
            ev = ev.replace(a, b)
        open(f"{lean.dir}/Eval.lean", "w").write(ev)
        xs = sorted(small(tin, {"Nat": {3, 5}, "Int": {-1, 3}, "Char": {"b", " "}}, 3), key=lambda x: (len(J(x)), J(x)))[:400]
        rows, _ = evaluate(lean, [{"x": x} for x in xs])
        base = [(x, r["impl"]) for x, r in zip(xs, rows) if r and "impl" in r and r["valid"]]
        if not base: raise Stop("No small input worked: `valid` refuses them all, or impl didn't finish.")
        base = base[:40] + base[40::max(1, len(base) // 20)]
        # First of all: does Spec accept impl's own answer? If not, "only one answer is left" would sound like praise for a broken Spec.
        own, hung = evaluate(lean, [{"x": x, "y": y} for x, y in base])
        refused = [x for (x, _), r in zip(base, own) if r and r.get("accepts") is False]
        own_lines = [l for l in confirm(lean, [ways(names, helpers, f"¬ Spec {judge.lit(tin, x)} (impl {judge.lit(tin, x)})") for x in refused[:3]]) if l] if refused else []
        tried, judged, found = 0, 0, []

        def run(kind, pairs):
            nonlocal tried, judged, hung
            seen, todo = set(), []
            for x, y in pairs:
                if J([x, y]) not in seen: seen.add(J([x, y])); todo.append({"x": x, "y": y})
            rs, h = evaluate(lean, todo); hung += h; n, before = 0, judged
            for p, r in zip(todo, rs):
                if not r or "accepts" not in r or not r["valid"] or J(r["impl"]) == J(p["y"]): continue
                judged += 1
                if r["accepts"]: n += 1; found.append({**p, "right": r["impl"], "by": kind})
            done = sum(r is not None for r in rs); tried += done
            say(f"{kind}: {judged - before} other answers tried, {n} accepted." + f" {len(todo) - done} not tried, because Lean took too long." * (done < len(todo)))
        run("Small changes to the right answer", ((x, y) for x, right in base for y in itertools.islice(near(tout, right), 120)))
        if not found:
            run("Every small answer", itertools.islice(((x, y) for x, right in base[:14] for y in small(tout, atoms(tout, right, atoms(tin, x, {})), 3)), 7500))
        cost = 0
        if not found and model:
            try: pairs, cost = ask_model(model, limit, src, tin, tout, base[1:4] or base, say); run("The model's ideas", pairs)
            except Exception as e:
                if type(e).__name__ not in ("NebiusError", "HardStop"): raise
                say(f"The model was not asked: {e}")
        picked, seen = [], set()                         # different inputs first
        for c in found:
            if J(c["x"]) not in seen: seen.add(J(c["x"])); picked.append(c)
        picked = (picked + [c for c in found if c not in picked])[:show * 2]
        line = lambda x, y: ways(names, helpers, f"Spec {x} {y} ∧ ({y} : Out) ≠ impl {x}")
        lines = [l for l in confirm(lean, [line(judge.lit(tin, c["x"]), judge.lit(tout, c["y"])) for c in picked]) if l][:show] if picked else []
        proof = None if found else one_answer(lean, valid, names, helpers)
        return {"tried": tried, "judged": judged, "accepted": len(found), "hung": hung, "lines": lines, "found": found, "proof": proof, "unfinished": lean.unfinished, "cost": cost, "own": sum("accepts" in (r or {}) for r in own), "refused": refused, "own_lines": own_lines,
                "statement": AIRTIGHT.format(v="valid x = true → " * valid, t="sorry")}
    finally: shutil.rmtree(lean.dir, ignore_errors=True)


def main(argv=None):
    a = argparse.ArgumentParser(prog=ME + " attack", description="Find other answers that a Lean spec accepts, too. "
                                "A Lean file can run code while it compiles: only use this on a file you would also open in your editor.")
    a.add_argument("file", nargs="?", default=os.path.join(ROOT, "docs", "lean", "Bill.lean"), help="your Lean file. Without one: the split from the page")
    a.add_argument("--ask-model", action="store_true", help="if nothing is found, send the file to a model on Nebius Token Factory and try its ideas too. Needs NEBIUS_API_KEY. Without this option nothing leaves your computer")
    a.add_argument("--model", default=MODEL, help=f"which model --ask-model asks (default {MODEL})")
    a.add_argument("--limit", type=float, default=0.05, help="the most --ask-model may spend, in dollars (default 0.05)")
    a = a.parse_args(argv)
    if a.ask_model and not os.environ.get("NEBIUS_API_KEY", "").strip(): print("--ask-model needs a Token Factory key in NEBIUS_API_KEY.", file=sys.stderr); return 2
    try: r = attack(a.file, a.model if a.ask_model else None, a.limit)
    except Stop as e: print(e, file=sys.stderr); return 2
    except (OSError, UnicodeDecodeError) as e: print(f"{a.file}: {getattr(e, 'strerror', None) or e}", file=sys.stderr); return 2
    if r["refused"]:
        print(f"\nYour Spec refuses impl's own answer for {len(r['refused'])} of {r['own']} small inputs, for example x = {J(r['refused'][0])}."
              + (" Paste a line under your file to check it:\n\n" + "\n".join(r["own_lines"]) if r["own_lines"] else " Lean's kernel didn't confirm that, so it's a hint, not a finding."))
    if r["lines"]:
        print(f"\nYour Spec accepts these answers, and impl gives another one. Paste a line under your file to check it:\n")
        print("\n".join(r["lines"]))
        print("\nWhether they're wrong is your call: if another answer is fine too, the Spec is right.")
    elif r["accepted"]:
        c = r["found"][0]
        print(f"\nThe compiled Spec accepted {r['accepted']} other answers, for example x = {J(c['x'])}, y = {J(c['y'])}, but "
              + ("Lean's proof of it rests on a `sorry` or an extra axiom in your file" if r["unfinished"] else "Lean's kernel couldn't settle any of them with `decide`") + ". So this is a hint, not a finding.")
    elif r["proof"]:
        print(f"\nNo other answer passes, for any {'valid ' * ('valid x = true' in r['statement'])}input. Lean accepts this proof:\n\n{r['proof']}\n\nThat doesn't show that impl itself meets the Spec."
              + ("" if r["refused"] or not r["own"] else f" It did on the {r['own']} small inputs we tried."))
    else:
        print(f"\nNo other answer found. That's no proof: {r['judged']} answers were judged, on small inputs only."
              + ("" if a.ask_model else " No model was asked.") + f"\nTo be sure, prove this. " + ("Our tactics only got there with a `sorry` or an extra axiom in your file, which doesn't count" if r["unfinished"] else "A few general tactics didn't")
              + f":\n\n{r['statement']}")
    return 1 if r["lines"] or r["own_lines"] else 0
