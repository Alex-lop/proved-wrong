// Inputs for cleanHeader: [[[name, value], ...], changesOrigin].
const NAMES = ['content-type', 'content-length', 'transfer-encoding', 'host', 'authorization', 'cookie',
  'Authorization', 'COOKIE', 'Host', 'authorization ', 'proxy-authorization', 'set-cookie', 'cookies', 'cooki', 'cookie2',
  'content-type-x', 'content', 'hosts', 'accept', 'user-agent', 'x-api-key', 'constructor', 'toString', '__proto__',
  'a', 'b', 'A', '-', ' ', '1a', 'x-1', '0x1', '-1', '1.5', '', '007', '00', '\u00e9', '\u{1f600}'];
const VALUES = ['', 'a', 'b', '0', ' ', 'Bearer hunter2', 'authorization', 'cookie', 'a=1; b=2', '*/*', 'a, b', '"', '\u00e9', '\u{1f600}'];

exports.gen = (rand) => {
  const int = (n) => Math.floor(rand() * n);
  const pick = (a) => a[int(a.length)];
  const tiny = rand() < 0.5;
  const pool = tiny ? ['authorization', 'cookie', 'host', 'content-type', 'a', 'b'] : NAMES;
  const n = tiny ? int(4) : 2 + int(9);
  const pairs = [];
  for (let i = 0; i < n; i++) {
    const name = !tiny && rand() < 0.1 ? 'x-' + pick(NAMES) : pick(pool);
    if (!pairs.some((p) => p[0] === name)) pairs.push([name, tiny ? pick(['', 'a', 'b']) : pick(VALUES)]);
  }
  return [pairs, rand() < 0.5];
};

// Names are all different, and none is a whole number written the usual way, like '0' or '12': a JS object would move it to the front.
exports.valid = ([pairs]) =>
  pairs.every((p) => !/^(0|[1-9][0-9]*)$/.test(p[0])) && new Set(pairs.map((p) => p[0])).size === pairs.length;
