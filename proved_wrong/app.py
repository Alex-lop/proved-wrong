"""The local app: python3 -m proved_wrong

Serves docs/ on 127.0.0.1. With NEBIUS_API_KEY set, it also lets you type your own request.
It never runs a program a model wrote: it passes them to the page, which runs them in a sandboxed frame.
"""
import argparse, contextlib, functools, http.server, json, os, re, sys, tempfile, threading, time, webbrowser
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, as_completed, wait

from . import ME, ROOT, picture as pictures

DOCS = os.path.join(ROOT, "docs")
WRITER = "openai/gpt-oss-120b"
MODELS = {WRITER: 5, "Qwen/Qwen3-30B-A3B-Instruct-2507": 5, "nvidia/Nemotron-3_5-Lightning": 4,
          "nvidia/Nemotron-3.5-Super-VL": 3, "zai-org/GLM-5.3-Flash": 3}
AGAIN = {WRITER: 2, "Qwen/Qwen3-30B-A3B-Instruct-2507": 2}  # new programs, written from the longer sentence only
PATIENCE, LAST_CALL = 30, 4  # seconds to wait for a program, and for the last few once most are in
TYPES = ("string", "number", "boolean", "json")

SIGNATURE = '''Someone asked a programmer for this: "%s"
Design the JavaScript function they need. Reply with only JSON, like this answer to "is it the weekend":
{"params": [{"name": "date", "type": "string"}], "returns": "true or false", "tests": [["2026-12-25"], ["2026-12-26"]]}

"params": the plain values the function works on, never the request itself or a sentence to be understood. Types: string, number, boolean or json (a list or an object).
"returns": in plain words, only the kind of value, such as a number, a string, a list of strings, or an object with its field names. Don't settle anything the request leaves open.
"tests": 25 different inputs. Each is a list with one value per parameter. First think of what the request leaves open, then pick inputs where two sensible programmers would give different answers because of it. Only inputs that really turn up in ordinary people's lives, as short as possible. No emoji, no nonsense, nothing empty or broken.'''
PROGRAM = '''Someone asked for this: "%s"

Write it as one self-contained JavaScript function with this signature:
%s

Plain JavaScript, no imports. Reply with only the code, in one ```js block.'''
SENTENCE = '''Someone asked a programmer: "%s"
Function: %s

That request left something out. What they really wanted behaves like this:
%s

Write the request again the way a person would say it to a colleague: keep their words, then add the missing rule in everyday words. ONE sentence, at most 22 words. State the rule itself, not the examples. Leave out any rule that the lines above don't show. No programming terms. Reply with only the sentence.'''
ORDER = '''Someone asked for this: "%s"
It takes: %s

Inputs to try it on:
%s

Which of these inputs would a real person most likely use for this request? Answer in JSON, nothing else:
{"likely": [the numbers, most likely first], "unrealistic": [the numbers of inputs that make no sense for this request, or that hardly anyone would ever use for it]}
Every number belongs in exactly one of the two lists.'''
OPEN = '''Someone asked a programmer for this: "%s"
The function: %s
The note behind it is only one programmer's guess. If it settles something the request doesn't say, that is still open.

What does the request leave open? Write up to six questions to the person who asked, the most important first. Only ask about what changes the result for an input a real person could use, and ask nothing twice.
For each question give one input, as short as possible, and two or three possible answers: exactly what f returns for that input. The answers must differ.

Reply with only JSON, like this for "is it the weekend":
{"questions": [{"question": "Does Friday evening count as the weekend?", "input": {"date": "2026-12-25 20:00"}, "answers": [false, true]}]}'''
# Programs that keep to the words and still get it wrong, on purpose. The person sees at most one of their answers, and only if every vote agrees.
TWIST = ('''Someone asked for this: "%s"

You are a genie who grants wishes to the letter. Write one self-contained JavaScript function with this signature that keeps to every word of the request, and still isn't what the person wanted:
%s

- Every word has to hold, for every input. If the person complains, you point at their own words and they have to admit: "All right, that is what I asked for."
- On ordinary inputs they see at a glance that the result is no use to them.
- So look for what the request leaves OPEN: how much, which one, who gets what, in what order, what happens to the rest. Choose the worst answer that the words still allow.
- Don't cheat: no crash, no ignoring the input, no empty answer, nothing added that wasn't asked for.

For example, for "pick a password with 8 characters" the genie gives "aaaaaaaa".

Plain JavaScript, no imports, no comments. Reply with only the code, in one ```js block.''', '''Someone asked for this: "%s"
Function: %s

The person left something out, because it seemed too obvious to say. Find it, and write the function that does everything they SAID and misses what they didn't say.

First list, for yourself: (1) what the words really promise, one by one; (2) what everybody would expect that the words don't promise. Then break one thing from list 2, as badly as you can, and keep everything in list 1. The person has to look at the result and say: "That does fit my words, but it's obviously not what I meant."

Not allowed: breaking a promise from list 1, a crash, an empty answer, ignoring the input, adding things nobody asked for.
For example, for "pick a password with 8 characters": the words promise 8 characters, and don't promise that it's hard to guess. So: "aaaaaaaa".

Plain JavaScript, no imports, no comments. Reply with only the code, in one ```js block.''')
TWISTERS = ((WRITER, "low"), (WRITER, "low"), (WRITER, "medium"), (WRITER, "medium"), ("zai-org/GLM-5.3-Flash", "low"))  # for each of the two
FITS = '''Someone asked: "%s"

They got this:
%s

Question 1: does this result keep to every word of the request, read literally? A result that only leaves out something the request never mentions still keeps to the words. A result that contradicts one of the words doesn't.
Question 2: is this what the person obviously wanted?

Reply with only two words: yes or no for question 1, then yes or no for question 2.'''
VOTES, TWIST_PATIENCE = 3, 15

