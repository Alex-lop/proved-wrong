const ANY = [...String.fromCharCode(...Array(128).keys()), ...'éßİ\u0085\u2028\uff11中😀'];

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const str = (lo, hi, alphabet) => Array.from({ length: int(lo, hi) }, () => alphabet[int(0, alphabet.length - 1)]).join('');
  const list = (hi, piece) => Array.from({ length: int(0, hi) }, piece);
  if (rand() < 0.5) return [[...str(0, 1, ', ')], list(3, () => [...str(0, 2, 'ab,')])];
  const alphabet = rand() < 0.5 ? 'a,-' : ANY;
  return [[...str(0, 3, alphabet)], list(8, () => (rand() < 0.2 ? [] : [...str(0, 6, alphabet)]))];
};

exports.valid = () => true;
