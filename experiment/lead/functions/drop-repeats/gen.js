// gen(rand) -> one valid input (an array of strings). rand() returns a number from 0 to 1.
const below = (rand, n) => Math.floor(rand() * n) % n
const TINY = ['', 'a', 'a', 'b', 'A', '0']
const POOL = ['', ' ', 'a', 'A', ' a', 'a ', 'aa', 'b', '0', '00', '1', '01', 'on', 'off', 'null', 'undefined', 'true', 'a,b', '\0',
  '\u00e9', 'e\u0301', '\u{1f600}', 'length', '@@functional/placeholder']

export const gen = (rand) => {
  if (rand() < 0.5) return Array.from({ length: below(rand, 6) }, () => TINY[below(rand, 6)])
  // few different values, in runs of 1 to 4, so the same value often comes back later
  const words = Array.from({ length: 1 + below(rand, 5) }, () => POOL[below(rand, POOL.length)])
  const out = []
  for (let runs = 1 + below(rand, 9); runs > 0; runs--) {
    const w = words[below(rand, words.length)]
    for (let k = rand() < 0.5 ? 1 : 1 + below(rand, 4); k > 0; k--) out.push(w)
  }
  return out
}
export const valid = (input) => true