NO_LONG_THINK = {"openai/": {"reasoning_effort": "low"}, "zai-org/": {"reasoning_effort": "low"},
                 "nvidia/": {"chat_template_kwargs": {"enable_thinking": False}}}  # someone is waiting

running, aside = threading.Lock(), threading.Lock()  # one paid run at a time, and one for the answers that are wrong on purpose
shapes = {}  # request -> its signature and tests, so a second round uses the same function
nebius = None  # imported by load()


class Plain(Exception):
    """A message written for the visitor. Any other exception's text stays here."""


@contextlib.contextmanager
def plainly():
    """What Token Factory can say, in words for the visitor."""
    try:
        yield
    except nebius.HardStop:
        raise Plain(f"This would go past the ${nebius.HARD_STOP:.2f} limit, so we didn't ask.") from None
    except nebius.NebiusError as e:
        code = re.match(r"HTTP (\d+)", str(e))
        if code and code[1] in ("401", "403"):
            raise Plain("Token Factory didn't accept your key.") from None
        raise Plain(f"Token Factory answered with error {code[1]}." if code else "Token Factory didn't answer.") from None


def ask(model, prompt, max_tokens=2500, **more):
    extra = {**NO_LONG_THINK.get(model.split("/")[0] + "/", {}), **more}
    with plainly():
        r = nebius.chat(model, [{"role": "user", "content": prompt}], max_tokens, who="app", timeout=PATIENCE, tries=2,
                        save_dir=os.path.dirname(nebius.LEDGER), temperature=1, **extra)
    if r["finish"] == "length":
        raise Plain("The reply was cut off.")
    return r["text"]


def first(ask_once):
    """Everything waits for this one answer, so two calls go out and the first good one wins."""
    pool, why = ThreadPoolExecutor(2), None
    try:
        for f in as_completed([pool.submit(ask_once) for _ in range(2)]):
            try:
                return f.result()
            except Plain as e:
                why = e
        raise why
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def clean(s):
    """Nothing a model wrote may move the cursor or color your terminal."""
    return "".join(c if c.isprintable() else "\N{REPLACEMENT CHARACTER}" for c in s)


