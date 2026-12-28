#!/bin/sh
# sh freeze.sh COMMIT: puts the tool at that public commit into tool/ and writes all hashes. Refuses once counted calls exist.
set -e; cd "$(dirname "$0")"; [ ! -e test ] || { echo "test/ exists already"; exit 1; }
R=$(mktemp -d); trap 'rm -rf "$R"' EXIT; git clone -q --bare https://github.com/Alex-lop/proved-wrong "$R"; C=$(git -C "$R" rev-parse "$1^{commit}")
git -C "$R" merge-base --is-ancestor $C main || { echo "$C isn't on the public main"; exit 1; }
rm -rf tool; mkdir tool; git -C "$R" archive $C proved_wrong docs | tar -x -C tool; find tool -name __pycache__ -prune -exec rm -rf {} +
python3 -B -W ignore run.py check
{ echo "# tool/ is https://github.com/Alex-lop/proved-wrong at $C"; { ls RULE.md MARK.md READ.md run.py pick.py freeze.sh controls.json requests.json practice.json titles.json marks-a.json marks-b.json marks-a.raw.txt marks-b.raw.txt; find tool -type f; } | LC_ALL=C sort | tr '\n' '\0' | xargs -0 shasum -a 256; } > frozen.sha256
shasum -a 256 frozen.sha256 | cut -c1-16; grep -v '  tool/' frozen.sha256 | shasum -a 256 | cut -c1-16
