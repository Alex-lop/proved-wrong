# Lean 4.36.0 with its official checkers, trimmed of what we never run (C compiler, sources, editor data).
FROM debian:bookworm-slim AS get
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl zstd
RUN set -e; case "$(uname -m)" in aarch64) a=linux_aarch64;; x86_64) a=linux;; esac; \
    curl -fsSL "https://github.com/leanprover/lean4/releases/download/v4.36.0/lean-4.36.0-$a.tar.zst" -o /l.tzst; \
    mkdir /lean; tar --zstd -xf /l.tzst -C /lean --strip-components=1; rm /l.tzst; cd /lean; \
    rm -rf src share include/clang lib/clang bin/clang bin/ld.lld bin/llvm-ar bin/cadical bin/beam-daemon bin/lean-beam*; \
    find . -name '*.ilean' -delete; find . -name '*.a' -delete; rm -f lib/libLLVM* lib/libclang*; du -sh /lean
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
COPY --from=get /lean /lean
ENV PATH=/lean/bin:/usr/local/bin:/usr/bin:/bin
ENV HOME=/tmp
RUN lean --version
USER 1000:1000
WORKDIR /w
