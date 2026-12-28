# Lean 4.36.0 from its official release, checked by hash, without the parts we never run (C compiler, sources, editor data).
FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c AS get
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl zstd
RUN set -e; case "$(uname -m)" in \
      x86_64) a=linux; h=2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb;; \
      aarch64) a=linux_aarch64; h=35471998152191ef809418ce5bf61f8fc5f209e5e3be05b48bdc4949fdb3e726;; esac; \
    curl -fsSL --retry 5 --retry-all-errors "https://github.com/leanprover/lean4/releases/download/v4.36.0/lean-4.36.0-$a.tar.zst" -o /l.tzst; \
    echo "$h  /l.tzst" | sha256sum -c; mkdir /lean; tar --zstd -xf /l.tzst -C /lean --strip-components=1; rm /l.tzst; cd /lean; \
    rm -rf src share include/clang lib/clang bin/clang bin/ld.lld bin/llvm-ar bin/cadical bin/beam-daemon bin/lean-beam*; \
    find . -name '*.ilean' -delete; find . -name '*.a' -delete; rm -f lib/libLLVM* lib/libclang*
FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
COPY --from=get /lean /lean
ENV PATH=/lean/bin:/usr/bin:/bin HOME=/tmp
RUN lean --version
USER 65534:65534
