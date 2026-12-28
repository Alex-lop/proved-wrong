// gen(rand) -> one String. Every well-formed string is valid.
const pick = (rand, a) => a[Math.min(a.length - 1, Math.floor(rand() * a.length))]
const many = (n, f) => Array.from({ length: n }, f)
const int = (rand, lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)))

const BODY = ['a', 'b:', 'x = 1', '- item', '{', 'if a:  b', 'a ', 'a\t', '\\', '# c', 'cry()']
// JS starts a line after \n \r \u2028 \u2029, and calls more than space and tab blank
const ODD = [' ', ' ', '\t', 'a', '\n', '\r', '\r\n', '\u2028', '\u2029', '\v', '\f', '\x85', '\xa0', '\u200b', '\u3000', '\ufeff', 'é', '😀']

export function gen (rand) {
  const str = (n, set) => many(n, () => pick(rand, set)).join('')
  const r = rand()
  if (r < 0.25) return str(int(rand, 0, 3), [' ', '\t', '\n', 'a'])
  if (r < 0.5) return many(int(rand, 1, 3), () => str(int(rand, 0, 2), [' ', '\t']) + pick(rand, ['', 'a', 'b'])).join('\n')
  if (r < 0.6) return ' '.repeat(int(rand, 0, 2)) + str(int(rand, 1, 10), ODD)
  // a block with a shared margin of 0 to 12, blank lines of any width, sometimes one line further left
  const margin = pick(rand, [0, 1, 2, 2, 4, 4, 8, 12])
  const ws = rand() < 0.6 ? [' '] : rand() < 0.5 ? ['\t'] : [' ', '\t']
  const eol = rand() < 0.9 ? '\n' : '\r\n'
  const lines = many(int(rand, 1, 7), () => {
    if (rand() < 0.25) return str(int(rand, 0, margin + 2), ws)
    const less = rand() < 0.08 ? int(rand, 0, margin) : 0
    return str(margin - less + pick(rand, [0, 0, 1, 2, 4]), ws) + pick(rand, BODY)
  })
  return pick(rand, ['', '', eol]) + lines.join(eol) + pick(rand, ['', '', eol, eol + ' '.repeat(margin)])
}

export const valid = (input) => typeof input === 'string' && input.isWellFormed()
