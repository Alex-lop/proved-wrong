// Inputs for check(splitHost(host), pattern, true): [host, pattern].
exports.gen = (rand) => {
  const int = (n) => Math.floor(rand() * n);
  const pick = (a) => a[int(a.length)];
  const str = (alphabet, max) => Array.from({ length: int(max + 1) }, () => pick(alphabet)).join('');
  if (rand() < 0.5) {
    if (rand() < 0.4) { // a tiny first part in front of the same two parts, so the wildcard rules are reached
      return [str(['a', 'b', 'A'], 3) + '.a.b', str(['a', 'b', '*'], 3) + '.a.b'];
    }
    const s = str(['a', 'b', 'A', '.', '*'], 3);
    return [s, rand() < 0.3 ? s : str(['a', 'b', 'A', '.', '*'], 3)];
  }
  const label = () => pick(['a', 'com', 'example', 'co', 'uk', 'www', 'foo', 'x-1', 'xn--abc', '1', '01']);
  const rest = Array.from({ length: pick([0, 1, 2, 2, 2, 3]) }, label);
  const first = pick(['foo', 'foobar', 'aa', 'aba', 'www', 'xn--abc', 'axn--b', '', '*', 'f*o', '\u00e9', 'a\u{1f600}a', 'a b']);
  const cut = int(first.length + 1), cut2 = cut + int(first.length + 1 - cut);
  const wild = pick([
    '*', '*', first, 'f*o', 'a*a', 'aa*a', 'fo*oo', '*bar', 'foo*', 'z*', '*z', 'f**', '*o*', '**', 'xn--*', 'XN--*', '*xn--b', '',
    ...(/[\ud800-\udfff]/.test(first) ? [] : [first.slice(0, cut) + '*' + first.slice(cut2)]),
  ]);
  const host = [first, ...rest], pattern = [wild, ...rest];
  const i = int(pattern.length);
  switch (int(12)) {
    case 0: pattern.push(label()); break;
    case 1: host.unshift(label()); break;
    case 2: pattern[i] = ''; host[i] = pick(['', host[i]]); break;
    case 3: pattern[i] += pick([' ', '\t', '\n', '\u007f', '\u0000', '\u00e9', '\u212a', '\u{1f600}']); host[i] = pattern[i]; break;
    case 4: pattern[i] = label(); break;
    case 5: pattern[i] = '*'; break;
  }
  const flip = (s) => Array.from(s, (c) => (rand() < 0.3 && /[a-z]/.test(c) ? c.toUpperCase() : c)).join('');
  const dots = () => pick(['', '', '', '', '.', '.', '..']);
  return [flip(host.join('.')) + dots(), flip(pattern.join('.')) + dots()];
};

exports.valid = () => true;
