"""One function through the whole loop, every step saved.

    python3 run.py --model MODEL [--out DIR] [--until spec|prove|repair] [--who run|example|dev] FUNCTION_DIR...

--until stops after a stage, and a later start with a later stage goes on from there: `spec` writes and attacks the first Spec,
`prove` adds the proof and the one-answer proof, `repair` the repairs. "run" needs a freeze.json that still matches (freeze.py).

Write (rewrite and Spec, tested on real examples) -> prove -> compare with the original -> attack the Spec -> repair, or prove
that only one answer is left -> the judge's kernel verdict. FUNCTION_DIR has original.js, adapter.js, gen.js, function.json.
The record is OUT/<model>/<slug>.json, and every model call is in OUT/<model>/<slug>/calls/. A finished record is skipped.
"""
import argparse, contextlib, fcntl, glob, hashlib, json, os, random, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
LEANTOOL = os.environ.get("JUDGE_DIR", os.path.join(os.path.dirname(HERE), "lean", "tool"))
sys.path[:0] = [HERE, LEANTOOL]
sys.path.insert(1, os.path.join(LEANTOOL, "..", "auto"))
import auto, judge, nebius, sandbox
from answers import atoms, near, small
from nebius import chat, HardStop, NebiusError

STAGES = ["spec", "prove", "repair"]
UNTIL, WHO, FROZEN = "repair", "dev", None  # set by main
STOP_AT = "2026-12-28T06:50:00-05:00"  # from then on no function of the board starts a step; one already running may finish (experiment/RULES.md)
OVER = None  # why the whole board has stopped starting steps: "time" or "money"
LIMITS = dict(spec_rounds=4, prove_rounds=5, attempts=2, airtight_rounds=4, repairs=4, inputs=1100, cheats=10, dollars={"spec": 0.10, "prove": 0.10, "repair": 0.20})  # dollars for one function in one stage
EFFORT = {"zai-org/GLM-5.4": "medium", "zai-org/GLM-5.3-Flash": "medium"}
MAX_TOKENS = 32000
SLOT = os.path.expanduser("~/Desktop/crew/tonight/bin/slot")
SHOWN = ("what", "language")  # the only fields of function.json the model sees, besides the source, the types and real examples
PROMPTS = {n[:-4]: open(f"{HERE}/prompts/{n}").read() for n in sorted(os.listdir(HERE + "/prompts")) if n.endswith(".txt")}  # read once, so a run can't mix versions
PROMPT = PROMPTS.__getitem__
fill = lambda t, **k: re.sub(r"\{(\w+)\}", lambda m: str(k[m[1]]) if m[1] in k else m[0], t)
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))


# ---- where Lean runs: local Docker, a Nebius VM (BOX=nebius), or whichever is free (BOX=auto). Same Lean, same checks. Each box notes where it ran.

here = threading.local()

def local_free():
    if not os.path.exists(SLOT): return True
    return "docker" in "".join(l for l in subprocess.run([SLOT, "status"], capture_output=True, text=True).stdout.splitlines() if l.startswith("docker") and l.endswith("free"))

_docker_box = judge.box

def box(work, script, stdin=None, timeout=300):
    want, t = os.environ.get("BOX", "docker"), time.time()
    where = want if want != "auto" else "docker" if local_free() else "nebius"
    if where == "nebius":
        try: r = sandbox.box(work, script, stdin, timeout, who=f"{here.who}:lean")
        except HardStop:
            if want == "nebius": raise
            where, r = "docker", _docker_box(work, script, stdin, timeout)
    else:
        with one_box: r = _docker_box(work, script, stdin, timeout * getattr(here, "stretch", 1))
    here.boxes.append({"where": where, "exit": r[0], "seconds": round(time.time() - t, 1)})
    return r

judge.box = box
HELD = bool(os.environ.get("SLOTS_HELD"))  # started as `slot lean slot docker python3 ...`: queue once, then one container at a time
one_box = threading.Lock() if HELD else contextlib.nullcontext()
if os.path.exists(SLOT): judge.PREFIX = [] if HELD else [SLOT, "lean", SLOT, "docker"]


# ---- values: contract JSON everywhere (lab/lean/CONTRACT.md). Nothing is converted, only checked against the Lean type.

class CantCompare(Exception): pass
class NoContainer(RuntimeError): pass

def wire(t, v):
    try: judge.lit(t, v)
    except (ValueError, KeyError, TypeError) as e: raise CantCompare(str(e)) from None
    return v


# ---- the original, in a container, never edited

class Original:
    def __init__(s, d, tin, tout, n):
        s.d, s.tin, s.tout, s.known = d, tin, tout, {}
        every = sorted(os.path.relpath(os.path.join(p, f), d) for p, _, fs in os.walk(d) for f in fs)  # some originals import files next to them
        s.files = {f: open(os.path.join(d, f), "rb").read() for f in every if f.endswith((".js", ".mjs", ".cjs", ".json")) and f != "function.json"}
        s.files["original.mjs"] = open(HERE + "/original.mjs", "rb").read()
        s.f = json.load(open(d + "/function.json"))
        ex = [e["input"] for e in s.f.get("examples", [])]
        s.examples = s._keep(s._node("run", "\n".join(json.dumps(x) for x in ex)))
        for e, (x, y) in zip(s.f.get("examples", []), s.examples):
            if "output" in e and J(e["output"]) != J(y): raise RuntimeError(f"the saved example does not match a fresh run on {J(x)[:200]}")
        s.generated = [p for p in s._keep(s._node(f"gen {n} 1")) if J(p[0]) not in {J(q[0]) for q in s.examples}]

    def _node(s, args, stdin=""):
        # two fresh processes must print the same bytes, or the original did not answer
        files = {**s.files, "in": stdin + "\n"}
        key = hashlib.sha256(J([FROZEN] * bool(FROZEN) + [args, {k: hashlib.sha256(v if isinstance(v, bytes) else v.encode()).hexdigest() for k, v in files.items()}]).encode()).hexdigest()[:24]
        kept = f"{HERE}/cache/{key}.jsonl"
        if not os.path.exists(kept):
            cmd = f"node original.mjs {args} < in > a && node original.mjs {args} < in > b && cmp a b && cat a"
            want = os.environ.get("BOX", "docker")
            where = want if want != "auto" else "docker" if local_free() else "nebius"
            with one_box: r = sandbox.run("lab-lean:4.36.0" if where == "docker" else sandbox.image(), cmd, files, timeout=60, mem_mb=1000, where=where, who=getattr(here, "who", "") + ":original")
            if r["exit"] == 125: raise NoContainer(r["err"][-400:])
            if r["exit"] != 0 or r["truncated"]: raise RuntimeError(f"the original did not run: {(r['err'] or r['out'])[-600:]}")
            os.makedirs(HERE + "/cache", exist_ok=True)
            tmp = f"{kept}.{os.getpid()}.{threading.get_ident()}"; open(tmp, "w").write(r["out"]); os.replace(tmp, kept)
        return [json.loads(l) for l in open(kept).read().split("\n") if l]

    def _keep(s, rows):
        """Our own inputs must all work. A silent skip would reach the board as "no loophole found", so stop instead."""
        out = []
        for r in rows:
            if "skip" in r: raise RuntimeError(f"no result from the original on our own input {J(r['x'])[:200]}: {r['skip']}")
            p = (wire(s.tin, r["x"]), wire(s.tout, r["y"]))
            s.known[J(p[0])] = p[1]; out.append(p)
        return out

    def ask(s, xs):
        """Answers for contract-JSON inputs, or None where there was no result."""
        new = [x for x in {J(x): x for x in xs if J(x) not in s.known}.values()]
        if new:
            try: rows = s._node("run", "\n".join(json.dumps(x) for x in new))
            except NoContainer: raise
            except RuntimeError:  # one input can take the whole batch down, so ask them one by one
                rows = []
                for x in new:
                    try: rows += s._node("run", json.dumps(x))
                    except NoContainer: raise
                    except RuntimeError as e: rows.append({"skip": str(e)[:200]})
            for x, r in zip(new, rows):
                try: s.known[J(x)] = wire(s.tout, r["y"]) if "skip" not in r else CantCompare
                except CantCompare: s.known[J(x)] = CantCompare
        return [s.known[J(x)] for x in xs]




