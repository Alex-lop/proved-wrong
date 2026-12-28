// gen(rand) -> one valid input (a string). rand() returns a number from 0 to 1.
const pick = (rand, a) => a[Math.floor(rand() * a.length) % a.length]
const TINY = ['<', '>', '&', '"', "'", 'a', 'b', ' ']
const PIECES = ['<', '>', '&', '"', "'", '<<', '&&', '""', '&lt;', '&gt;', '&amp;', '&quot;', '&#39;', '&apos;', '&amp;lt;', '&lt', 'lt;',
  '#39;', ';', '`', '/', '<b>', '</b>', '<script>', 'a="1"', 'a', 'I ', 'you', ' ', '\n', '\t', '\0', '\\', '=', '!', '%', '(', ':', '?',
  '\u00e9', '\u2019', '\uff1c', '\ue000', '\u{1f600}']
const PLAIN = ['a', 'hello', ' ', '`', ';', '/', '1', '\n', '\u00e9', '\u2019', '\uff1c', '\u{1f600}']

exports.gen = function gen (rand) {
  const kind = rand()
  const [pool, n] = kind < 0.5 ? [TINY, 4] : kind < 0.6 ? [PLAIN, 12] : [PIECES, 16]
  let s = ''
  for (let i = Math.floor(rand() * n) % n; i > 0; i--) s += pick(rand, pool)
  return s
}
exports.valid = function valid (input) { return true }
