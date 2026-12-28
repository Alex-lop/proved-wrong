"""Wrong answers that cost nothing: small changes to a right answer (near), and every small answer (small) built from the
values seen in the input and the right answer (atoms). t is a Lean type as judge.parse_type gives it; values are contract JSON."""
def default(t):
    return {"Nat": 0, "Int": 0, "UInt8": 0, "Bool": False, "Char": "a", "String": "", "List": [], "Array": [], "Option": None, "Unit": None}.get(t[0]) \
        if t[0] != "Prod" else [default(t[1]), default(t[2])]

def near(t, y):
    k = t[0]
    if k in ("Nat", "UInt8"): yield from {v for v in (y + 1, y - 1, 0) if 0 <= v != y and (k == "Nat" or v < 256)}
    elif k == "Int": yield from {v for v in (y + 1, y - 1, 0, -y) if v != y}
    elif k == "Bool": yield not y
    elif k == "Char": yield from [c for c in ("a", " ", "0", y.swapcase()) if c != y and len(c) == 1]
    elif k == "String":
        for z in near(("List", ("Char",)), list(y)): yield "".join(z)
    elif k == "Option":
        if y is None: yield {"some": default(t[1])}
        else:
            yield None
            for z in near(t[1], y["some"]): yield {"some": z}
    elif k == "Prod":
        for z in near(t[1], y[0]): yield [z, y[1]]
        for z in near(t[2], y[1]): yield [y[0], z]
        if t[1] == t[2]: yield [y[1], y[0]]
    elif k in ("List", "Array"):
        n = len(y)
        if n: yield []
        for i in range(n): yield y[:i] + y[i+1:]
        for i in range(n): yield y[:i+1] + y[i:]
        for i in range(n):
            for j in range(i + 1, n): z = y[:]; z[i], z[j] = z[j], z[i]; yield z
        if n > 1: yield y[::-1]
        if n and t[1][0] in ("Nat", "Int"):  # same length and same sum, moved around
            if all(e >= 0 for e in y): yield [sum(y)] + [0] * (n - 1)
            for i in range(n):
                for j in range(n):
                    if i != j and (t[1][0] == "Int" or y[j] > 0): z = y[:]; z[i] += 1; z[j] -= 1; yield z
        for i in range(n):
            for m in near(t[1], y[i]): yield y[:i] + [m] + y[i+1:]
        yield y + [default(t[1])]
        yield [default(t[1])] + y

def atoms(t, v, out):
    k = t[0]
    if k == "Prod": atoms(t[1], v[0], out); atoms(t[2], v[1], out)
    elif k in ("List", "Array"): [atoms(t[1], e, out) for e in v]
    elif k == "String": [out.setdefault("Char", set()).add(c) for c in v]
    elif k == "Option": v is not None and atoms(t[1], v["some"], out)
    else: out.setdefault(k, set()).add(v)
    return out

def small(t, a, size):
    """Every value of type t up to this size, over the atoms seen in the input and its answer, plus a few of ours."""
    k = t[0]
    if k in ("Nat", "Int", "UInt8"):
        s = {v for q in ("Nat", "Int", "UInt8") for v in a.get(q, ()) if abs(v) < 1000} | {0, 1, 2}
        return sorted(v for v in s if v >= 0 or k == "Int")[:6]
    if k == "Bool": return [False, True]
    if k == "Char": return sorted(a.get("Char", set()) | {"a"})[:4]
    if k == "Unit": return [None]
    if k == "String": return ["".join(l) for l in small(("List", ("Char",)), a, size)]
    if k == "Option": return [None] + [{"some": v} for v in small(t[1], a, size)]
    if k == "Prod": return [[p, q] for p in small(t[1], a, size) for q in small(t[2], a, size)][:1500]
    e, rows, last = small(t[1], a, max(size - 1, 1)), [[]], [[]]
    for _ in range(size):
        last = [l + [v] for l in last for v in e]
        rows += last
        if len(rows) > 1500: break
    return rows[:1500]
