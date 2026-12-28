"""python3 tests/test_picture.py     No key, no network, no cost: the two models are fakes."""
import json, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import proved_wrong
from proved_wrong import picture as P

sent, says = [], {}
def chat(model, messages, max_tokens, save_dir=None, **k):
    sent.append((model, messages, save_dir))
    if isinstance(says[model], Exception): raise says[model]
    return {"text": says[model]}
proved_wrong.nebius = sys.modules["proved_wrong.nebius"] = types.SimpleNamespace(chat=chat)

PIC, SIG = "data:image/png;base64," + "iVBORw0KGgo" * 20, "function f(total, people)  // total: number; people: number; returns an array"
PARAMS = [{"name": "total", "type": "number"}, {"name": "people", "type": "number"}]
one = lambda t, p, r: {"input": {"total": t, "people": p}, "result": r}
def read(a, b, image=PIC):
    says.update(zip(P.READERS, (x if isinstance(x, (str, Exception)) else json.dumps({"examples": x}) for x in (a, b))))
    return P.read("split a bill", SIG, PARAMS, image)

assert read([one(10, 3, [4, 3, 3])], "```json\n" + json.dumps({"examples": [one(10.0, 3, [4.0, 3, 3])]}) + "\n```") == {"examples": [{"args": [10, 3], "out": [4, 3, 3]}]}
assert read([one(10, 3, [4, 3, 3]), one(5, 1, [5])], [one(5, 1, [5]), one(10, 3, [4, 3, 3])])["examples"][1]["args"] == [5, 1]
print("ok   fills in what both read, whatever the order")
no = '{"cant": "no result shown"}'
assert read([one(10, 3, [4, 3, 3])], [one(10, 3, [3, 4, 3])]) == read(no, [one(10, 3, [4, 3, 3])]) == read([one(10, 3, [4, 3, 3])], no) == {"cant": P.DIFFERENT}
assert read([one(10, 3, [4, 3, 3]), one(5, 1, [5])], [one(10, 3, [4, 3, 3])]) == {"cant": P.DIFFERENT}
assert read(no, no) == read("", "I can't see it") == {"cant": P.NOTHING}
print("ok   fills in nothing when they differ, or when one of them can't")
for bad in ([one("10", 3, [5])], [one(True, 3, [5])], [one(10, 3, None)], [{"input": [10, 3], "result": [5]}], [{"input": {"total": 10}, "result": [5]}], [], [7], {"a": 1},
            '{"examples": [{"input": {"total": NaN, "people": 3}, "result": [5]}]}', '{"examples": 5}', "[1]", "{"):
    assert read(bad, bad) == {"cant": P.NOTHING}, bad
print("ok   drops replies that don't fit the function, even when both agree")
n = len(sent)
for bad in (None, 5, "", "https://example.com/x.png", PIC + "\n", PIC[:-1], PIC.replace("png", "svg+xml"), PIC + "A" * P.MAX_IMAGE):
    assert "cant" in read(no, no, bad), bad
assert len(sent) == n
print("ok   sends nothing that isn't a small PNG, JPEG or WebP")
try: read(no, RuntimeError("down")); assert False
except RuntimeError: pass
assert {m for m, _, _ in sent} == set(P.READERS) and all(d and not os.path.exists(d) for _, _, d in sent)
print("ok   passes errors on, and leaves no picture on the disk")
