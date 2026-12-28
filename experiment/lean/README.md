# The Lean side of the board

This checks whether a program that a model wrote in Lean meets its spec, and whether the spec would accept a different answer too. To try it on our own examples you need Docker and Python. In this folder:

```
docker build -t airtight-lean:4.36.0 tool
python3 tool/examples.py
python3 tool/hostile.py
```

- **`tool/`**: `judge.py` compiles a model's file in a container without network and gives the kernel's verdict in a second one. `examples.py` runs it on `tasks/`, and `hostile.py` on files that try to fool it.
- **`tasks/`**: worked examples written by Claude: sorting with a loose and a tight spec, a key-value example and a bill. They test the judge and are never results.
- **`auto/`**: `python3 auto/auto.py tasks/sort_v1` tries to prove that a program meets its spec, with a fixed list of tactics and no model.
- **`kit/`**: general lemmas by Claude for "only one answer is left". `tool/Kit.lean` is the same file, because the container is built from `tool/`.
- **`baseline/`**: do our attacks find more than random testing? On these specs we can't say so.

[`CONTRACT.md`](CONTRACT.md) has the exact format of the files and the verdicts. What the board found is in [`../nebius/RESULTS.md`](../nebius/RESULTS.md).
