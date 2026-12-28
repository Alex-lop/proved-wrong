// Our code, not the original. rand() gives a number from 0 to 1 (seeded by the caller).
const R = (rand, n) => Math.min(n - 1, Math.floor(rand() * n)) // 0 .. n-1, also when rand() is exactly 1
const pick = (rand, a) => a[R(rand, a.length)]
const list = (rand, n, f) => Array.from({ length: n }, (_, i) => f(i))
const TINY = ["a", "b", ""]
const ODD = ["", " ", "a", "A", "a ", "aa", "0", "00", "-1", "null", "undefined", "__proto__", "length", ",", "\"", "\n", "é", "e\u0301", "😀", "Ann", "Bob"]
const isList = (l) => Array.isArray(l) && l.every((s) => typeof s === 'string' && s.isWellFormed())

export const valid = (x) => Array.isArray(x) && x.every(isList)

export const gen = (rand) => {
  if (rand() < 0.5) return list(rand, R(rand, 4), () => list(rand, R(rand, 4), () => pick(rand, TINY)))
  const n = 1 + R(rand, 7), w = 1 + R(rand, 7)
  const shape = R(rand, 5) // full table, growing rows, shrinking rows, any lengths, many empty rows
  const width = (i) => [w, i, n - 1 - i, R(rand, w + 1), rand() < 0.5 ? 0 : w][shape]
  const kind = R(rand, 3) // every cell different, few values, odd strings
  return list(rand, n, (i) => list(rand, width(i), (j) => kind === 0 ? i + ':' + j : pick(rand, kind === 1 ? TINY : ODD)))
}
