// gen(rand) -> one valid input ([page path, cookie path], two strings). rand() returns a number from 0 to 1.
const below = (rand, n) => Math.floor(rand() * n) % n
const pick = (rand, a) => a[below(rand, a.length)]
const SEGMENTS = ['', 'a', 'A', 'foo', 'Foo', 'foobar', '~bob', '~bobby', 'inbox', '.', '..', '%2F', 'a b', '\u00e9', '\u{1f600}', '\\', '?x=/']
const tiny = (rand) => Array.from({ length: below(rand, 4) }, () => pick(rand, '//ab')).join('')
const path = (rand) => {
  let s = rand() < 0.9 ? '/' : ''
  for (let n = below(rand, 5); n > 0; n--) s += pick(rand, SEGMENTS) + (n > 1 || rand() < 0.3 ? '/' : '')
  return s
}

exports.gen = function gen (rand) {
  if (rand() < 0.5) return [tiny(rand), tiny(rand)]
  const p = path(rand)
  const chars = Array.from(p) // whole characters, so a cut never splits a surrogate pair
  const cut = below(rand, chars.length + 1)
  switch (below(rand, 9)) {
    case 0: return [p, p]
    case 1: return [p, chars.slice(0, cut).join('')]
    case 2: return [p, chars.slice(cut).join('')]
    case 3: return [p + '/' + pick(rand, SEGMENTS), p]
    case 4: return [p + pick(rand, SEGMENTS), p]
    case 5: return [p, p + '/']
    case 6: return [p, p.slice(0, p.lastIndexOf('/') + 1)]
    case 7: return [p, p.toLowerCase()]
    default: return [p, path(rand)]
  }
}
exports.valid = function valid (input) { return true }
