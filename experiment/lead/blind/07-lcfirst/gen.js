const ANY = [...String.fromCharCode(...Array(128).keys()), ...'éßİ\u0085\u2028\uff11中😀'];

exports.gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1));
  const str = (lo, hi, alphabet) => Array.from({ length: int(lo, hi) }, () => alphabet[int(0, alphabet.length - 1)]).join('');
  if (rand() < 0.5) return [...str(0, 3, 'aAZ1')];
  // the first character stays ASCII, the rest can be anything
  return [...str(1, 1, rand() < 0.5 ? '@AMZ[`amz{' : ANY.slice(0, 128)), ...str(0, 23, rand() < 0.5 ? 'aAZ1' : ANY)];
};

exports.valid = (input) => input.length === 0 || input[0].codePointAt(0) < 128;
