"""Reads ordinary Lean theorems about a function, such as `theorem isort_sorted (xs : List Nat) : (isort xs).Pairwise (· ≤ ·)`,
as the Spec that `attack` needs: in each statement, `isort xs` becomes "the answer y".

This is text work, so it can misread a file. That's why Lean checks every part (CHECK below): it takes the real theorem, puts an arbitrary
y in place of `isort xs`, and compares. A part that isn't the same is left out, and attack.py says so."""
import re

CHECK = """import Lean
import Target
open Lean Meta Elab Command
namespace ProvedWrong.Check
/-- The binders of a statement. A type or an instance becomes what `impl` has in that place (`front`). One that `impl` doesn't have would
make the statement weaker, so then it's not the same, unless there's only one such instance anyway: a proof, or a `Decidable`. -/
partial def peel (t : Expr) (fill : List (Option Expr)) (xs : Array Expr) (k : Array Expr → Expr → MetaM Bool) : MetaM Bool := do
  match t with
  | .forallE n d b bi =>
    let rest := fill.drop 1
    if (d.isSort && !d.isProp) || bi.isInstImplicit then
      if let some (some a) := fill.head? then
        unless ← isDefEq (← inferType a) d do return false
        peel (b.instantiate1 a) rest xs k
      else if d.isSort then return false
      else
        unless (← isProp d) || (← forallTelescopeReducing d fun _ r => return r.isAppOf ``Decidable) do return false
        peel (b.instantiate1 (← synthInstance d)) rest xs k
    else withLocalDecl n .default d fun x => do peel (b.instantiate1 x) rest (xs.push x) k
  | _ => k xs t
partial def tuple : List Expr → MetaM Expr
  | [] => throwError "no input"
  | [a] => pure a
  | a :: l => do mkAppM ``Prod.mk #[a, ← tuple l]
/-- A new variable for every argument that isn't one already, with `variable = argument` in front. -/
partial def vars (args xs : List Expr) (vs eqs : Array Expr) (k : Array Expr → Array Expr → MetaM Bool) : MetaM Bool := do
  match args with
  | [] => k vs eqs
  | a :: l =>
    if a.isFVar && xs.contains a && !vs.contains a then vars l xs (vs.push a) eqs k
    else withLocalDecl `v .default (← inferType a) fun v => do
      withLocalDecl `h .default (← mkEq v a) fun h => vars l xs (vs.push v) (eqs.push h) k
/-- The first call of f with all its inputs in a statement with these binders. -/
def callIn (f : Name) (n : Nat) (xs : Array Expr) (body : Expr) : MetaM (Option Expr) := do
  let mut call := none
  for e in (← xs.mapM fun x => inferType x).push body do
    if call.isNone then call := e.find? fun e => e.isAppOf f && !e.hasLooseBVars && (e.getAppNumArgs ≥ n)
  return call
/-- What a call has in front of its n inputs: types and instances. -/
def front (n : Nat) (e : Expr) : List Expr := e.getAppArgs.toList.take (e.getAppNumArgs - n)
/-- Is `part x y` the statement of `thm`, with y for every `f x`? For all x and y, by definition, and for the same f as in `impl`. -/
def same (f thm part : Name) (n : Nat) (hides : NameSet) : MetaM Bool := do
  let some (.defnInfo v) := (← getEnv).find? `impl | return false
  let some own := v.value.find? fun e => e.isAppOf f && (e.getAppNumArgs ≥ n) | return false
  let bad := fun (e : Expr) => e.getUsedConstants.any hides.contains
  if (front n own).any fun a => a.hasLooseBVars || bad a then return false
  let type ← instantiateMVars (← inferType (← mkConstWithFreshMVarLevels thm))
  let fill ← forallTelescope type fun xs body => do
    let some e ← callIn f n xs body | return []
    return xs.toList.map fun x => (((front n e).zip (front n own)).find? (·.1 == x)).map (·.2)
  peel type fill #[] fun xs body => do
    let some e ← callIn f n xs body | return false
    unless (front n e).length == (front n own).length && (← isDefEq e.getAppFn own.getAppFn) do return false
    for (a, b) in (front n e).zip (front n own) do unless ← isDefEq a b do return false
    vars (e.getAppArgs.toList.drop (e.getAppNumArgs - n)) xs.toList #[] #[] fun vs eqs => do
      let rest := xs.filter fun x => !vs.contains x
      let p ← kabstract (← mkForallFVars rest body) e
      withLocalDecl `y .default (← inferType e) fun y => do
        let p ← mkForallFVars eqs (p.instantiate1 y)
        if bad p then return false
        isDefEq (mkApp2 (mkConst part) (← tuple vs.toList) y) p
run_cmd liftTermElabM do
  let env ← getEnv
  let some m := env.getModuleIdx? `Target | throwError "no module"
  let here := (env.header.moduleData[m.toNat]!).constNames
  let user := fun n => (privateToUserName? n).getD n
  let parts : List (String × Name) := [%s]
  let find := fun (s : String) =>
    here.toList.filter fun n => (user n).toString (escape := false) == s
  let f ← match find "%s" with | [n] => pure n | _ => do pure (← resolveGlobalConst (mkIdent "%s".toName)).head!
  -- f, and everything from its file on that is built from it, however deep: a theorem about one of those is about f as well
  let start := ((env.getModuleIdxFor? f).getD m).toNat
  let later := (List.range (env.header.moduleData.size - start)).flatMap fun i => (env.header.moduleData[start + i]!).constNames.toList
  let mut hides : NameSet := NameSet.empty.insert f
  if let some (.defnInfo v) := env.find? f then for n in v.all do hides := hides.insert n       -- defined in one `mutual` block
  let mut more := true
  while more do
    more := false
    for n in later do
      if !hides.contains n then
        let used : Array Expr := match env.find? n with
          | some (.defnInfo v) => #[v.type, v.value]
          | some (.opaqueInfo v) => #[v.type, v.value]
          | some (.inductInfo v) => #[v.type] ++ (v.ctors.toArray.filterMap fun c => (env.find? c).map (·.type))
          | some (.ctorInfo v) => #[v.type]
          | _ => #[]
        if used.any fun e => e.getUsedConstants.any hides.contains then
          hides := hides.insert n; more := true
          if let .str p "_unsafe_rec" := n then hides := hides.insert p          -- a `partial def`
  for (t, part) in parts do
    let ok ← try (match find t with | [n] => same f n part %d hides | _ => pure false) catch _ => pure false
    logInfo m!"provedWrong {if ok then "same" else "other"} {part} {((find t).map fun n => (user n).toString (escape := false)).headD "-"}"
  -- a theorem Lean wrote itself: nobody can take a reserved name such as `f.induct`, and `mk.inj` belongs to a constructor
  let own := fun (n : Name) => isReservedName env n || isReservedName env (user n) || (user n).isInternal || (env.find? n.getPrefix matches some (.ctorInfo _))
  for n in later do
    if let some v := env.find? n then       -- theorems, axioms, instances: whatever states something
      if v.type.getUsedConstants.any hides.contains then if ← try isProp v.type catch _ => pure true then logInfo m!"provedWrong {if own n then "auto" else "about"} {(user n).toString (escape := false)}"
"""
NAME = r"[^\W\d][\w'!?₀-₉]*"
OPEN, CLOSE = "([{⦃⟨", ")]}⦄⟩"
FORM = r"^(?:@\[\w+\]\s*)?(?:def|abbrev|inductive|structure)\s+(?:In|Out|impl|Spec)\b"
# Lean core can't decide these three, and people write them all the time.
HELP = {"↔": """instance provedWrong_mem {α} [DecidableEq α] (s t : List α) : Decidable (∀ a, a ∈ s ↔ a ∈ t) :=
  decidable_of_iff ((∀ a, a ∈ s → a ∈ t) ∧ ∀ a, a ∈ t → a ∈ s) ⟨fun h a => ⟨h.1 a, h.2 a⟩, fun h => ⟨fun a => (h a).1, fun a => (h a).2⟩⟩""", "count": """instance provedWrong_count {α} [DecidableEq α] (s t : List α) : Decidable (∀ a, s.count a = t.count a) := decidable_of_iff (s.Perm t) List.perm_iff_count""", "some": """instance provedWrong_some {α} (o : Option α) (p : α → Prop) [DecidablePred p] : Decidable (∀ a, o = some a → p a) :=
  match o with
  | none => .isTrue nofun
  | some b => decidable_of_iff (p b) ⟨fun h _ e => Option.some.inj e ▸ h, fun h => h b rfl⟩"""}


