// Escaped characters, characters that look like escapes, and edges of the Unicode range.
const TINY = ['a', "'", '"', '\\', '\0'];
const ODD = [...TINY, '0', 'n', '`', '\n', '\x7f', 'é', '’', '\u2028', '\ud7ff', '\ue000', '\uffff', '😀', '\u{10ffff}'];

const text = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const str = (lo, hi, from) => Array.from({ length: int(lo, hi) }, () => from[int(0, from.length - 1)]).join('');
  if (rand() < 0.5) return str(0, 3, rand() < 0.5 ? TINY : ODD);
  const kind = int(0, 3);
  if (kind === 0) return TINY[int(1, 4)].repeat(int(1, 24)); // one special character, repeated
  if (kind === 1) return TINY[int(1, 4)] + str(0, 20, ODD) + TINY[int(1, 4)]; // special at both ends
  if (kind === 2) return Array.from({ length: int(1, 24) }, () => String.fromCharCode(int(0, 127))).join('');
  return str(0, 24, ODD);
};

exports.gen = (rand) => [...text(rand)]; // List Char is a JSON array of one-character strings

exports.valid = () => true;