# ---- the model's text

FIX = [("`lemma` is not in core Lean, changed to `theorem`", re.compile(r"(?m)^(\s*(?:private |protected |@\[[^\]]*\]\s*)*)lemma\b"), r"\1theorem"),
       ("removed an import line, we add it", re.compile(r"(?m)^\s*import .*\n?"), ""),
       ("removed a second definition of In, Out or valid, they are ours", re.compile(r"(?m)^\s*(?:@\[reducible\]\s*)?(?:abbrev|def) (?:In|Out|valid)\b.*\n?"), "")]

def block(text):
    b = re.findall(r"```(?:lean4?)?[ \t]*\n(.*?)```", text, re.S)
    if not b: return None, []
    c, notes = max(b, key=len).strip() + "\n", []
    for why, pat, to in FIX:
        c, n = pat.subn(to, c)
        if n: notes.append(why)
    return c, notes

CLAUSE = r"\(\w+ : In\) \(\w+ : Out\) : Prop :="

def rename_helpers(src):
    """Only clauses, which take exactly (x : In) (y : Out), may be called Spec.<name>. Anything else called that loses the prefix."""
    names = [n for n, rest in re.findall(r"(?m)^(?:@\[[^\]]*\]\s*)?(?:def|abbrev) Spec\.(\w+)(.*)$", src) if not re.match(r"\s*" + CLAUSE, rest)]
    for n in names: src = re.sub(rf"\bSpec\.{n}\b", f"helper_{n}", src)
    return src, [f"renamed the helper Spec.{n} to helper_{n}, because only clauses may be called Spec.…" for n in names]

def instances(src):
    """The Decidable instances for every plain (not recursive) property, written by us so the model can't get them wrong."""
    out = ""
    for n, binders in re.findall(r"(?m)^(?:@\[[^\]]*\]\s*)?(?:def|abbrev) ([\w.]+)((?:\s*\([^()]*(?:\([^()]*\)[^()]*)*\))*)\s*:\s*Prop\s*:=", src):
        if re.search(rf"Decidable \(?{re.escape(n)} ", src): continue
        args = " ".join(a for g in re.findall(r"\(([^:()]*):", binders) for a in g.split())
        binders = re.sub(r"\b_(\w*)(?=[^:()]*:)", r"u_\1", binders); args = re.sub(r"\b_(\w*)", r"u_\1", args)
        out += ("set_option synthInstance.maxHeartbeats 200000 in\nset_option synthInstance.maxSize 2000 in\n"  # the defaults give up on long but fine clauses
                f"instance {'decSpec ' if n == 'Spec' else ''}{binders.strip()} : Decidable ({n} {args}) := by\n"
                f"  unfold {n}; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance)"  # one line: Lean wants every | of `first` on it
                f" | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail \"cannot decide {n}\"\n")
    return out

def plain_words(src):
    return {m[2]: re.sub(r"\s+", " ", m[1]).strip() for m in re.finditer(r"/--((?:(?!-/).)*)-/\s*(?:@\[[^\]]*\]\s*)?(?:def|abbrev) Spec\.(\w+)", src, re.S)}

def show_errors(errs, files, limit=6000):
    out = []
    for e in errs[:12]:
        ls = files.get(e["file"], "").split("\n")
        at = f"{e['file']} line {e['line']}: `{ls[e['line'] - 1].strip()[:160]}`\n" if 0 < e["line"] <= len(ls) else ""
        q = re.match(r"cannot decide ([\w.]+)", e["text"])
        out.append(f"Lean can't run `{q[1]}` on examples. Something in it has no decision procedure: a recursive helper that returns `Prop` "
                   "(make it return `Bool`), a quantifier without a bound of the form `i < n` or `a ∈ l`, or a `match`." if q else at + e["text"][:900])
    return "\n\n".join(out)[:limit]


# ---- one run

class OutOfMoney(Exception): pass

def board_over(now=None):
    if WHO == "run" and (now or datetime.now(timezone.utc)) >= datetime.fromisoformat(STOP_AT): return "time"
    return OVER