TEXT = r'"(?:\\.|[^"\\])*"' + r"|(?<![\w'])'(?:\\[^']+|[^'\\])'"          # a string or a character: "a -- b", '('


def plain(src):
    """The file without comments, every line still in its place. Block comments can sit inside each other."""
    out, i, depth = [], 0, 0
    outside, inside = re.compile(TEXT + r"|--[^\n]*|/-|.", re.S), re.compile(r"/-|-/|.", re.S)
    while i < len(src):
        t = (inside if depth else outside).match(src, i)[0]; i += len(t); was = depth
        depth += (t == "/-") - (t == "-/" and depth > 0)
        out.append(re.sub(r"[^\n]", " ", t) if was or depth or t.startswith("--") else t)
    return "".join(out)


def upto(s, i, ends):
    """The first place from i on, outside all brackets and strings, where one of `ends` starts; or the end of the text."""
    depth, text = 0, re.compile(TEXT, re.S)
    while i < len(s):
        if depth == 0 and any(s.startswith(e, i) for e in ends): return i
        m = text.match(s, i) if s[i] in "\"'" else None
        if m: i = m.end(); continue
        depth += (s[i] in OPEN) - (s[i] in CLOSE); i += 1
    return i


def binders(s):
    """"(a b : Nat) {l : List α} [LE α]" -> [("(", ["a", "b"], "Nat"), ("{", ["l"], "List α"), ("[", [], "LE α")]"""
    out, i = [], 0
    while i < len(s):
        if s[i] in OPEN:
            j = upto(s, i + 1, CLOSE); t = s[i + 1:j]; k = upto(t, 0, [":"])
            out.append(("[", [], t) if s[i] == "[" else (s[i], t[:k].split(), t[k + 1:].strip())); i = j + 1
        elif s[i].isspace(): i += 1
        else: m = re.match(r"\S+", s[i:]); out.append(("(", [m[0]], "")); i += len(m[0])
    return out


