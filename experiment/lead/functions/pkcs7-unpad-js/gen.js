const isByte = (b) => Number.isInteger(b) && b >= 0 && b <= 255;
// The byte test is the type List UInt8; the length test is valid_lean.
exports.valid = (x) => Array.isArray(x) && x.every(isByte) && x.length === 16;

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const tiny = rand() < 0.5; // the length is always 16, so tiny means few different bytes
  const byte = tiny ? () => int(0, 3) : () => int(0, 255);
  const block = Array.from({ length: 16 }, byte);
  if (rand() < 0.1) return block;
  if (rand() < 0.15) return block.fill(pick([0, 1, 15, 16, 17, 18, 128, 255]), pick([0, 0, 12, 15]));
  const n = tiny && rand() < 0.5 ? int(1, 3) : int(1, 16);
  if (rand() < 0.15) block.fill(n); // the message itself looks like padding
  block.fill(n, 16 - n);
  if (n > 1 && rand() < 0.35) block[pick([16 - n, 14, int(16 - n, 14)])] = pick([0, n - 1, n + 1, byte()]); // one padding byte changed
  return block;
};
