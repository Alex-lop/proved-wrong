import os

_here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(_here, "repo")  # docs/ and experiment/: packed inside when installed, next to this folder in a clone
if not os.path.isdir(ROOT):
    ROOT = os.path.dirname(_here)