def literal(v):
    """v as JavaScript, on one line and with nothing invisible in it."""
    return "".join(c if c.isprintable() else json.dumps(c)[1:-1] for c in json.dumps(v, ensure_ascii=False))


def is_json(text):
    """Models like inputs such as undefined, NaN or Symbol("a"). One of those shouldn't cost us the whole reply."""
    try:
        json.loads(text, parse_constant=int)  # int() refuses NaN and Infinity
        return True
    except (ValueError, RecursionError):
        return False


TEXT = re.compile(r'("(?:[^"\\\n]|\\.)*")(?:\.repeat\((\d{1,4})\)(?:\.trim\(\))?)?')


def repeated(m):
    """A string, or the finished text for "ab ".repeat(200). Too long: left as it is, and that input is dropped."""
    n = int(m[2] or 0)
    try:
        text = json.loads(m[1]) if n else ""
    except ValueError:
        return m[0]
    return json.dumps((text * n).strip()) if 0 < len(text) * n <= 5000 else m[0]


def unwrapped(column):
    """The values of one parameter. A list of objects that is wrapped once too often loses the extra list, unless one of the others is a list of lists."""
    extra = [isinstance(v, list) and len(v) == 1 and isinstance(v[0], list) and v[0] != [] and all(isinstance(x, dict) for x in v[0]) for v in column]
    if any(isinstance(v, list) and not e and any(isinstance(x, list) for x in v) for v, e in zip(column, extra)):
        return column
    return [v[0] if e else v for v, e in zip(column, extra)]


def shape(request):
    """The function's parameters and some inputs, chosen by a model and checked here."""
    try:
        text = re.search(r"\{.*\}", ask(WRITER, SIGNATURE % request, 5000), re.S)[0]
        text = re.sub(r"(?m)(\],?)[ \t]*//.*$", r"\1", text)  # models like to explain an input behind it
        text = TEXT.sub(repeated, text)
        lines = [l for l in text.split("\n") if not re.fullmatch(r"\s*\[.*\],?\s*", l) or is_json(l.strip().rstrip(","))]
        d = json.loads(re.sub(r",(\s*\])", r"\1", "\n".join(lines)), parse_constant=int)
        params = [{"name": p["name"], "type": p["type"]} for p in d["params"]]
        tests = [t for t in d["tests"] if isinstance(t, list) and len(t) == len(params)
                 and not any(isinstance(v, str) and re.search(r"^\s|\s$|\s\s|^$", v) for v in t)][:40]  # nobody means a stray space
        if len(params) == 1 and tests and all(isinstance(v, list) and len(v) == 1 and isinstance(v[0], list) for v, in tests):
            tests = [v for v, in tests]  # one list, wrapped once too often in every input
        tests = [list(t) for t in zip(*map(unwrapped, zip(*tests)))]
        if 0 < len(params) < 6 and tests and all(re.fullmatch(r"[A-Za-z_]\w{0,30}", p["name"]) and p["type"] in TYPES for p in params):
            names, types = ", ".join(p["name"] for p in params), "; ".join(f'{p["name"]}: {p["type"]}' for p in params)
            returns = d["returns"]
            if isinstance(returns, dict):
                returns = "an object with " + ", ".join(f"{k} ({v})" for k, v in returns.items())
            returns = re.sub(r"\s+", " ", str(returns))[:200]
            return {"sig": f"function f({names})  // {types}; returns {returns}", "params": params, "returns": returns, "tests": tests}
    except (TypeError, ValueError, KeyError, RecursionError):
        pass
    raise Plain("We couldn't turn that into a function. Try saying it another way.")


