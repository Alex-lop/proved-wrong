const ANY = [...String.fromCharCode(...Array(128).keys()), ...'éßİ\u0085\u2028\uff11中😀'];

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const str = (lo, hi, alphabet) => Array.from({ length: int(lo, hi) }, () => alphabet[int(0, alphabet.length - 1)]).join('');
  if (rand() < 0.5) return [[...str(0, 3, 'a\r\n')], rand() < 0.5];
  const alphabet = [[...'ab\r\n'], ['\r', '\n', '<br>', '<br />', '$1', ' '], ANY][int(0, 2)];
  return [[...str(0, 24, alphabet)], rand() < 0.5];
};

exports.valid = () => true;