def blocks(code):
    """[(place, [(kind, name)])]: which namespaces and sections are open from there on."""
    marks, stack = [(0, [])], []
    for m in re.finditer(r"^[ \t]*(?:(?:noncomputable|public)[ \t]+)*(namespace|section|mutual|end)\b[ \t]*(\S*)", code, re.M):
        stack = stack[:-1] if m[1] == "end" else stack + [(m[1], m[2])]
        marks.append((m.end(), stack))
    return marks


def full(code):
    """A function that gives a name at some place in the file its full name, with the namespaces around it."""
    marks = [(i, [n for k, n in stack if k == "namespace"]) for i, stack in blocks(code)]
    return lambda i, name: name[7:] if name.startswith("_root_.") else ".".join([p for j, p in marks if j <= i][-1] + [name])


def scope(code, pos, bs, st):
    """The binders of a theorem at pos, with the ones it takes from `variable` lines in front."""
    have, text, need = {n for _, ns, _ in bs for n in ns}, " ; ".join([t for _, _, t in bs] + [st]), []
    for k, n, t in reversed([(k, n, t) for v in re.findall(r"^[ \t]*variable\s+(.*)$", code[:pos], re.M) for k, ns, t in binders(v) if k != "[" for n in ns]):
        if n not in have and re.search(rf"(?<![\w.']){re.escape(n)}(?![\w'])", text): have.add(n); need.insert(0, (k, [n], t)); text += " ; " + t
    return need + bs


