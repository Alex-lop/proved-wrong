"""python3 -m proved_wrong attack MySpec.lean     find wrong answers that a Lean spec still accepts

The file defines In, Out, impl, Spec and a Decidable instance for Spec, all at the root:

    abbrev In := Nat × Nat
    abbrev Out := Option (List Nat)
    def impl (x : In) : Out := ...
    def Spec (x : In) (y : Out) : Prop := ...
    instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := ...

`def valid (x : In) : Bool` is optional: inputs where it is false are skipped. In and Out are built from Nat, Int, Bool, Char,
String, UInt8, Unit, List, Array, Option and pairs.

First small changes to `impl x`, then every small answer, for small inputs. If NEBIUS_API_KEY is set, a model reads the file and
suggests more pairs. It can only suggest values: we read them as JSON and write the Lean ourselves. Everything runs with your own
Lean, on your own file. A pair counts only if Lean's kernel accepts the line we print.
Exit code: 0 nothing found, 1 other answers found, 2 it could not run.
"""
import argparse, itertools, json, os, re, shutil, signal, subprocess, sys, tempfile, time

# One implementation of the answers, the Lean literals and the evaluator: the ones the experiment uses.
EXPERIMENT = os.environ.get("PROVED_WRONG_EXPERIMENT") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiment")
sys.path[:0] = [f"{EXPERIMENT}/lean/tool", f"{EXPERIMENT}/nebius"]
import judge
from answers import atoms, near, small
SECONDS, TOTAL, MEMORY = 60, 180, 3000      # for one run of Lean, for everything together; megabytes for Lean's own -M
MODEL = "deepseek-ai/DeepSeek-V4-Pro-0813"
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
        ms = [m for m in map(_json, out.split("\n")) if isinstance(m, dict) and m.get("severity") == "error"]
        return rc, ms, err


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


def confirm(lean, names, helpers, tin, tout, found):
    """The first line Lean accepts for each pair, or None. Nothing is shown as found without one."""
    simp = ", ".join(dict.fromkeys(["Spec", "impl"] + names + helpers))
    ways = ["decide", "decide +kernel", f"simp +decide [{simp}]"]
    lines = [[f"example : Spec {judge.lit(tin, c['x'])} {judge.lit(tout, c['y'])} ∧ {judge.lit(tout, c['y'])} ≠ impl {judge.lit(tin, c['x'])} := by {w}" for w in ways] for c in found]
    lines = [[l.replace(f"∧ {judge.lit(tout, c['y'])} ≠", f"∧ ({judge.lit(tout, c['y'])} : Out) ≠", 1) for l in ls] for ls, c in zip(lines, found)]
    flat = [l for ls in lines for l in ls]
    rc, ms, err = lean.compile("Confirm", "import Target\n" + "\n".join(flat) + "\n", 20 if len(found) > 1 else 10)
    if rc is None: return [None] if len(found) == 1 else [confirm(lean, names, helpers, tin, tout, [c])[0] for c in found[:5]] + [None] * len(found[5:])
    bad = {m["pos"]["line"] - 2 for m in ms}
    if rc and not ms: return [None] * len(found)
    return [next((l for k, l in enumerate(ls) if i * len(ways) + k not in bad), None) for i, ls in enumerate(lines)]


AIRTIGHT = "theorem airtight : ∀ (x : In) (y : Out), {v}Spec x y → y = impl x := by\n  {t}"