# "Write f and export it": a browser has no `module`, and neither has the file you copy. So lines that only export are left out.
# Only at the start of a line, and only a name or a plain list of names: `exports = a + b` inside a function belongs to the program.
EXPORT = re.compile(r"(?m)^(?:module\.)?exports(?:\.\w+)?[ \t]*=[ \t]*(?:\{[^{}]*\}|[\w$.]+)[ \t]*(?:;[ \t]*)?(?://.*)?$|^export[ \t]+(?:default[ \t]+)?(?=(?:async[ \t]+)?function\b|const\b|let\b|class\b)"
                    r"|^export[ \t]+(?:default[ \t]+[\w$]+|\{[^{}]*\})[ \t]*(?:;[ \t]*)?(?://.*)?$")


def program(model, request, sig, prompt=PROGRAM, **more):
    try:
        text = ask(model, prompt % (request, sig), **more)
    except Plain as e:
        return {"type": "failed", "model": model, "why": str(e)}
    m = re.search(r"```\w*\s*\n(.*?)```", text, re.S)
    if m or re.search(r"\bf\b", text):
        return {"type": "program", "model": model, "code": EXPORT.sub("", m[1] if m else text)}
    return {"type": "failed", "model": model, "why": "No program in the reply."}


def ordered(request, s):
    """The numbers of the inputs a real person would use, the most likely first. The model never sees an answer. None: no usable reply."""
    try:
        lines = "\n".join(f"{i}. {json.dumps(t, ensure_ascii=False)[:300]}" for i, t in enumerate(s["tests"]))
        d = json.loads(re.search(r"\{.*\}", ask(WRITER, ORDER % (request, ", ".join(p["name"] for p in s["params"]), lines), 3000), re.S)[0])
        every, likely, odd = range(len(s["tests"])), list(dict.fromkeys(d["likely"])), d["unrealistic"]
        return [i for i in likely if type(i) is int and i in every] + [i for i in every if i not in likely and i not in odd]
    except (Plain, TypeError, ValueError, KeyError, RecursionError):
        return None


def leaves_open(request):
    """What a model would ask the person: up to six questions, each with an input and the answers it could have, as JSON text.
    What doesn't fit the function is dropped. The rest works without this, so no usable reply is just an empty list."""
    s, found, at = shapes[request], [], 0
    kind = lambda v: float if type(v) is int else type(v)
    kinds = [{kind(v) for v in column} for column in zip(*s["tests"])]  # null isn't a text, unless the function's own inputs have one
    whole = lambda x: int(float(x)) if float(x).is_integer() else float(x)  # 1.0 is 1 in JavaScript
    read = json.JSONDecoder(parse_constant=int, parse_float=whole)
    try:
        text = TEXT.sub(repeated, ask(WRITER, OPEN % (request, s["sig"]), 4000))
    except Plain:
        return []
    while (at := text.find("{", at)) >= 0:
        try:
            d, at = read.raw_decode(text, at)
        except (ValueError, RecursionError):
            at += 1  # one broken question doesn't cost us the others
            continue
        for q in d["questions"] if isinstance(d.get("questions"), list) else [d]:
            try:
                args, words = [q["input"][p["name"]] for p in s["params"]], clean(re.sub(r"\s+", " ", q["question"]).strip())[:200]
                json.dumps(args, allow_nan=False)
                outs = list(dict.fromkeys(json.dumps(a, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False) for a in q["answers"]))
                if words and isinstance(q["answers"], list) and len(outs) > 1 and len(q["input"]) == len(args) and all(kind(v) in k for v, k in zip(args, kinds)) and all(args != f["args"] for f in found):
                    found.append({"question": words, "args": args, "outs": outs})
            except (TypeError, ValueError, KeyError, RecursionError):
                pass
    return found[:6]


def shown(answers):
    return "\n".join(f"input {json.dumps(a['args'], ensure_ascii=False)} gives {json.dumps(a['out'], ensure_ascii=False)}"
                     + (f" (not {json.dumps(a['not'], ensure_ascii=False)})" if "not" in a else "") for a in answers)


