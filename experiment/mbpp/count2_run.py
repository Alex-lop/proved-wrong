"""The careful() from count2.py, to import. run.py count, except that a program that takes the container down counts as crashed and no longer takes the others with it. See NOTES.md."""
import json, sys, run
from proved_wrong import ask
whole, alone = ask.run, []
def careful(codes, tests):
    try: return whole(codes, tests)
    except SystemExit:
        out = []
        for k, c in enumerate(codes):
            try: out += whole([c], tests)
            except SystemExit: out.append(["!"] * len(tests)); alone.append(k)
        return out
