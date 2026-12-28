const isByte = (b) => Number.isInteger(b) && b >= 0 && b <= 255;
// Only the type List UInt8 is tested: every list of bytes is valid (an odd length throws, which is none).
exports.valid = (x) => Array.isArray(x) && x.every(isByte);

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const list = (n, f) => Array.from({ length: n }, f);
  if (rand() < 0.5) return list(pick([0, 1, 2, 2, 2, 3]), () => pick([0, 1, 2, 3, 128, 255]));
  const n = rand() < 0.8 ? 2 * int(2, 12) : 2 * int(2, 12) + 1;
  const kind = rand();
  if (kind < 0.1) return list(n, (_, i) => i); // all different, in order
  if (kind < 0.3) return list(n, () => pick([0, 255])); // many repeats
  if (kind < 0.4) { const a = int(0, 255), b = int(0, 255); return list(n, (_, i) => (i % 2 ? b : a)); } // same pair again and again
  return list(n, () => int(0, 255));
};
