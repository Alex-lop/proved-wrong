#!/bin/sh
# Lean, Node and Python on Debian. The same script builds the Nebius image and the local Docker image.
set -eu
LEAN=4.36.0 NODE=22.21.1
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq --no-install-recommends curl ca-certificates git zstd xz-utils util-linux >/dev/null
case "$(uname -m)" in x86_64) L=linux N=linux-x64;; aarch64) L=linux_aarch64 N=linux-arm64;; esac
mkdir -p /opt/lean /opt/node
curl -fsSL "https://github.com/leanprover/lean4/releases/download/v$LEAN/lean-$LEAN-$L.tar.zst" -o /tmp/lean.tar.zst
curl -fsSL "https://nodejs.org/dist/v$NODE/node-v$NODE-$N.tar.xz" -o /tmp/node.tar.xz
sha256sum /tmp/lean.tar.zst /tmp/node.tar.xz
tar -C /opt/lean --strip-components=1 --zstd -xf /tmp/lean.tar.zst
tar -C /opt/node --strip-components=1 -xJf /tmp/node.tar.xz
# leave out what we never run: the C compiler, the sources, editor data, static libraries
( cd /opt/lean && rm -rf src share include/clang lib/clang bin/clang bin/ld.lld bin/llvm-ar bin/cadical lib/libLLVM* lib/libclang* \
  && find . \( -name '*.ilean' -o -name '*.a' \) -delete )
( cd /opt/node && rm -rf include share lib/node_modules )
ln -s /opt/lean/bin/* /usr/local/bin/ && ln -s /opt/node/bin/node /usr/local/bin/node
rm -rf /tmp/*.tar.* /var/lib/apt/lists/*
lean --version && node --version && python3 --version && git --version && du -sh /opt/lean /opt/node