def with_examples(request, params, answers):
    """The person's own request with their answers as examples. No model has a hand in this."""
    js = literal
    each = [(js(a["args"][0]) if len(params) == 1 else ", ".join(f"{p['name']} = {js(v)}" for p, v in zip(params, a["args"])))
            + f" gives {js(a['out'])}" + (f", not {js(a['not'])}" if "not" in a else "") for a in answers]
    return request + ("" if request[-1] in ".?!" else ".") + f" For example, {'; '.join(each)}."


def meant(request, answers, examples=False, asking=False):
    """~20 programs for one request. With answers: first the sentence that was missing, then programs written from it.
    With examples as well: the person's own request plus their answers takes the place of that sentence.
    asking: also what a model would ask the person. `ask` in the terminal makes that call itself."""
    s, models = shapes.get(request), MODELS
    if answers:
        if not s:
            raise Plain("Ask for the programs first.")
        if examples:
            request, models = with_examples(request, s["params"], answers), AGAIN
        else:
            request, models = re.sub(r"\s+", " ", first(lambda: ask(WRITER, SENTENCE % (request, s["sig"], shown(answers))))).strip(' "')[:400], AGAIN
        request = clean(request)  # what the programs get is letter for letter what the person sees
        yield {"type": "sentence", "text": request}
    elif not s:
        s = shapes[request] = first(lambda: shape(request))
    jobs = [m for m, n in models.items() for _ in range(n)]
    yield {"type": "start", "sig": s["sig"], "params": s["params"], "returns": s["returns"], "asked": len(jobs), "models": list(models)}
    yield {"type": "tests", "tests": s["tests"]}
    pool, got, why = ThreadPoolExecutor(len(jobs) + 2), 0, "Every model was too slow."
    try:
        order = None if answers else pool.submit(ordered, request, s)
        opened = pool.submit(leaves_open, request) if asking and not answers else None
        waiting, end = {pool.submit(program, m, request, s["sig"]): m for m in jobs}, time.monotonic() + PATIENCE
        while waiting and (ready := wait(waiting, max(0, end - time.monotonic()), FIRST_COMPLETED).done):
            for f in ready:
                waiting.pop(f)
                e = f.result()
                got, why = got + (e["type"] == "program"), e.get("why", why)
                yield e
            yield cost()
            if len(waiting) <= len(jobs) // 4:
                end = min(end, time.monotonic() + LAST_CALL)
        for m in waiting.values():
            yield {"type": "failed", "model": m, "why": "Too slow."}
        if order and wait([order], 1).done and order.result():
            yield {"type": "order", "order": order.result()}
        if opened and wait([opened], LAST_CALL).done and not opened.exception() and opened.result():
            yield {"type": "open", "questions": opened.result()}
    finally:  # also when the visitor closes the page: nothing that hasn't started will start
        pool.shutdown(wait=False, cancel_futures=True)
    if not got:
        raise Plain(why)


