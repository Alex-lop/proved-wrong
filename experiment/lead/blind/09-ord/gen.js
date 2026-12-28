const ASCII = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i));
const helpers = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const some = (lo, hi, xs) => Array.from({ length: int(lo, hi) }, () => pick(xs)).join('');
  return { int, pick, some };
};
// First and last characters of each UTF-8 length and of the gap where surrogates sit, then a few ordinary ones.
const EDGE = [0, 9, 0x7f, 0x80, 0xff, 0x100, 0x7ff, 0x800, 0xd7ff, 0xe000, 0xffff, 0x10000, 0x103ff, 0x10400, 0x10ffff, 0xe9, 0x20ac, 0x1f600].map((n) => String.fromCodePoint(n));

exports.valid = (input) => input.length > 0;

exports.gen = (rand) => {
  const { int, pick, some } = helpers(rand);
  if (rand() < 0.5) return [...some(1, 3, [...'aB0 é€😀', '\0'])];
  if (rand() < 0.5) return [...some(1, 24, ASCII)];
  // any character at all, with the surrogate numbers skipped
  const n = rand() < 0.5 ? int(0, 0xffff - 0x800) : int(0, 0x10ffff - 0x800);
  const any = String.fromCodePoint(n < 0xd800 ? n : n + 0x800);
  return [...(pick([any, pick(EDGE)]) + some(0, 6, [...ASCII, ...EDGE]))];
};
