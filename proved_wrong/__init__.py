import os, sys

_here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(_here, "repo")  # docs/ and experiment/: packed inside when installed, next to this folder in a clone
if not os.path.isdir(ROOT):
    ROOT = os.path.dirname(_here)

ME = "python3 -m proved_wrong"  # how to start it again: in a clone, installed, or with uvx
if os.path.basename(sys.argv[0]) == "proved-wrong":
    ME = "uvx --from git+https://github.com/Alex-lop/proved-wrong proved-wrong" if f"{os.sep}uv{os.sep}" in sys.argv[0] else "proved-wrong"