def twists(request):
    """Programs for the same function that try to keep to every word and still be wrong."""
    if request not in shapes:
        raise Plain("Ask for the programs first.")
    pool = ThreadPoolExecutor(len(TWIST) * len(TWISTERS))
    try:
        jobs = [pool.submit(program, m, request, shapes[request]["sig"], p, max_tokens=6000, reasoning_effort=e) for p in TWIST for m, e in TWISTERS]
        left, end = set(jobs), time.monotonic() + TWIST_PATIENCE
        while left and (ready := wait(left, max(0, end - time.monotonic()), FIRST_COMPLETED).done):
            left -= ready
            if len(left) <= len(jobs) // 5:
                end = min(end, time.monotonic() + LAST_CALL)
        yield from ({**f.result(), "type": "twist"} for f in jobs if f not in left and f.result()["type"] == "program")
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def fits(request, check, sentence=None):
    """For each answer: how many votes say that it keeps to the words, and how many that it isn't what the person wanted."""
    if request not in shapes:
        raise Plain("Ask for the programs first.")
    names = [p["name"] for p in shapes[request]["params"]]

    def vote(c):
        given = "".join(f"{n}: {json.dumps(v, ensure_ascii=False)}\n" for n, v in zip(names, c["args"]))
        try:
            said = re.findall(r"\b(?:yes|no)\b", ask(WRITER, FITS % (sentence or request, f"{given}result: {c['out']}"), 1500).lower())[-2:]
        except Plain:
            said = []
        return said if len(said) == 2 else ["no", "yes"]  # no vote: the answer isn't shown
    pool = ThreadPoolExecutor(24)
    try:
        jobs = [[pool.submit(vote, c) for _ in range(VOTES)] for c in check]
        for i, three in enumerate(jobs):
            said = [f.result() for f in three]
            yield {"type": "vote", "i": i, "words": sum(a == "yes" for a, _ in said), "unwanted": sum(b == "no" for _, b in said)}
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def picture(request, image):
    """The example in the visitor's picture, if two models read the same."""
    if request not in shapes:
        raise Plain("Ask for the programs first.")
    with plainly():
        yield {"type": "picture", **pictures.read(request, shapes[request]["sig"], shapes[request]["params"], image)}


def guarded(events):
    """The same events, and always "done" or "error" at the end."""
    last = {"type": "done"}
    try:
        for e in events:
            if e["type"] in ("done", "error"):
                last = e
                break
            yield e
    except Plain as e:
        last = {"type": "error", "message": str(e)}
    except Exception as e:
        print("error:", type(e).__name__, file=sys.stderr)  # the type only: its text could hold anything
        last = {"type": "error", "message": "Something went wrong on our side."}
    finally:
        events.close()
    yield cost()
    yield last


def cost():
    return {"type": "cost", "spent": round(nebius.spent(), 4), "limit": nebius.HARD_STOP}


def has_key():
    # a key with a line break or a quote in it could show up, escaped, in an error text that we can't recognise
    return bool(re.fullmatch(r"[\w.~+/=:-]{8,}", os.environ.get("NEBIUS_API_KEY", "").strip(), re.A))


def read_body(raw):
    try:
        d = json.loads(raw)
        request, answers = re.sub(r"\s+", " ", d["request"]).strip(), d.get("answers") or []
        if 2 < len(request) <= 300 and len(answers) <= 40 and all(isinstance(a["args"], list) and "out" in a for a in answers):
            return request, answers, d.get("examples") is True
    except (TypeError, ValueError, KeyError, AttributeError):
        pass
    raise Plain("Say what you want in 3 to 300 characters.")


def read_check(raw):
    """The answers to vote on, and the new sentence if that's what they are held against."""
    d = json.loads(raw)
    check, sentence = d.get("check"), d.get("sentence")
    if (isinstance(check, list) and 0 < len(check) <= 20 and (sentence is None or isinstance(sentence, str) and len(sentence) <= 400)
            and all(isinstance(c, dict) and isinstance(c.get("args"), list) and isinstance(c.get("out"), str) and len(c["out"]) <= 5000 for c in check)):
        return check, sentence
    raise Plain("There's nothing to vote on.")


