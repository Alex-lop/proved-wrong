// The integer test is the type Nat; the upper limit is valid_lean.
exports.valid = (x) => Number.isInteger(x) && x >= 0 && x < 4294967296;

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const clamp = (x) => Math.min(4294967295, Math.max(0, x));
  if (rand() < 0.5) return rand() < 0.2 ? int(0, 3) : int(0, 999);
  const kind = rand();
  if (kind < 0.25) return clamp(2 ** (7 * int(1, 5)) + int(-2, 2)); // where one more byte is needed
  if (kind < 0.45) return clamp(2 ** int(0, 32) + int(-1, 1)); // 2^31 and 2^32 - 1 included
  if (kind < 0.55) return clamp(int(1, 127) * 2 ** (7 * int(1, 4))); // zero groups, so bytes of 128
  if (kind < 0.8) return int(0, 2 ** int(8, 32) - 1);
  return int(0, 4294967295);
};
