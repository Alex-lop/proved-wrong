const EDGES = [0, 9, 10, 127, 128, 255, 256, 257, 511, 512, 0x7ff, 0x800, 0xd7ff, 0xe000, 0xfffe, 0xffff, 0x10000, 0x10001,
  0x103ff, 0x10400, 0x1f600, 0xfffff, 0x100000, 0x10fc00, 0x10fffe, 0x10ffff];

const valid = (n) => Number.isInteger(n) && ((n >= 0 && n < 0xd800) || (n > 0xdfff && n < 0x110000));

exports.gen = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  if (rand() < 0.5) return int(0, 511);
  const kind = int(0, 3);
  if (kind === 0) return EDGES[int(0, EDGES.length - 1)];
  if (kind === 1) return int(128, 1024); // around PHP's wrap at 256
  if (kind === 2) return int(0x10000, 0x10ffff);
  const n = int(0, 0xf7ff);
  return n < 0xd800 ? n : n + 0x800;
};

exports.valid = valid;
