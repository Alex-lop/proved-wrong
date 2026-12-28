const ASCII = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i));
const helpers = (rand) => {
  const int = (lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)));
  const pick = (xs) => xs[int(0, xs.length - 1)];
  const some = (lo, hi, xs) => Array.from({ length: int(lo, hi) }, () => pick(xs)).join('');
  return { int, pick, some };
};
const META = [...'.\\+*?[^]($)'];

exports.valid = () => true;

exports.gen = (rand) => {
  const { pick, some } = helpers(rand);
  if (rand() < 0.5) return [...some(0, 3, ['a', ...META])];
  return [...some(0, 24, pick([['a', ...META], ASCII, [...META, ...'{}|/-#,<>=!&\n\0'], ['.', '\\'], [...META, 'é', '€', '😀', '．']]))];
};