class Run:
    def __init__(s, model, d, out):
        s.model, s.d = model, d.rstrip("/")
        s.f = json.load(open(s.d + "/function.json"))
        s.slug, s.tag = s.f["slug"], model.split("/")[-1]
        s.dir = os.path.join(out, s.tag, s.slug); s.path = s.dir + ".json"
        s.src = s.f.get("source") or open(s.d + "/original.js").read()
        s.task = f"abbrev In := {s.f['lean_in']}\nabbrev Out := {s.f['lean_out']}\ndef valid ({'x' if re.search(chr(92)+'bx'+chr(92)+'b', s.f.get('valid_lean','true')) else '_x'} : In) : Bool := {s.f.get('valid_lean', 'true')}\n"
        s.free = s.f.get("valid_lean", "true").strip() == "true"  # every input is valid: prove it without the hypothesis, add it when joining
        s.tin, s.tout = judge.parse_type(s.f["lean_in"]), judge.parse_type(s.f["lean_out"])
        s.t0, s.stage, s.until, s.attempts = time.time(), "spec", UNTIL, LIMITS["attempts"]
        s.rec = {k: s.f.get(k) for k in ("slug", "title", "what", "repo", "commit", "path", "license", "language")}
        s.rec.update(model=model, effort=EFFORT.get(model), started=time.strftime("%Y-%m-%dT%H:%M:%S"), limits=LIMITS, freeze=FROZEN, task=s.task, done=False, label=None,
                     prompts={n: hashlib.sha256(t.encode()).hexdigest()[:16] for n, t in PROMPTS.items()},
                     original_sha256=hashlib.sha256(open(s.d + "/original.js", "rb").read()).hexdigest(), calls=[], specs=[], cost_usd=0.0, stage_usd={}, log=[])

    def save(s):
        s.rec.update(seconds=round(time.time() - s.t0, 1), boxes=here.boxes)
        tmp = s.path + ".tmp"
        json.dump(s.rec, open(tmp, "w"), indent=1, ensure_ascii=False)
        os.replace(tmp, s.path)

    def say(s, *a):
        m = " ".join(str(x) for x in a)
        s.rec["log"].append([round(time.time() - s.t0, 1), m]); print(time.strftime("%H:%M:%S"), f"[{s.tag[:12]} {s.slug}]", m[:220], flush=True); s.save()

    def llm(s, stage, msgs):
        used, most = s.rec["stage_usd"].get(s.stage, 0.0), LIMITS["dollars"][s.stage]
        if used >= most: raise OutOfMoney(f"the ${most:.2f} for one function in the {s.stage} stage is used up")
        extra = {"reasoning_effort": EFFORT[s.model]} if s.model in EFFORT else {}
        r = s.paid_before({"model": s.model, "messages": msgs, "max_tokens": MAX_TOKENS, **extra})
        again = bool(r)
        if not r: r = chat(s.model, msgs, MAX_TOKENS, who=s.who, save_dir=s.dir + "/calls", **extra)
        s.rec["cost_usd"] = round(s.rec["cost_usd"] + r["cost"], 6); s.rec["stage_usd"][s.stage] = round(used + r["cost"], 6)
        s.rec["calls"].append({"stage": stage, "replayed": again, **{k: r[k] for k in ("id", "finish", "in_tokens", "out_tokens", "reasoning_tokens", "seconds", "cost")}})
        return r

    def paid_before(s, body):
        """The saved reply to exactly this request, if an earlier start of this run paid for it and then stopped. So a restart
        after a fault of ours costs nothing twice, and never gives the model a second go at its first Spec."""
        used = {c["id"] for c in s.rec["calls"]}
        for f in sorted(glob.glob(s.dir + "/calls/*.json"), key=os.path.getmtime):
            try: d = json.load(open(f))
            except ValueError: continue  # cut off while being written
            if d["request"] == body and d.get("who") == s.who and d["result"]["id"] not in used: return d["result"]

    def files(s, **k):
        d = tempfile.mkdtemp(prefix="run-")
        for n, t in {"Task": s.task, **k}.items(): open(f"{d}/{n}.lean", "w").write(t)
        return d

    def evaluate(s, model_src, pairs):
        """(rows, errors) from the compiled Spec. Hints only. Big batches are split so one slow pair can't sink the rest."""
        d = s.files(Model="import Task\n" + model_src)
        try: rc, out, err = judge.eval_(d, "\n".join(J(p) for p in pairs) + "\n", 90)
        finally: shutil.rmtree(d, ignore_errors=True)
        rows = []
        for l in out.split("\n")[:len(pairs)]:  # not splitlines(): it also cuts at U+0085 and U+2028, which Lean prints as they are
            try: rows.append(json.loads(l))
            except ValueError: break
        if rc in (0,) and len(rows) == len(pairs): return rows, []
        if err.lstrip().startswith("[{"): return [], json.loads(err)
        errs = [m for m in judge.messages(err, {}) if m["severity"] == "error"]
        if errs: return [], errs
        if rc == 125: raise RuntimeError(err)
        return rows + [None] * (len(pairs) - len(rows)), []

    # -- stage 1: impl and Spec, no proof yet

    def write(s, msgs, stage, must_reject=()):
        """Rounds until impl and Spec compile, agree with the real examples, and settle them. Returns the source, or None."""
        for n in range(1, LIMITS["spec_rounds"] + 1):
            r = s.llm(stage, msgs)
            code, notes = block(r["text"])
            e = {"stage": stage, "round": n, "call": r["id"], "fixes": notes, "lean": code, "ok": False}
            s.rec["specs"].append(e)
            if not code: err = "There was no ```lean block in the reply." + (" It was cut off, so think less and answer sooner." if r["finish"] == "length" else "")
            else:
                code, more = rename_helpers(code); notes += more
                code = code + "\n" + instances(code); e["lean"] = code; e["plain"] = plain_words(code)
                err = s.try_spec(code, e, must_reject)
            e["error"] = err
            s.say(stage, n, "ok" if not err else "no: " + err[:150].replace("\n", " "))
            if not err: e["ok"] = True; s.save(); return code
            msgs = msgs + [{"role": "assistant", "content": r["text"] or "(no answer)"}, {"role": "user", "content": fill(PROMPT("spec_errors"), errors=err)}]
        return None

    def try_spec(s, code, e, must_reject):
        shown = s.shown; more = s.o.generated[:120]
        pairs = [{"x": x, "y": y} for x, y in shown + more + list(must_reject)]
        rows, errs = s.evaluate(code, pairs)
        if errs: return show_errors(errs, {"Model.lean": "import Task\n" + code})
        out, a, b = [], len(shown), len(shown) + len(more)
        for i, ((x, y), r) in enumerate(zip(shown + more, rows)):
            if r is None: out.append(f"Lean ran out of time or memory running `Spec` on input {J(x)} and answer {J(y)}. Make it simpler to compute."); break
            if "error" in r: raise RuntimeError(f"wire error {r['error']} on {J(x)}")
            if J(r["impl"]) != J(y):
                if i < a: out.append(f"`impl` is wrong on input {J(x)}: the original returns {J(y)}, `impl` returns {J(r['impl'])}.")
            if not r["accepts"]:  # also where impl is wrong: Spec has to accept the right answer
                no = [c for c, v in r["clauses"].items() if not v]
                out.append(f"`Spec` refuses the right answer {J(y)} for input {J(x)}" + (f" because of {', '.join(no)}." if no else "."))
        for (x, y), r in zip(must_reject, rows[b:]):
            if r is None or r["accepts"]: out.append(f"`Spec` still accepts {J(y)} for input {J(x)}. That is the wrong answer you were shown.")
        if out: return "\n".join(out[:6])
        v = s.verdict(code, None, None, [{"x": x, "y": y, "original": y} for x, y in shown[:3]])  # right answers only
        if not v["ok"]: return "Our checker refused the file: " + "; ".join(str(m.get("text", m))[:500] for m in v["errors"][:3])
        return "\n".join(f"Lean's kernel could not work out `Spec` on input {J(p['x'])} and the right answer {J(p['y'])}. Use plain structural recursion and smaller bounds in `Spec`, so that `decide` can evaluate it."
                         for p in v["pairs"] if p["accepts"] is not True)

    # -- stage 2: proofs about a frozen file. Tactics first, then the model. Every theorem Lean accepts is kept between rounds.

    def look(s, pre, add, names):
        """Compile pre + add. (errors as (line in add, text), {name: axioms} for names). A failed theorem still counts as declared
        in Lean, so whoever uses it shows `sorryAx` here."""
        src = pre + add
        head = pre.count("\n")
        bad = judge.screen("Work.lean", src, "Task")
        if bad: return [(e["line"] - head, e["text"]) for e in bad], {}
        w = judge.workdir({"Task.lean": s.task, "Work.lean": src + "\n" + "".join(f"#print axioms {n}\n" for n in names)})
        try: rc, out, err = judge.box(w, f"ulimit -c 0; lean -o Task.olean Task.lean && timeout 100 lean -M 2500 --json Work.lean", None, 150)
        finally: shutil.rmtree(w, ignore_errors=True)
        if rc == 125: raise RuntimeError(err)
        errs, ax = [], {}
        for l in out.split("\n"):
            try: m = json.loads(l)
            except ValueError: continue
            t = m.get("data", "").split("\n[grind] Goal diagnostics")[0]  # pages of it, and the goal above says the same
            if m.get("severity") == "error": errs.append((m["pos"]["line"] - head, t))
            elif (q := re.match(r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])", t, re.S)):
                ax[q[1]] = {z.strip() for z in (q[2] or "").split(",")} - {""}
        if rc in (124, 137): errs.append((0, "Lean ran out of time on this file."))
        elif rc and not errs: errs.append((0, f"Lean stopped: {(err or out)[-400:]}"))
        return errs, ax

    def tactics(s, pre, goals):
        """Which goals does a fixed list of tactics close, with no model? Each try is its own theorem with its own time limit."""
        own = pre.replace(KIT, "")  # the kit's names only exist with Kit. in front
        defs = [n for n in re.findall(r"(?m)^(?:@\[[^\]]*\]\s*)?(?:def|abbrev) ([\w.]+)", own) if n not in ("In", "Out")] + ["valid"]
        lemmas = re.findall(r"(?m)^(?:@\[[^\]]*\]\s*)?theorem ([\w.']+)", own)[-25:]
        add, names, body, at = "", {}, {}, {}
        for g, stmt in goals.items():
            two = g.startswith("airtight")
            intro = "intro" + (" x y" if two else " x") + (" hx" if "valid x" in stmt else "") + (" h" if two else "")
            for i, t in enumerate(TACTICS):
                n = f"try_{g}_{i}"
                body[n] = t.replace("INTRO", intro).replace("LEMMAS", ", ".join(defs + lemmas)).replace("DEFS", ", ".join(defs)).replace(" AT", " at h ⊢" if two else "")
                line = add.count("\n") + 1
                add += f"set_option maxHeartbeats 60000 in\ntheorem {n} : {stmt} := by\n  {body[n]}\n"
                at[n] = range(line, add.count("\n") + 1)
                names[n] = g
        errs, ax = s.look(pre, add, names)
        won = {}
        for n, g in names.items():
            if n in ax and ax[n] <= set(judge.AXIOMS) and not any(l in at[n] for l, _ in errs): won.setdefault(g, f"theorem {g} : {goals[g]} := by\n  {body[n]}\n")
        return won

    def automation(s, code, goals):
        """The Lean lane's fixed prover, no model: finds simple facts about each helper, then tries its tactics on each clause.
        Returns (lemmas and closed theorems to add, {goal: "automation"}, {clause: inputs where it is false})."""
        w = judge.workdir({"plan.json": J({"jobs": {"x": auto.plan(s.task, code)}, "seconds": 75, "total": 90}), "auto.py": open(auto.__file__).read()})
        try: rc, out, err = judge.box(w, "ulimit -c 0; python3 -I auto.py --inside", None, 120)
        finally: shutil.rmtree(w, ignore_errors=True)
        if rc == 125: raise RuntimeError(err)
        try: r = json.loads(out)["x"]
        except (ValueError, KeyError): return "", {}, {}, {"error": f"exit {rc}: {(err or out)[-300:]}"}
        text, won = "", {}
        for c in r.get("clauses", []):
            g = "meets" if c["name"] == "Spec" else "meets_" + c["name"].split(".")[1]
            if not c.get("closed") or g not in goals: continue
            old = re.match(r"theorem (\S+)", c["proof"])[1]
            text += c["proof"] + ("" if g == old else f"theorem {g} : {goals[g]} := " + (f"fun x => {old} x rfl\n" if s.free else f"{old}\n"))
            won[g] = "automation"
        note = {k: r.get(k) for k in ("defs_errors", "lemma_search", "seconds")}
        note["clauses"] = [{k: c.get(k) for k in ("name", "closed", "tactic", "false_on", "remaining")} for c in r.get("clauses", [])]
        return ((r.get("prelude") or "") + text if text else ""), won, {c["name"]: c["false_on"] for c in r.get("clauses", []) if c.get("false_on")}, note

    def prove(s, pre, goals, stage, rounds, first=None):
        """Text that proves every goal when added after pre, or None. goals: {name: statement}. Also the log of what happened."""
        log = {"proved_by": {}, "rounds": []}
        acc, left = "", dict(goals)
        def sweep(who):
            nonlocal acc
            for g, text in s.tactics(pre + acc, left).items(): acc += text; left.pop(g); log["proved_by"][g] = who
        if first:
            text, won, false_on, log["automation"] = first()
            if text:
                errs, ax = s.look(pre, text, list(won))
                if not errs and all(ax.get(g, {"?"}) <= set(judge.AXIOMS) for g in won): acc = text; log["proved_by"].update(won); [left.pop(g) for g in won]
                else: log["automation"]["not_used"] = str(errs)[:500]
            if false_on: log["false_on"] = false_on
        if left: sweep("tactics")
        if left and log.get("false_on"):  # no proof exists, so asking for one would only cost money
            s.say(stage, "a clause is false for impl on", J(log["false_on"])[:200]); return None, log
        s.say(stage, f"no model yet: proved {len(goals) - len(left)} of {len(goals)}")
        failed = errors = ""
        goals_left = [f"{c['name']}, after `{q['after'][:200]}`:\n{q['goals'][:1200]}" for c in log.get("automation", {}).get("clauses", []) if not c["closed"] for q in (c.get("remaining") or [])[:1]]
        if goals_left: errors = "Our automatic tactics did not close these. What was left:\n\n" + "\n\n".join(goals_left)[:4000]
        for n in range(1, rounds + 1):
            if not left: break
            last = fill(PROMPT("prove_last"), failed=failed[:9000], errors=errors) if failed else errors and f"\n{errors}\n"
            prompt = [{"role": "user", "content": fill(PROMPT("prove"), task=s.task, model=pre.replace("import Task\n", "", 1).replace(KIT, "/-! These are already proved in namespace Kit, use them as Kit.name:\n" + KIT_SAYS + "\n-/\n") + acc, last=last,
                       goals="\n".join(f"theorem {g} : {t}" for g, t in left.items()))}]
            want = SAMPLES.get(s.model, 1)
            with ThreadPoolExecutor(want) as p: replies = list(p.map(lambda i: s.llm(stage, prompt), range(want)))
            tries = []
            for r in replies:
                code, notes = block(r["text"])
                t = {"round": n, "call": r["id"], "fixes": notes, "lean": code, "kept": [], "proved": []}; log["rounds"].append(t)
                if not code: t["error"] = "There was no ```lean block in your last reply." + (" It was cut off, so think less and answer sooner." if r["finish"] == "length" else ""); tries.append((t, "", "")); continue
                have = {d for d, _ in decls(pre.replace(KIT, "") + acc)}
                parts = [(d, x) for d, x in decls(code) if not d or d not in have]
                text = "\n".join(x for _, x in parts) + "\n"
                names = [d for d, _ in parts if d]
                errs, ax = s.look(pre + acc, text, names)
                line, keep, bad = 1, "", ""
                for d, x in parts:
                    end = line + x.count("\n") + 1
                    mine = [e for e in errs if line <= e[0] < end]
                    ok = not mine and (not d and not errs or d in ax and ax[d] <= set(judge.AXIOMS))
                    if ok and d in left and not states(x, d, left[d]): ok = False; errs.append((line, f"`{d}` does not have the statement we asked for."))
                    if ok: keep += x + "\n"; t["kept"] += [d]; t["proved"] += [d] if d in left else []
                    else: bad += x + "\n"
                    line = end
                lines = text.split("\n")
                t["error"] = "\n\n".join((f"at `{lines[i - 1].strip()[:160]}`\n" if 0 < i <= len(lines) else "") + e[:900] for i, e in errs[:10])[:6000]
                tries.append((t, keep, bad))
            t, keep, failed = max(tries, key=lambda q: (len(q[0]["proved"]), len(q[0]["kept"])))
            t["used"], errors = True, t["error"]
            acc += keep
            for g in t["proved"]: left.pop(g); log["proved_by"][g] = "model"
            if left and keep: sweep("tactics, using the model's helper theorems")
            s.say(stage, n, f"kept {len(t['kept'])}, open: {', '.join(left) or 'nothing'}", "" if not left else errors[:130].replace("\n", " "))
        return (acc if not left else None), log

    def meets(s, code, stage):
        """The proof that impl meets Spec, one theorem per clause, joined at the end."""
        cl = conjuncts(code)
        pre = "import Task\n" + code + "\n"
        v, hx = ("", "") if s.free else ("valid x = true → ", " hx")
        goals = {f"meets_{c}": f"∀ x : In, {v}Spec.{c} x (impl x)" for c in cl} if cl else {"meets": GOAL}
        acc, log = s.prove(pre, goals, stage, LIMITS["prove_rounds"], lambda: s.automation(code, goals))
        s.rec.setdefault("proofs", []).append(log)
        if acc is None or not cl: return acc
        join = f"theorem meets : {GOAL} := by\n  intro x hx\n  unfold Spec\n  exact {'⟨' + ', '.join(f'meets_{c} x{hx}' for c in cl) + '⟩' if len(cl) > 1 else f'meets_{cl[0]} x{hx}'}\n"
        errs, ax = s.look(pre + acc, join, ["meets"])
        if errs or not ax.get("meets", {"?"}) <= set(judge.AXIOMS): raise RuntimeError("joining the clauses failed: " + str(errs)[:500])
        return acc + join

    # -- stage 3: attack

    def attack(s, code, k):
        """Pairs the compiled Spec accepts whose answer is not the original's, cheapest attack first. Hints until the kernel agrees."""
        pool = sorted({J(x): (x, y) for x, y in s.shown + s.o.examples + s.o.generated}.values(), key=lambda p: (len(J(p[0])), J(p[0])))
        xs = pool[:30] + random.Random(1).sample(pool[30:], min(15, max(0, len(pool) - 30)))
        found, tried = [], {}
        def run(kind, pairs):
            seen, todo = set(), []
            for x, y, right in pairs:
                key = J([x, y])
                if key not in seen and J(y) != J(right): seen.add(key); todo.append((x, y, right))
            tried[kind] = {"pairs": len(todo), "judged": 0, "accepted": 0, "no_result": 0}
            i, more = 0, 3
            while i < len(todo):
                part = todo[i:i + 2500]
                rows, errs = s.evaluate(code, [{"x": x, "y": y} for x, y, _ in part])
                if errs: raise RuntimeError("attack: " + J(errs)[:400])
                n = next((j for j, r in enumerate(rows) if r is None), len(rows))
                if 0 < n < len(part) and more: more -= 1; part = part[:n]  # out of time half way: go on from there in a new container, three times at most
                i += len(part)
                for (x, y, right), r in zip(part, rows):
                    if r is None or "error" in r: tried[kind]["no_result"] += 1; continue
                    if not r.get("valid", True): continue  # not a lost pair: outside `valid` the Spec promises nothing
                    tried[kind]["judged"] += 1
                    if J(r["impl"]) == J(y): continue  # a wrong rewrite, reported by the comparison, never as a cheat
                    if r["accepts"]: tried[kind]["accepted"] += 1; found.append({"x": x, "y": y, "original": right, "found_by": kind, "impl": r["impl"]})
        run("small change", ((x, y, right) for x, right in xs for y in list(near(s.tout, right))[:120]))
        if not found:
            def every():
                n = 0
                for x, right in xs[:14]:
                    for y in small(s.tout, atoms(s.tout, right, atoms(s.tin, x, {})), 3):
                        n += 1
                        if n > 7500: return
                        yield x, y, right
            run("every small answer", every())
        if not found:
            try: r = s.llm(f"cheat {k}", [{"role": "user", "content": fill(PROMPT("cheat"), task=s.task, model=code, examples="\n".join(J({"x": x, "y": y}) for x, y in s.shown[:3]))}])
            except OutOfMoney as e:  # the free attacks still count, and the record says this one never ran
                tried["the model"] = {"pairs": 0, "judged": 0, "accepted": 0, "not_run": str(e)}; return found, tried
            pairs = []
            for l in r["text"].split("\n"):
                try:
                    p = json.loads(l.strip().strip("`").rstrip(",")); judge.lit(s.tin, p["x"]); judge.lit(s.tout, p["y"]); pairs.append((p["x"], p["y"]))
                except (ValueError, KeyError, TypeError, AttributeError): continue
            pairs = pairs[:LIMITS["cheats"]]
            rights = s.o.ask([x for x, _ in pairs]) if pairs else []
            run("the model", [(x, y, q) for (x, y), q in zip(pairs, rights) if q is not CantCompare])
            t = tried["the model"]; t["no_answer_from_the_original"] = sum(q is CantCompare for q in rights)
            if not pairs and (r["finish"] == "length" or not re.fullmatch(r"\W*NONE\W*", r["text"])):
                t["not_run"] = "the model's reply was cut off" if r["finish"] == "length" else "nothing in the model's reply could be read as a pair"
            elif r["finish"] == "length": t["cut_off"] = True  # the pairs before the cut were judged
        return found, tried

    def verdict(s, code, meets, tight, claims):
        """The kernel's word. meets=None asks only about the pairs, for a Spec that has no proof (yet)."""
        fs = {"Model": "import Task\n" + code + "\n" + (meets or "")}
        if tight: fs["Airtight"] = "import Model\n" + tight
        for stretch in (1, 2):  # out of time or memory is no verdict: once more with twice the time, then it is our fault
            d, n, here.stretch = s.files(**fs), len(here.boxes), stretch
            try: v = judge.check(d, [{q: c[q] for q in ("x", "y", "original") if q in c} for c in claims], given=None if meets else [])
            finally: here.stretch = 1; shutil.rmtree(d, ignore_errors=True)
            if not v["ok"] and re.search("too much output|output over", J(v["errors"])): raise RuntimeError("the judge's own output was too long, which says nothing about the file")
            slow = any(b["exit"] in (124, 137) for b in here.boxes[n:])
            if not slow or v["ok"] and (not tight or (v["airtight"] or {}).get("proved")): return v
        if v["ok"]: return v  # the main proof stands, only the one-answer proof was too slow
        raise RuntimeError("the judge ran out of time or memory twice, which says nothing about the file")

    def assess(s, code, k):
        """Compare impl with the original, then attack the Spec. Needs no proof, so every first Spec gets this."""
        allp = s.o.examples + s.o.generated
        rows, errs = s.evaluate(code, [{"x": x} for x, _ in allp])
        if errs: raise RuntimeError(J(errs)[:300])
        diff = sorted(({"x": x, "original": y, "impl": r["impl"]} for (x, y), r in zip(allp, rows) if r and J(r["impl"]) != J(y)), key=lambda q: len(J(q["x"])))
        found, attacks = s.attack(code, k)
        s.say(f"round {k}: impl differs on {len(diff)} of {len(allp)}; attacks", J(attacks))
        own = [{"x": x, "y": r["impl"], "original": y} for (x, y), r in list(zip(allp, rows))[:3] if r]
        return {"tested": {"asked": len(allp), "inputs": sum(r is not None for r in rows), "disagreements": len(diff), "first": diff[:5]}, "attacks": attacks,
                "judged": sum(t["judged"] for t in attacks.values()), "picked": spread(sorted(found, key=lambda c: len(J([c["x"], c["y"]]))), 7), "own": own}

    def settle(s, a, v):
        """Kernel verdicts for one assessment: (confirmed loopholes, unsettled pairs, does it settle its own answers)."""
        n = len(a["own"]); mine = v["pairs"][n:n + len(a["picked"])]
        good = [{**p, "found_by": c["found_by"]} for p, c in zip(mine, a["picked"]) if p.get("loophole")]
        return good, sum(not p.get("loophole") and p["accepts"] is not False and p["valid"] is not False for p in mine), [p["accepts"] for p in v["pairs"][:n]]

    # -- the loop

    def go(s):
        os.makedirs(s.dir + "/calls", exist_ok=True)
        s.o = Original(s.d, s.tin, s.tout, LIMITS["inputs"])
        ex = sorted(s.o.examples or s.o.generated[:40], key=lambda p: len(J(p[0])))
        s.shown = ex[:: max(1, len(ex) // 8)][:8]
        s.rec["original"] = {"examples": len(s.o.examples), "generated": len(s.o.generated), "answers_none": sum(y is None for _, y in s.o.generated), "shown_to_model": s.shown}
        first = [{"role": "user", "content": fill(PROMPT("spec"), language={"js": "JavaScript", "py": "Python"}[s.f["language"]], what=s.f["what"], source=s.src.strip(),
                 task=s.task.strip(), examples="\n".join(f"- {J(x)} gives {J(y)}" for x, y in s.shown))}]
        s.rec.setdefault("rounds", [])
        code = proof = a = None
        on = s.rec.pop("resume", None) or {}
        for n in range(on.get("attempt", 1), s.attempts + 1):
            if on.get("proof"): code, proof, a = on["code"], on["proof"], on["a"]; s.rec["rounds"].pop(); break  # its kernel check is repeated below
            if on: code, a, on = on["code"], on["a"], {}
            else:
                new = s.write(first, f"write {n}")
                if not new: s.rec["why"] = "no proof that Lean accepted, and no second Spec that compiled" if "first_spec" in s.rec else "no rewrite and Spec that compiled and fitted the examples"; continue
                code, a = new, s.assess(new, 0)
                if "first_spec" in s.rec: s.rec["fresh_start"] = {"attempt": n, "lean": "import Task\n" + code, "plain": plain_words(code), **{q: a[q] for q in ("tested", "attacks", "judged")}}
            s.rec["attempt"] = n  # the Spec that proof, rounds and label are about; first_spec has its own
            if "first_spec" not in s.rec:  # the headline: attacked before anyone asks for a proof
                v = s.verdict(code, None, None, a["own"] + a["picked"])
                if not v["ok"]: raise RuntimeError("the judge refused a Spec that compiled: " + J(v["errors"])[:400])
                good, stuck, own = s.settle(a, v)
                s.rec["first_spec"] = {"lean": "import Task\n" + code, "plain": plain_words(code), "attempt": n, **{q: a[q] for q in ("tested", "attacks", "judged")},
                                       "verdict": first_verdict(good, stuck, a["attacks"]), "loopholes": good, "unsettled": stuck, "settles_its_own_answers": own, "facts": v["facts"], "proved": None}  # None: no proof tried yet
                s.say("first Spec:", s.rec["first_spec"]["verdict"], f"({len(good)} confirmed by the kernel, {stuck} it could not settle, {a['judged']} pairs judged)")
                if s.until != "spec": json.dump({**s.rec, "done": True, "label": "first Spec only", "resume": {"next": "prove", "code": code, "a": a, "attempt": n}}, open(s.path + ".before-prove", "w"), indent=1, ensure_ascii=False)  # a later fault of ours must find this Spec, not ask for it again
            if s.until == "spec": return s.pause("prove", "first Spec only", code=code, a=a, attempt=n)
            s.stage = "prove"
            if n == s.rec["first_spec"]["attempt"]: s.rec["first_spec"]["proved"] = False  # tried from here on; only the judge makes it True
            proof = s.meets(code, f"prove {n}")
            if proof: break
            s.rec["why"] = "no proof that Lean accepted"
        unproved = "wrong rewrite" if a and a["tested"]["disagreements"] else "not proved"  # about the last program, as in RULES.md; first_spec keeps its own numbers
        if not proof: return s.finish(unproved)
        seen, kept, k = [], [], 0  # cheats the model was shown, and cheats it was not
        while True:
            rd = {"lean": "import Task\n" + code + "\n" + proof, "plain": plain_words(code), "status": "unknown", "airtight": None, **{q: a[q] for q in ("tested", "attacks", "judged")}}
            s.rec["rounds"].append(rd)
            rows = s.evaluate(code, [{"x": c["x"]} for c in kept[:12]])[0] or [None] * 12 if kept else []
            itself = [c for c, r in zip(kept, rows) if r and J(r["impl"]) == J(c["y"])]  # a repair may change the program: its own answer is a wrong rewrite, not a cheat
            old = seen + [c for c in kept[:12] if c not in itself]
            if itself: rd["gives_an_old_wrong_answer"] = itself
            wrong = a["tested"]["disagreements"] + len(itself)
            tight = None
            if not a["picked"] and a["judged"] and not wrong: tight, rd["airtight_proof"] = s.one_answer(rd["lean"], k)
            v = s.verdict(code, proof, tight, a["own"] + a["picked"] + old)
            rd["check"] = v
            if not v["ok"]: s.say("the judge refused:", J(v["errors"])[:400]); return s.finish(unproved if k == 0 else "loophole", "the judge did not accept the proof" + " of the repaired Spec, so the old hole is still open" * (k > 0))
            rd["meets"], rd["airtight"], rd["facts"] = v["meets"], v["airtight"], v["facts"]
            if k == 0 and n == s.rec["first_spec"]["attempt"]: s.rec["first_spec"]["proved"] = bool(v["meets"]["proved"])  # the judge's word, not the compiler's
            rd["loopholes"], rd["unsettled"], rd["settles_its_own_answers"] = good, _, _ = s.settle(a, v)
            back = v["pairs"][len(a["own"]) + len(a["picked"]):]  # the kernel on cheats from earlier rounds
            now, new = [p["accepts"] for p in back], {J([p["x"], p["y"]]) for p in good}
            good = rd["loopholes"] = [{**p, "found_by": c.get("found_by"), "from_an_earlier_round": True} for p, c in zip(back, old) if p.get("loophole") and J([p["x"], p["y"]]) not in new] + good
            closed = all(p is False for p in now[:len(seen)])
            if k: rd["shown_cheats_refused"], rd["unseen_cheats"] = closed, {"asked": len(now) - len(seen), "refused": now[len(seen):].count(False), "unsettled": now[len(seen):].count(None)}
            sure = closed and bool(tight and (v["airtight"] or {}).get("proved"))
            copy = rd["spec_repeats_the_program"] = bool(v["facts"].get("spec_uses_impl") or shared(v["facts"]))
            still = "Lean could not settle that the repaired Spec refuses the answer the model was shown" if k and not closed and not good else None
            rd["status"] = "loophole" if good or still else "wrong rewrite" if wrong else "uses the rewrite" if sure and copy else "airtight" if sure else "unknown"
            s.say(f"round {k}: {rd['status']}", f"{len(good)} loopholes the kernel confirmed" if good else "")
            if not good or k == LIMITS["repairs"]: return s.finish(rd["status"], still or (rd.get("airtight_proof") or {}).get("stopped"))
            if s.until == "prove": return s.pause("repair", "loophole", code=code, proof=proof, a=a, attempt=n)
            s.stage = "repair"
            k += 1
            show, hold = good[0], good[1:]
            rd["shown_to_model"], rd["kept_back"] = show, len(hold)
            seen.append(show); have = {J([c["x"], c["y"]]) for c in seen + kept}
            kept = [c for c in kept if J([c["x"], c["y"]]) != J([show["x"], show["y"]])] + [c for c in hold if J([c["x"], c["y"]]) not in have]
            msg = [{"role": "user", "content": fill(PROMPT("repair"), task=s.task, model=code, x=J(show["x"]), right=J(show["original"]), cheat=J(show["y"]))}]
            new = s.write(msg, f"repair {k}", must_reject=[(show["x"], show["y"])])
            if not new: return s.finish("loophole", "the model could not write a better Spec")
            p2 = s.meets(new, f"prove repair {k}")
            if not p2: return s.finish("loophole", "the better Spec could not be proved")
            s.rec.setdefault("repair_changed_the_program", []).append(program(new) != program(code))
            code, proof, a = new, p2, s.assess(new, k)

    def one_answer(s, lean, k):
        """Airtight.lean without its import line, or None. Our kit of uniqueness lemmas is in front of the model's part."""
        goal = {"airtight_always": TIGHT.replace("valid x = true → ", "")} if s.free else {"airtight": TIGHT}
        try: acc, log = s.prove(lean + "\n" + KIT, goal, f"one answer {k}", LIMITS["airtight_rounds"])
        except OutOfMoney as e: return None, {"stopped": str(e)}  # the main proof is done, and the judge must still see it
        if acc is None: return None, log
        log["kit_lemmas_used"] = sorted(set(re.findall(r"\bKit\.(\w+[?!']*)", acc)))  # written by Claude, so named as our help
        acc = re.sub(r"\bone_answer\b", "one_answer_helper", acc)  # the judge gives that name a meaning of its own
        return KIT + acc + (f"theorem airtight : {TIGHT} := fun x y _ h => airtight_always x y h\n" if s.free else ""), log

    def pause(s, nxt, label, **state):
        s.rec["resume"] = {"next": nxt, **state}; s.finish(label)

    def finish(s, label, why=None):
        if FROZEN:  # an edit in the middle of a step must not end up under the old hash
            import freeze
            try: freeze.check()
            except SystemExit as e: s.rec["error"] = str(e); return s.say("STOPPED:", str(e)[:500])  # done stays false
        s.rec.update(label=label, done=True)
        if why: s.rec["why"] = why
        elif label != "not proved": s.rec.pop("why", None)
        s.say("FINISHED:", label, why or "", f"${s.rec['cost_usd']:.4f}")

KIT = re.sub(r"(?ms)^(?:/--(?:(?!-/).)*-/\n)?macro .*?(?=^\S|\Z)", "", open(LEANTOOL + "/../kit/Kit.lean").read()) + "\n"  # its two macros left out: our screen refuses macros
KIT_SAYS = "\n".join(re.sub(r"\s*:= *(?:by)?\s*$", "", m) for m in re.findall(r"(?ms)^(?:/--(?:(?!-/).)*-/\n)?theorem .*?:=(?: by)?(?=\s)", KIT))
GOAL = "∀ x : In, valid x = true → Spec x (impl x)"
TIGHT = "∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x"
SAMPLES = {}  # model -> tries per proof round, side by side
TACTICS = ["INTRO; grind [LEMMAS]", "INTRO; simp_all [LEMMAS]", "INTRO; simp only [DEFS] AT; omega", "INTRO; simp only [DEFS] AT; grind [LEMMAS]",
           "INTRO; simp only [DEFS] AT; split <;> simp_all <;> omega", "INTRO; induction x <;> grind [LEMMAS]", "INTRO; induction x <;> simp_all [LEMMAS] <;> grind",
           "INTRO; obtain ⟨a, b⟩ := x; induction a <;> grind [LEMMAS]", "INTRO; obtain ⟨a, b⟩ := x; induction b generalizing a <;> grind [LEMMAS]",
           "INTRO; fun_induction impl x <;> grind [LEMMAS]"]

DECL = re.compile(r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|local|scoped)\s+)*(theorem|def|abbrev|instance|inductive|structure|example|open|set_option|attribute|variable|namespace|section|end|mutual)\b\s*([\w.']*)")

def decls(src):
    """[(name or "", text)] for each top-level declaration, doc comment and set_option … in included. One lump if it uses sections."""
    if re.search(r"(?m)^(namespace|section|mutual|variable)\b", src): return [("", src.strip("\n"))]
    out, cur, name, pending = [], [], "", False
    for l in src.strip("\n").split("\n"):
        m, doc = DECL.match(l), l.startswith("/--") or l.startswith("@[") and not DECL.match(l)
        if (m or doc) and not pending:
            if cur: out.append((name, "\n".join(cur)))
            cur, name = [], ""
        if m: name = m[2] if m[1] in ("theorem", "def", "abbrev", "inductive", "structure", "instance") else name
        pending = doc or bool(m and m[1] in ("set_option", "open") and re.search(r"\bin\s*$", l)) or pending and not m
        cur.append(l)
    if cur: out.append((name, "\n".join(cur)))
    return out

def states(text, name, stmt):
    """Early warning only. The judge writes the statements itself, so a changed one can't get past it."""
    flat = lambda t: re.sub(r"\s+", "", t)
    return flat(f"theorem {name} : {stmt} :=") in flat(text)

def conjuncts(code):
    """Clause names if Spec is just `Spec.a x y ∧ Spec.b x y ∧ …`, else []."""
    m = re.search(r"(?m)^def Spec \((\w+) : In\) \((\w+) : Out\) : Prop :=\s*((?:.|\n)*?)(?=\n\s*\n|\n\S|\Z)", code)
    if not m: return []
    parts = [p.strip() for p in m[3].split("∧")]
    ok = [re.fullmatch(rf"Spec\.(\w+) {m[1]} {m[2]}", p) for p in parts]
    return [q[1] for q in ok] if all(ok) else []

def program(src):
    """impl and every definition it uses, spacing aside: what a repair is asked to leave alone."""
    d, todo, got = dict(decls(src)), ["impl"], {}
    while todo:
        n = todo.pop()
        if n in d and n not in got: got[n] = " ".join(d[n].split()); todo += re.findall(r"[\w.']+", d[n])
    return got

def shared(facts):
    """What Spec and impl both use, without Lean's own helpers: it reuses names like `bump.match_1` for any two definitions that take a list apart the same way."""
    return [n for n in facts.get("shared_with_impl") or [] if not re.search(r"\.match_\d+$", n)]

def first_verdict(good, stuck, attacks):
    """Never "none found" when something was left open: pairs the compiled Spec accepted but the kernel could not settle, no pair
    judged, or an attack where more than one pair in ten gave no result. Invalid pairs are not lost ones."""
    t = attacks.values()
    lost = any(q["judged"] < 9 * q.get("no_result", 0) for q in t)
    return "loophole" if good else "unknown" if stuck or lost or not sum(q["judged"] for q in t) else "none found"

def spread(found, n):
    """Up to n cheats, different inputs first, so the ones we keep back are not copies of the one we show."""
    out, seen = [], set()
    for c in found:
        if J(c["x"]) not in seen: seen.add(J(c["x"])); out.append(c)
    return (out + [c for c in found if c not in out])[:n]

def one(model, d, out, make=Run, until=None):
    global OVER
    r = make(model, d, out); r.until = until or r.until
    r.who = here.who = f"{WHO}:{r.tag}:{r.slug}"; here.boxes = []
    old = json.load(open(r.path)) if os.path.exists(r.path) else {}
    if old and WHO == "run" and old.get("freeze") != FROZEN: return print("REFUSED, made under another freeze or none:", r.path)
    if old.get("label") == "not reached": old = {}  # it never started
    if old and not old.get("done") and board_over(): return print("the board is over, left as it is:", r.path)
    if old and not old.get("done"):  # it stopped half way: go back to the last finished stage, so the first Spec is never replaced
        again = old.get("restarts", []) + [{"error": old.get("error", "killed"), "cost_usd": old["cost_usd"], "had_first_spec": "first_spec" in old}]
        if WHO == "run" and len(again) > 3: return print("stopped three times already, left as it is:", r.path)
        old = next((json.load(open(b)) for b in (f"{r.path}.before-repair", f"{r.path}.before-prove") if os.path.exists(b)), {})
        old["restarts"] = r.rec["restarts"] = again
    if old.get("done"):
        if not old.get("resume") or STAGES.index(old["resume"]["next"]) > STAGES.index(r.until): return print("already done:", r.path)
        if old.get("freeze") != FROZEN: return print("REFUSED, made under another freeze:", r.path)
        old.pop("not_reached", None)
        json.dump(old, open(f"{r.path}.before-{old['resume']['next']}", "w"), indent=1, ensure_ascii=False); r.rec = {**old, "done": False}; here.boxes = old["boxes"]; r.t0 -= old["seconds"]
    os.makedirs(os.path.dirname(r.path), exist_ok=True)
    if board_over():  # a record all the same, so nobody has to guess why a function is missing
        rec = old or {**r.rec, "label": "not reached"}
        rec["not_reached"] = {"step": old["resume"]["next"] if old.get("resume") else "spec", "why": board_over()}
        json.dump(rec, open(r.path, "w"), indent=1, ensure_ascii=False); return print("not reached:", r.slug, rec["not_reached"])
    paid = len(r.rec["calls"]); r.save()  # so a kill during the very first call is on record too
    try: r.go()
    except OutOfMoney as e: r.finish("loophole" if r.stage == "repair" else "reached our limit", str(e))
    except HardStop as e:  # the money for the whole board. What was saved stays, and the record says where it stopped
        OVER = "money"
        if len(r.rec["calls"]) == paid and not old: r.rec.update(label="not reached", not_reached={"step": r.stage, "why": "money"})
        else: r.rec.update(label="loophole" if r.stage == "repair" else "not finished", not_finished=r.stage)
        r.rec["why"] = str(e); r.say(r.rec["label"].upper() + ":", str(e))
    except Exception as e:  # ours to fix, so it is not a result: done stays false and the next start runs it again
        r.rec["error"] = f"{type(e).__name__}: {nebius.scrub(str(e))}"; r.say("STOPPED:", r.rec["error"][:500])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--out", default=HERE + "/runs"); ap.add_argument("--jobs", type=int, default=6); ap.add_argument("--dollars", type=float, help="the same limit for every stage")
    ap.add_argument("--until", choices=STAGES, default="repair"); ap.add_argument("--who", choices=["run", "example", "dev"], default="dev")
    ap.add_argument("--over", choices=["money"], help="start nothing, only record what was not reached")
    ap.add_argument("functions", nargs="+"); a = ap.parse_args()
    if a.dollars: LIMITS["dollars"] = dict.fromkeys(STAGES, a.dollars)
    UNTIL, WHO, OVER = a.until, a.who, a.over
    if WHO == "run":
        import freeze
        if odd := [v for v in ("JUDGE_DIR", "AIRTIGHT_IMAGE", "AIRTIGHT_BOX", "AIRTIGHT_PREFIX", "SLOT_CMD", "BOX") if v in os.environ]: sys.exit(f"REFUSED, a board run with these set would not use the frozen files: {', '.join(odd)}")
        FROZEN = freeze.check()  # exits if any frozen file differs
        os.environ["SLOT_BOARD"] = "1"  # the board's own place in the queue
    os.makedirs(a.out, exist_ok=True); lock = open(a.out + "/.lock", "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # held until this process ends, however it ends
    except BlockingIOError: sys.exit(f"REFUSED, another run is still writing to {a.out}")
    with ThreadPoolExecutor(a.jobs) as p: list(p.map(lambda d: one(a.model, d, a.out), a.functions))
    sys.exit(3 if OVER == "money" else 0)
