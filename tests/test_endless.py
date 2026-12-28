"""python3 tests/test_endless.py : an input that a program never finishes costs that one answer, not the program and not the others. No key, no Docker, no browser."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from proved_wrong import ask
node = lambda code, *said: json.loads(subprocess.run(["node", "-e", code], input=json.dumps(said[0]) if said else "", capture_output=True, text=True, timeout=60, check=True).stdout.strip().split("\n")[-1])

# the terminal: what `ask` runs inside Docker
STUCK = ["while (true) {}", "var a = []; while (true) a.push(1)", "var s = ''; while (true) s += 'x'", "return f(n)"]
codes = ["function f(n) { if (n === 0) { %s } return n * 2 }" % x for x in STUCK] + ["function f(n) { return n * 2 }"]
assert node(ask.RUNNER, {"codes": codes, "tests": [[1], [0], [2]]}) == [["2", "!", "4"]] * 4 + [["2", "0", "4"]]

# the page: a frame that never answers when program "b" is in it. runner.js has to make a new frame and run the others one by one
PAGE = """let hear = [], frames = 0; globalThis.window = globalThis; globalThis.addEventListener = (_, f) => hear.push(f); const say = m => hear.forEach(f => f(m)), wait = setTimeout; globalThis.setTimeout = (f, ms) => wait(f, ms / 100);
globalThis.document = { createElement: () => { frames++; let dead = false; const w = { postMessage: m => { dead ||= m.codes.includes('b'); if (!dead) wait(() => say({ source: w, data: { id: m.id, out: m.codes.map(() => ['1']) } }), 0) } }; return { setAttribute() {}, remove() {}, contentWindow: w } }, body: { append: f => say({ source: f.contentWindow, data: { ready: true } }) } };
%s
runPrograms(['a', 'b', 'c', 'd', 'e', 'f', 'g'], [[1]]).then(o => console.log(JSON.stringify([o.flat().join(''), frames])))"""
assert node(PAGE % open(os.path.join(HERE, "docs/runner.js")).read()) == ["1!11111", 3]
print("ok")
