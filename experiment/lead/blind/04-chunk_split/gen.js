const ODD = ['a', 'b', ' ', '.', '\n', '\r', '\r\n', '\u2028', '\u2029', '\x85', '\0', 'é', '€', '\ud7ff', '\ue000', '\uffff'];
const ENDS = ['', '*', '--', '\r\n', '\n', 'a', '$&', '😀'];
const BIG = [2 ** 31 - 1, 2 ** 31, 2 ** 32, 2 ** 32 + 1, 2 ** 53 - 1];

const args = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const pick = (from) => from[int(0, from.length - 1)];
  const str = (lo, hi, from) => Array.from({ length: int(lo, hi) }, () => pick(from)).join('');
  if (rand() < 0.5) return [str(0, 3, ['a', 'b', '\n']), int(-1, 4), pick(['', '*', '--'])];
  const kind = int(0, 4);
  if (kind === 0) return [str(70, 160, 'abc'), pick([0, 0, 75, 76, 77]), pick(ENDS)]; // length 0 means 76
  if (kind === 1) return [str(0, 12, ODD), pick([...BIG, ...BIG.map((n) => -n)]), pick(ENDS)];
  if (kind === 2) { // the body is a whole number of chunks, or one more or less
    const n = int(1, 6);
    return [str(1, 1, 'ab').repeat(Math.max(0, n * int(1, 4) + int(-1, 1))), n, pick(ENDS)];
  }
  if (kind === 3) return [pick(['\n', '\r', '\r\n']) + str(0, 12, ODD) + pick(['\n', '\r', '\r\n']), int(1, 5), pick(ENDS)];
  return [str(0, 24, ODD), int(-2, 12), pick(ENDS)];
};

// List Char is a JSON array of one-character strings, a triple is [a, [b, c]]
exports.gen = (rand) => {
  const [body, chunklen, end] = args(rand);
  return [[...body], [chunklen, [...end]]];
};

exports.valid = ([body, [chunklen]]) => body.every((c) => c.codePointAt(0) < 0x10000)
  && -9007199254740992 < chunklen && chunklen < 9007199254740992;
