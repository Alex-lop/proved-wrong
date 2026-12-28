// First and last character of each UTF-8 length, and bytes whose hex starts with 0.
const TINY = ['a', 'Z', '\0', '\x0f', '\x10'];
const EDGES = ['\0', '\x0f', '\x10', '\x7f', '\x80', 'æ', '\u07ff', '\u0800', '€', '\ud7ff', '\ue000', '\uffff', '\u{10000}', '😀', '\u{10ffff}'];

const text = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const str = (lo, hi, from) => Array.from({ length: int(lo, hi) }, () => from[int(0, from.length - 1)]).join('');
  if (rand() < 0.5) return str(0, 3, rand() < 0.5 ? TINY : EDGES);
  const kind = int(0, 3);
  if (kind === 0) return EDGES[int(0, EDGES.length - 1)].repeat(int(1, 12));
  if (kind === 1) return Array.from({ length: int(1, 24) }, () => String.fromCharCode(int(0, 127))).join('');
  if (kind === 2) return Array.from({ length: int(1, 6) }, () => { // any character at all
    const n = int(0, 0x10f7ff);
    return String.fromCodePoint(n < 0xd800 ? n : n + 0x800);
  }).join('');
  return str(0, 24, [...TINY, ...EDGES]);
};

exports.gen = (rand) => [...text(rand)]; // List Char is a JSON array of one-character strings

exports.valid = () => true;
