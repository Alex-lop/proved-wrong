// gen(rand) -> one valid input ([a, b], two strings). rand() returns a number from 0 to 1.
const below = (rand, n) => Math.floor(rand() * n) % n
const pick = (rand, a) => a[below(rand, a.length)]
const word = (rand, alphabet, n) => Array.from({ length: n }, () => pick(rand, alphabet)).join('')
const TINY = '0019aA-'
const ALL = '0123456789ABCXYZabcxyz-'
const NUMBERS = ['0', '1', '2', '9', '10', '11', '19', '99', '100', '101', '255', '256', '4294967295', '4294967296', '999999999999999',
  '1000000000000000', '9007199254740989', '9007199254740990', '9007199254740991']
const WORDS = ['alpha', 'Alpha', 'beta', 'Beta', 'rc', 'rc1', 'rc10', 'rc9', 'x', 'X', '-', '--', '-1', '-0', '1-', '0x10', '1e3', '10a', '9a',
  'NaN', 'Infinity', 'a', 'z', 'Z', 'constructor']

const number = (rand) => {
  const n = rand() < 0.6 ? pick(rand, NUMBERS) : String(Math.floor(rand() * 10 ** (1 + below(rand, 15))))
  return '0'.repeat(rand() < 0.3 ? 1 + below(rand, 4) : 0) + n
}
const other = (rand) => rand() < 0.6 ? pick(rand, WORDS) : word(rand, ALL, 1 + below(rand, 8))

const pair = (rand) => {
  if (rand() < 0.5) return [word(rand, TINY, 1 + below(rand, 3)), word(rand, TINY, 1 + below(rand, 3))]
  const a = rand() < 0.5 ? number(rand) : other(rand)
  switch (below(rand, 6)) {
    case 0: return [a, a]
    case 1: return ['0'.repeat(1 + below(rand, 3)) + a, a]
    case 2: return [a, a + pick(rand, ALL)]
    case 3: return [a, a.slice(0, -1) + pick(rand, ALL)]
    case 4: return [a, number(rand)]
    default: return [a, other(rand)]
  }
}

export const gen = (rand) => {
  let p = pair(rand)
  if (!valid(p)) p = ['9007199254740991', '9007199254740990'] // a digit was added to an already huge number
  return rand() < 0.5 ? p : [p[1], p[0]]
}
export const valid = (input) => input.every((s) =>
  /^[0-9A-Za-z-]+$/.test(s) && (!/^[0-9]+$/.test(s) || BigInt(s) <= 9007199254740991n))