def ending(code, i):
    """Where the statement that starts at i ends: at its `:=`, not at one that belongs to a `let`, or at the first `| pattern =>`."""
    j = i
    while True:
        j = upto(code, j, [":=", "\n"]); t = code[i:j]
        if j >= len(code): return j
        if code[j] == "\n":
            if re.match(r"\s*\|(?!\|)", code[j:]) and not re.search(r"\bmatch\b(?:(?!\bwith\b).)*\bwith\b", t, re.S): return j
            j += 1
        elif len(re.findall(r"\b(?:let|have)\b", t)) <= t.count(":="): return j
        else: j += 2


def statements(code):
    """[(full name, binders, statement)] of every theorem in the file."""
    out, name = [], full(code)
    for m in re.finditer(r"^[ \t]*(?:(?:open|set_option)\b[^\n]*?\bin\s+)*(?:@\[[^\]]*\]\s*)?(?:(?:private|protected)\s+)*(?:theorem|lemma)\s+((?:«[^»]*»|[^\s:({\[«])+)", code, re.M):
        i = upto(code, m.end(), [":"]); j = ending(code, i + 1)
        lines = [l.strip() for l in code[i + 1:j].split("\n") if l.strip()]
        bs, st = binders(code[m.end():i]), " ".join(l + ";" * (bool(re.match(r"(?:let|have)\b", l)) and l[-1] != ";" and ";" not in l) for l in lines)
        while (q := re.match(r"∀\s*", st)):            # `∀ xs : List Nat, P` is the same as a binder in front
            c = upto(st, q.end(), [","]); b = st[q.end():c]
            if re.match(rf"(?:{NAME}\s+)*{NAME}\s*(?:∈|>|<|≥|≤|≠|⊆)", b): break
            k = upto(b, 0, [":"]); bs += binders(b) if k == len(b) else [("(", b[:k].split(), b[k + 1:].strip())]; st = st[c + 1:].strip()
        out.append((name(m.start(), m[1]), scope(code, m.start(), bs, st), st))
    return out


def functions(code):
    name = full(code)
    return list(dict.fromkeys(name(m.start(), m[1]) for m in re.finditer(r"^[ \t]*(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable)\s+)*def\s+((?:«[^»]*»|[^\s:({\[«])+)", code, re.M)))


def uses(code):
    """{function: the functions of this file that its definition names, directly or through others}. Only a guess from the text."""
    name, words = full(code), {}
    ms = list(re.finditer(r"^[ \t]*(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|partial|unsafe)\s+)*(def|abbrev|theorem|lemma|instance|structure|inductive|example|axiom|namespace|section|mutual|end|open|variable|#\w+)\b[ \t]*([^\s:({\[]*)", code, re.M))
    for m, e in zip(ms, [m.start() for m in ms[1:]] + [len(code)]):
        if m[1] == "def": words[name(m.start(), m[2])] = set(re.findall(NAME, code[m.end():e]))
    out, before = {f: {g for g in words if g != f and g.split(".")[-1] in ws} for f, ws in words.items()}, None
    while out != before: before, out = out, {f: gs.union(*(out[g] for g in gs)) for f, gs in out.items()}
    return out


def signature(text):
    """"{α : Type} → [DecidableEq α] → List α → List α" -> (["α"], ["List α"], "List α")"""
    parts, i, text = [], 0, " ".join(text.split())
    while i <= len(text): j = upto(text, i, ["→"]); parts.append(text[i:j].strip()); i = j + 1
    kinds = [p for p in parts[:-1] if re.match(r"[{⦃].*: (?:Type|Sort)\b", p)]
    args = [re.sub(rf"^\({NAME} : (.*)\)$", r"\1", p) for p in parts[:-1] if p[0] not in "{⦃["]
    return [n for p in kinds for n in p[1:p.index(":")].split()], args, parts[-1]


