#!/bin/sh
# Builds Plausible v4.36.0 in the container, without network, and leaves the compiled modules in plausible.tar.
# First: git clone -b v4.36.0 https://github.com/leanprover-community/plausible src
cd "$(dirname "$0")" || exit 1
tar cf - -C src Plausible Plausible.lean | docker run --rm -i --network none --memory 3g --cpus 2 --cap-drop ALL --security-opt no-new-privileges --read-only \
  --tmpfs /w:size=1g,mode=1777 --tmpfs /tmp:size=256m,mode=1777 -w /w -e HOME=/tmp -e LEAN_PATH=/w airtight-lean:4.36.0 bash -c '
tar xf -
b() { [ -f "$1.olean" ] && return; for i in $(grep -oE "^(public |meta |public meta )*import (all )?Plausible[A-Za-z.]*" $1.lean | grep -oE "Plausible[A-Za-z.]*$" | tr . /); do b $i || return 1; done; lean -M 2500 -o $1.olean $1.lean >&2 || return 1; }
b Plausible && find . \( -name "*.olean*" -o -name "*.ir*" -o -name "*.ilean" \) | tar cf - -T -' > out.tar && mv out.tar plausible.tar && ls -l plausible.tar