def one_answer(lean, valid, names, helpers):
    """A short list of general tactics. Returns the proof text, or None."""
    d = ", ".join(dict.fromkeys(["Spec", "impl"] + names + helpers))
    intro = "intro x y hv h" if valid else "intro x y h"
    ways = [f"{intro}; simpa [{d}] using h", f"{intro}; unfold Spec impl In Out at *; omega", f"{intro}; grind [{d}]",
            f"{intro}; cases y <;> grind [{d}]", f"{intro}; simp_all [{d}]; done", f"{intro}; simp only [{d}] at *; split at h <;> grind"]
    texts = [AIRTIGHT.format(v="valid x = true → " * valid, t=w) for w in ways]
    rc, ms, _ = lean.compile("OneAnswer", "import Target\n" + "".join(t.replace("theorem airtight", "example").replace("\n", "") + "\n" for t in texts))
    bad = {m["pos"]["line"] - 2 for m in ms}
    return None if rc is None or rc and not ms else next((t for i, t in enumerate(texts) if i not in bad), None)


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
        if rc != 0:
            raise Stop(f"Lean needed more than {SECONDS} seconds for this file." if rc is None else "Lean doesn't accept this file yet:\n" +
                       ("\n".join(f"  line {m['pos']['line']}: {m['data'][:300]}" for m in ms[:3]) or err[-600:]))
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
        tried, judged, found, hung = 0, 0, [], 0

        def run(kind, pairs):
            nonlocal tried, judged, hung
            seen, todo = set(), []
            for x, y in pairs:
                if J([x, y]) not in seen: seen.add(J([x, y])); todo.append({"x": x, "y": y})
            rs, h = evaluate(lean, todo); hung += h; n = 0
            for p, r in zip(todo, rs):
                if not r or "accepts" not in r or not r["valid"] or J(r["impl"]) == J(p["y"]): continue
                judged += 1
                if r["accepts"]: n += 1; found.append({**p, "right": r["impl"], "by": kind})
            done = sum(r is not None for r in rs); tried += done
            say(f"{kind}: {done} answers tried, {n} accepted." + f" {len(todo) - done} not tried, because Lean took too long." * (done < len(todo)))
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
        lines = [l for l in confirm(lean, names, helpers, tin, tout, picked) if l][:show] if picked else []
        proof = None if found else one_answer(lean, valid, names, helpers)
        return {"tried": tried, "judged": judged, "accepted": len(found), "hung": hung, "lines": lines, "found": found, "proof": proof, "cost": cost,
                "statement": AIRTIGHT.format(v="valid x = true → " * valid, t="sorry")}
    finally: shutil.rmtree(lean.dir, ignore_errors=True)


def main(argv=None):
    a = argparse.ArgumentParser(prog="python3 -m proved_wrong attack", description="Find wrong answers that a Lean spec still accepts.")
    a.add_argument("file")
    a.add_argument("--model", default=MODEL, help=f"which Token Factory model to ask, if NEBIUS_API_KEY is set (default {MODEL})")
    a.add_argument("--no-model", action="store_true", help="never send the file anywhere")
    a.add_argument("--limit", type=float, default=0.05, help="the most to spend, in dollars (default 0.05)")
    a = a.parse_args(argv)
    key = os.environ.get("NEBIUS_API_KEY", "").strip()
    try: r = attack(a.file, None if a.no_model or not key else a.model, a.limit)
    except Stop as e: print(e, file=sys.stderr); return 2
    except (OSError, UnicodeDecodeError) as e: print(f"{a.file}: {getattr(e, 'strerror', None) or e}", file=sys.stderr); return 2
    if r["lines"]:
        print(f"\nYour Spec accepts these answers, and impl gives another one. Paste a line under your file to check it:\n")
        print("\n".join(r["lines"]))
        print("\nWhether they're wrong is your call: if another answer is fine too, the Spec is right.")
    elif r["accepted"]:
        c = r["found"][0]
        print(f"\nThe compiled Spec accepted {r['accepted']} other answers, for example x = {J(c['x'])}, y = {J(c['y'])}, but Lean's kernel couldn't settle any of them with `decide`. So this is a hint, not a finding.")
    elif r["proof"]:
        print(f"\nNo other answer passes, for any input. Lean accepts this proof:\n\n{r['proof']}")
    else:
        print(f"\nNo other answer found. That's no proof: {r['judged']} answers were judged, on small inputs only."
              + ("" if key and not a.no_model else " No model was asked.") + f"\nTo be sure, prove this. A few general tactics didn't:\n\n{r['statement']}")
    return 1 if r["lines"] else 0
