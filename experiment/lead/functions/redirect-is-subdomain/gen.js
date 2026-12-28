// Inputs for isSubdomain: [subdomain, domain].
exports.gen = (rand) => {
  const int = (n) => Math.floor(rand() * n);
  const pick = (a) => a[int(a.length)];
  const str = (alphabet, max) => Array.from({ length: int(max + 1) }, () => pick(alphabet)).join('');
  if (rand() < 0.5) {
    const domain = str(['a', 'b', '.'], 2);
    return rand() < 0.5 ? [str(['a', 'b', '.'], 3), domain] : [str(['a', '.'], 2) + domain, domain];
  }
  const label = () => pick(['a', 'b', 'com', 'site', 'mybank', 'example', 'www', 'API', '1', '01', '', 'x-y', '\u00e9', '\u{1f600}']);
  const domain = Array.from({ length: 1 + int(3) }, label).join('.');
  switch (int(8)) {
    case 0: return [domain, domain];
    case 1: return [domain, label() + '.' + domain];
    case 2: return [label() + pick(['', '-', '\u3002', ' ']) + domain, domain]; // no dot at the join
    case 3: return [label() + '.' + domain + pick(['.', ':80', '.evil.com', ' ']), domain];
    case 4: return [label() + '.' + domain.toUpperCase(), domain];
    case 5: return [label() + '.' + label() + domain.slice(1).replace(/^[\udc00-\udfff]/, ''), domain]; // same tail, other start
    default: return [pick(['', '.', 'a', 'not', 'a.b', '..', '\u{1f600}', label()]) + '.' + domain, domain];
  }
};

exports.valid = () => true;