def atoms(s, i, n):
    """The n arguments that start at i, as text, and where they end. None if they aren't plain arguments."""
    out = []
    for _ in range(n):
        m = re.compile(r"\s*").match(s, i); j = m.end()
        if j >= len(s) or (j == i and s[j] not in OPEN): return None
        o = j + s.startswith("#[", j)
        if s[o] in OPEN: k = upto(s, o + 1, CLOSE) + 1
        else:
            m = re.compile(rf"""{NAME}(?:\.{NAME})*|\d+|"[^"]*"|'(?:\\\\.|[^'])'""").match(s, j)
            if not m: return None
            k = m.end()
        if s[k:k + 1] in (".", "'") or ":=" in s[j:k]: return None
        out.append(s[j:k]); i = k
    return out, i


WORDS = {"if", "then", "else", "match", "with", "in", "let", "have", "by", "from", "at", "fun", "show", "do", "return"}

def calls(s, f, args):
    """Every full call of f in s: [(start, end, arguments)]. `List.map f xs` is none: there f is an argument."""
    out, ways, n = [], [f.split(".", i)[-1] for i in range(f.count(".") + 1)], len(args)
    me = next((i for i, t in enumerate(args) if "." in f and re.match(rf"\(?{re.escape(f.split('.')[-2])}\b", t)), 0)      # `l.pad n`: which argument l is
    for m in re.finditer(rf"(?<![\w.'])(?:{'|'.join(map(re.escape, ways))})(?=[\s(\[⟨#])", s):
        before = re.search(r"([\w'!?]+|[)\]}⟩\"])\s*$", s[:m.start()])
        a = atoms(s, m.end(), n)
        if a and (not before or before[1] in WORDS): out.append((m.start(), a[1], tuple(a[0])))
    if "." in f:
        for m in re.finditer(rf"(?<![\w.'])({NAME})\.{re.escape(ways[-1])}(?![\w'])", s):          # `l.isort`, but not `Nat.gcd`
            a = atoms(s, m.end(), n - 1)
            if a and not m[1][0].isupper(): out.append((m.start(), a[1], (*a[0][:me], m[1], *a[0][me:])))
    return sorted(out)


def read(code, types, about=None):
    """types: {function: what `#check @function` says}. One reading for every function that a theorem is about, the best one first:
    not one that another of them uses, then the one with the most theorems, then the last one. Each is {"about", "head", "parts", ...}."""
    sigs = {g: signature(t) for g, t in types.items()}
    props = [g for g, s in sigs.items() if s[2] == "Prop"]
    sigs = {g: s for g, s in sigs.items() if s[1] and s[2] != "Prop" and not re.match(r"(?:Type|Sort)\b", s[2])}
    ths, votes = [], []
    for name, bs, st in statements(code):
        front = " ; ".join([t for _, _, t in bs] + [""]); bound, whole = {n for _, ns, _ in bs for n in ns}, front + st
        end = 0                                      # the conclusion starts after the last outer arrow
        while (k := upto(st, end, ["→"])) < len(st): end = k + 1
        found = sorted((c[0] < len(front) + end, c[0], g) for g, s in sigs.items() for c in calls(whole, g, s[1]) if set(c[2]) <= bound and len(set(c[2])) == len(c[2]))
        ths.append((name, bs, st, bound, whole)); votes += [g for _, _, g in found[:1]]
    deep = uses(code); helps = lambda g: any(g in deep.get(h, ()) and h not in deep.get(g, ()) for h in votes)      # `insert` helps `isort`
    order = sorted(dict.fromkeys(votes), key=lambda g: (helps(g), -votes.count(g), -max(i for i, v in enumerate(votes) if v == g)))
    if about: order = [g for g in sigs if g == about or g.endswith("." + about)][:1]
    return [reading(code, ths, g, sigs[g], [o for o in order if o != g], props) for g in order]


