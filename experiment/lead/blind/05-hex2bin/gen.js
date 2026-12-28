const ANY = [...String.fromCharCode(...Array(128).keys()), ...'éßİ\u0085\u2028\uff11中😀'];
const HEX = '0123456789abcdefABCDEF';

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const str = (lo, hi, alphabet) => Array.from({ length: int(lo, hi) }, () => alphabet[int(0, alphabet.length - 1)]).join('');
  if (rand() < 0.5) return [...str(0, 3, '0aFg')];
  const kind = rand();
  if (kind < 0.1) return [...str(0, 12, ANY)];
  const chars = Array.from({ length: int(0, 10) }, () => (rand() < 0.2 ? '0' : str(1, 1, HEX)) + str(1, 1, HEX)).join('').split('');
  if (kind < 0.7) return chars;
  // almost right: one character replaced by a neighbour of the hex ranges, or dropped
  if (chars.length) chars[int(0, chars.length - 1)] = str(0, 1, [...'/:@G`g xX+-.\n\uff11é😀']);
  return chars.filter((c) => c !== '');
};

exports.valid = (input) => input.length <= 131072;