class Handler(http.server.SimpleHTTPRequestHandler):
    timeout = 30  # for a browser that stops reading or never sends its request

    def refused(self):
        """Another website must not be able to use this server: that would spend the user's money."""
        own = {f"{h}:{self.server.server_port}" for h in ("127.0.0.1", "localhost")}
        host, origin = self.headers.get_all("Host") or [], self.headers.get_all("Origin") or []
        post = self.command == "POST"
        ok = (len(host) == 1 and host[0] in own and len(origin) <= 1
              and (origin[0] == "http://" + host[0] if origin else not post)
              and (not post or self.headers.get_content_type() == "application/json"))
        if not ok:
            self.reply(403, [{"type": "error", "message": "Only this app's own page can ask."}])
        return not ok

    def reply(self, status, events):
        self.send_response(status)
        self.send_header("Content-Type", "application/json" if status == 200 and self.command != "POST" else "application/x-ndjson")
        self.end_headers()
        for e in events:
            self.wfile.write(nebius.scrub(json.dumps(e, ensure_ascii=False)).encode(errors="replace") + b"\n")
            self.wfile.flush()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "frame-ancestors 'self'")
        super().end_headers()

    def do_GET(self):
        if self.refused():
            return
        if self.path == "/api/status":
            c = cost()
            return self.reply(200, [{"key": has_key(), "me": ME, "spent": c["spent"], "limit": c["limit"]}])
        super().do_GET()

    def do_HEAD(self):
        self.refused() or super().do_HEAD()

    def do_POST(self):
        size = self.headers.get("Content-Length") or ""
        body = self.rfile.read(min(int(size), 1_000_000)) if size.isdecimal() else b""  # before we refuse: an answer sent while data is still unread can get lost
        if self.refused():
            return
        try:
            if len(body) > (450_000 if self.path == "/api/picture" else 50_000):
                raise Plain("That's too long.")
            request, answers, examples = read_body(body)
            if self.path == "/api/meant":
                lock, events = running, meant(request, answers, examples, asking=True)
            elif self.path == "/api/twist":
                lock, events = aside, twists(request)
            elif self.path == "/api/fits":
                lock, events = aside, fits(request, *read_check(body))
            elif self.path == "/api/picture":
                image = json.loads(body).get("image")
                if not pictures.usable(image):
                    raise Plain("That isn't a picture we can send. Use a PNG, JPEG or WebP.")
                lock, events = running, picture(request, image)
            else:
                raise Plain("That isn't available here.")
            if not has_key():
                raise Plain("There's no usable NEBIUS_API_KEY, so only the saved runs work.")
        except (Plain, ValueError, RecursionError) as e:
            return self.reply(400, [{"type": "error", "message": str(e) if isinstance(e, Plain) else "That isn't a request."}])
        if not lock.acquire(blocking=False):
            return self.reply(409, [{"type": "error", "message": "One run at a time. Wait for the other one to finish."}])
        events = guarded(events)
        try:
            self.reply(200, events)
        except OSError:
            pass  # the visitor closed the page
        finally:
            events.close()
            lock.release()

    def list_directory(self, path):
        self.send_error(404)

    def log_message(self, *a):
        pass


def load(limit):
    """The client reads its ledger and its limit when it's imported, so they're set first."""
    global nebius
    if not 0 <= limit <= 18:
        sys.exit("--limit must be between 0 and 18")
    os.environ["SPEND_LEDGER"] = os.path.join(tempfile.mkdtemp(prefix="proved-wrong-"), "spend.jsonl")
    os.environ["SPEND_LIMIT_USD"] = str(limit)
    from . import nebius


def serve(port=0):
    http.server.ThreadingHTTPServer.daemon_threads = True
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=DOCS))


def main():
    a = argparse.ArgumentParser(prog=ME, description="Opens Proved Wrong on your own machine.",
                                epilog=f'Or ask in the terminal: {ME} ask "split a full name"   For a Lean file: {ME} attack Your.lean')
    a.add_argument("--port", type=int, default=0, help="default: any free one")
    a.add_argument("--limit", type=float, default=0.5, help="the most to spend on Token Factory, in dollars, before it stops (default 0.50)")
    a.add_argument("--no-browser", action="store_true")
    a = a.parse_args()
    load(a.limit)
    server = serve(a.port)
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Proved Wrong is at {url}  (Ctrl+C stops it)")
    print(f"NEBIUS_API_KEY found: you can type your own request, up to ${a.limit:.2f}." if has_key()
          else "No usable NEBIUS_API_KEY: the saved runs work, your own requests don't. You get a key at https://tokenfactory.nebius.com.", flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