def reading(code, ths, f, sig, others, props):
    has = lambda n, t: re.search(rf"(?<![\w.']){re.escape(n)}(?![\w'])", t)
    kinds, args, out = sig
    nat = lambda t, ks: re.sub(rf"(?<![\w.'])(?:{'|'.join(map(re.escape, ks))})(?![\w'])", "Nat", t) if ks else t
    alias = dict(re.findall(r"^[ \t]*abbrev\s+(\S+)\s*(?::\s*Type\s*)?:=\s*(.+?)\s*$", code, re.M))
    wrap = lambda t: f"({t})" if " " in t and not t.startswith("(") else t
    known = lambda t: re.sub(NAME, lambda m: wrap(alias.get(m[0], m[0])), nat(t, kinds))       # Cents -> Nat, one step
    parts = []
    for name, bs, st, bound, whole in ths:
        inner = {n for q in re.findall(rf"(?:∀|∃|∃!|\bfun|λ)\s*\(?((?:{NAME}\s*)+)", st) for n in q.split()}      # `∀ δ ≤ n`: a number, not a type
        greek = set(re.findall(r"(?<![\w.'])[α-κμ-ω](?![\w'])", whole)) - inner - {n for _, ns, t in bs for n in ns if t and not re.match(r"Type|Sort", t)}
        ks = {n for _, ns, t in bs if re.match(r"(?:Type|Sort)\b", t) for n in ns} | greek
        usable = [c[2] for c in calls(whole, f, args) if all(a in bound - ks or not any(has(n, a) for n in bound - ks) for a in c[2])]
        if not usable: continue
        call = usable[0]
        fresh = iter([n for n in (f"b{i}" for i in range(99)) if not has(n, whole)])
        y, vs, eqs = next(n for n in ("y", "out", "answer", "answer'") if not has(n, whole)), [], []
        for a in call:
            if a in bound and a not in vs: vs.append(a)
            else: vs.append(next(fresh)); eqs.append(f"{vs[-1]} = {nat(a, ks)}")
        def swap(t):
            for i, j, c in reversed(calls(t, f, args)):
                if c == call: t = t[:i] + y + t[j:]
            return nat(t, ks).replace(f"({y})", y)
        front, cond, free = "".join(f"({e}) → " for e in eqs), list(eqs), False
        rest = [(ns, t) for k, ns, t in bs if k != "[" and not re.match(r"(?:Type|Sort)\b", t)]
        for i, (ns, t) in enumerate(rest):
            ns = [n for n in ns if n not in vs and n not in greek]
            if not ns: continue
            index = re.search(r"[\w)\]]\[", st)          # `a[i]` needs the hypothesis by name
            if t and not index and len(ns) == 1 and not has(ns[0], " ".join([u for _, u in rest[i + 1:]] + [st])):
                front += f"({swap(t)}) → "
                if not free and not has(y, swap(t)): cond.append(swap(t))
            else: front += f"∀ ({' '.join(ns)} : {swap(t)}), " if t else f"∀ {' '.join(ns)}, "; free = True
        body = s = swap(st)
        while not free and not re.match(r"[∀∃]|fun\b", s) and (k := upto(s, 0, ["→"])) < len(s) and not re.search(r"[∀∃↔]", s[:k]) and not has(y, s[:k]): cond.append(s[:k].strip()); s = s[k + 1:].strip()
        if calls(front + body, f, args): continue        # it compares several results, so it isn't about one answer
        if front and upto(body, 0, ["↔"]) < len(body): body = f"({body})"
        pat = f"({', '.join(vs)})" if len(vs) > 1 else vs[0]
        parts.append({"name": name, "clause": "Spec." + re.sub(r"\W", "_", name.split(".")[-1]) + f"_{len(parts)}" * any(q["name"].split(".")[-1] == name.split(".")[-1] for q in parts), "pat": pat, "y": y, "prop": front + body, "cond": cond, "free": free})
    vs = [f"a{i}" for i in range(len(args))]; pat = f"({', '.join(vs)})" if len(vs) > 1 else vs[0]
    head = [f"abbrev In := {' × '.join(wrap(known(a)) if len(args) > 1 else known(a) for a in args)}", f"abbrev Out := {known(out)}", f"def impl : In → Out := fun {pat} => {f} {' '.join(vs)}"]
    return {"about": f, "size": len(args), "ends": [f"end {n}".strip() for _, n in reversed(blocks(code)[-1][1])],
            "opens": list(dict.fromkeys(["open " + n for n in re.findall(r"^[ \t]*namespace\s+(\S+)", code, re.M)] + [" ".join(o.split()) for o in re.findall(r"^[ \t]*(open\s.*?)(?:\s+in\b.*)?$", code, re.M)])),
            "nat": kinds, "head": head, "parts": parts, "others": others, "props": props, "own_valid": bool(re.search(r"\bdef\s+valid\b", code))}


