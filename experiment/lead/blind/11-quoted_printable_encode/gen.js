const ASCII = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i));
const helpers = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const some = (lo, hi, xs) => Array.from({ length: int(lo, hi) }, () => pick(xs)).join('');
  return { int, pick, some };
};
const BYTES = Array.from({ length: 256 }, (_, i) => String.fromCharCode(i));

exports.valid = (input) => input.every((c) => c.codePointAt(0) < 256);

exports.gen = (rand) => {
  const { int, pick, some } = helpers(rand);
  if (rand() < 0.5) return [...some(0, 3, ['a', '=', ' ', '\r', '\n', '\r\n', '\t', 'é'])].slice(0, 3);
  const kind = rand();
  if (kind < 0.3) return [...some(0, 24, pick([ASCII, BYTES]))];
  if (kind < 0.6) return [...some(60, 170, pick([[...'ab= '], [...'abc \r\n'], ['a', 'b', 'c', 'd', 'e', 'f', ' ', '=', '\r\n', ' \r\n', 'é']]))];
  // lines that end right around the 72 to 76 character limit
  const line = () => 'a'.repeat(int(68, 78)) + pick(['', '=', '==', ' ', 'é', 'b=c', '\t']) + pick(['', '\r\n', ' \r\n', '\r\n\r\n', '\n', '\r']);
  return [...Array.from({ length: int(1, 3) }, line).join('') + some(0, 3, [...'b= \r\n'])];
};
