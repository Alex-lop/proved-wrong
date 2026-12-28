// gen(rand) -> one String. Every well-formed string is valid.
const pick = (rand, a) => a[Math.min(a.length - 1, Math.floor(rand() * a.length))]
const many = (n, f) => Array.from({ length: n }, f)
const int = (rand, lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)))

const CELL = ['', ' ', 'a', 'a', '3', '50', ' a ', 'Coffee', '\\', '\\\\', '\\\\\\', 'a\\b', '\\n', '`a', '`', '---', ':-:', '\\a', 'é', '😀', '\n', '\t']
const BAR = ['|', '|', '|', '\\|', '\\|', '\\\\|', '\\\\\\|', '||', '\\||', '|\\|']

export function gen (rand) {
  const str = (n, set) => many(n, () => pick(rand, set)).join('')
  const r = rand()
  if (r < 0.5) return str(int(rand, 0, 3), ['a', '|', '\\', ' '])
  if (r < 0.7) return str(int(rand, 4, 12), ['a', 'b', '|', '|', '\\', '\\'])
  const row = many(int(rand, 1, 6), () => pick(rand, CELL) + pick(rand, BAR)).join('') + pick(rand, CELL)
  return pick(rand, ['', '|', '\\|']) + row + pick(rand, ['', '|', '\\'])
}

export const valid = (input) => typeof input === 'string' && input.isWellFormed()