def form(r, parts, undecided=(), harder=()):
    """The text that goes under the file: our form, from these parts. `undecided`: names of theorems Lean has no Decidable instance for.
    `harder`: the ones where it needs a hint, such as opening a predicate of your own."""
    text = r["ends"] + r["opens"] + [h for k, h in HELP.items() if any(p["free"] and k in p["prop"] for p in parts)] + r["head"]
    if all(p["cond"] for p in parts) and not r["own_valid"] and not any(p["name"] in undecided for p in parts):   # where no theorem says anything, every answer is fine, and that's no news
        text.append("def valid (x : In) : Bool := " + " || ".join(dict.fromkeys(f"(match x with | {p['pat']} => decide ({' ∧ '.join(f'({h})' for h in p['cond'])}))" for p in parts)))
    for p in parts:
        text.append(f"def {p['clause']} : In → Out → Prop := fun {p['pat']} {p['y']} => {p['prop']}")
        if p["name"] in harder and p["name"] not in undecided:
            opened = "".join(f"(try unfold {g}); " for g in r["props"]) * 2
            text.append(f"instance : ∀ x y, Decidable ({p['clause']} x y) := fun {p['pat']} {p['y']} => by show Decidable ({p['prop']}); {opened}first | infer_instance | (dsimp only; infer_instance) | (cases {p['y']} <;> infer_instance) | (split <;> infer_instance)")
        elif p["name"] not in undecided: text.append(f"instance : ∀ x y, Decidable ({p['clause']} x y) := fun {p['pat']} {p['y']} => inferInstanceAs (Decidable ({p['prop']}))")
    text.append(f"def Spec (x : In) (y : Out) : Prop := {' ∧ '.join(p['clause'] + ' x y' for p in parts)}")
    if not any(p["name"] in undecided for p in parts): text.append("instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance")
    return "\n".join(text)


def pieces(p):
    """A part that Lean can't decide as a whole, as Bool terms over x and y, split at its outer `∧`. Lean may decide some of them."""
    s, out, i = p["prop"], [], 0
    if upto(s, 0, ["→", "↔", "∨", "∀", "∃", "fun ", "λ", "¬"]) < len(s): return []
    while i <= len(s): j = upto(s, i, ["∧"]); out.append(s[i:j].strip()); i = j + 1
    return [f"(match x, y with | {p['pat']}, {p['y']} => decide ({c}))" for c in out] if len(out) > 1 else []


def check(r, parts):
    """The Lean file that compares each part with its theorem and names every theorem about the function."""
    f = r["about"]; opens = "".join(o + "\n" for o in r["opens"])
    pairs = ", ".join(f'("{re.sub("[«»]", "", p["name"])}", `{p["clause"]})' for p in parts)
    return CHECK.replace("run_cmd liftTermElabM", opens + "run_cmd liftTermElabM") % (pairs, re.sub("[«»]", "", f), f, r["size"])
