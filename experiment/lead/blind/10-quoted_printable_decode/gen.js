const ASCII = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i));
const helpers = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const some = (lo, hi, xs) => Array.from({ length: int(lo, hi) }, () => pick(xs)).join('');
  return { int, pick, some };
};
const HEX = [...'0123456789abcdefABCDEF'];

exports.valid = () => true;

exports.gen = (rand) => {
  const { int, pick, some } = helpers(rand);
  if (rand() < 0.5) return [...some(0, 3, ['=', '4', 'a', 'F', 'g', '\r', '\n', '=\r\n'])].slice(0, 3);
  const code = () => '=' + pick(HEX) + pick(HEX);
  const part = () => pick([code, code, () => '=\r\n', () => '=', () => '==\r\n' + pick(HEX) + pick(HEX), () => '=' + pick(HEX) + '=\r\n' + pick(HEX),
    () => pick(['=3D', '=3d']) + pick(HEX) + pick(HEX), () => '=' + pick(HEX), () => pick(['=g1', '=1g', '=\n', '=\r', '= \r\n', '\r\n']),
    () => some(1, 4, ASCII), () => pick(['é', '€', '😀', '=é1', '=4１'])])();
  return [...Array.from({ length: int(0, 9) }, part).join('')];
};
