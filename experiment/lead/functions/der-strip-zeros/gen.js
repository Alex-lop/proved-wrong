const isByte = (b) => Number.isInteger(b) && b >= 0 && b <= 255;
// Only the type List UInt8 is tested: every list of bytes is valid.
exports.valid = (x) => Array.isArray(x) && x.every(isByte);

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const list = (n, f) => Array.from({ length: n }, f);
  if (rand() < 0.5) return list(int(0, 3), () => pick([0, 0, 1, 2, 127, 128, 129, 255]));
  const zeros = list(rand() < 0.1 ? int(10, 40) : int(0, 6), () => 0);
  if (rand() < 0.1) return zeros;
  const first = pick([1, 127, 128, 129, 255, int(1, 255)]);
  return [...zeros, first, ...list(int(0, 12), () => pick([0, 0, 128, int(0, 255)]))];
};
