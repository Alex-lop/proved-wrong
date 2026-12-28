#!/bin/sh
# The same as in our runs, without our own queue for Docker. node for the agents in this test: in Docker, without network, and the test folder can only be read
out=$(docker run --rm -i --network none --read-only --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 --memory 512m --pids-limit 128 --tmpfs /tmp:size=32m -v "$PWD:$PWD:ro" -w "$PWD" node:26-alpine@sha256:5f34ae846dc28d3666d2929d94301a3cf79ca946c36f467525ee869dfb171e33 node "$@" 2>&1); r=$?
printf '%s\n' "$out"; exit $r
