// Our code, not the original. rand() gives a number from 0 to 1 (seeded by the caller).
const R = (rand, n) => Math.min(n - 1, Math.floor(rand() * n)) // 0 .. n-1, also when rand() is exactly 1
const pick = (rand, a) => a[R(rand, a.length)]
const list = (rand, n, f) => Array.from({ length: n }, (_, i) => f(i))
const TINY = ["a", "b", "c", ""]
const ODD = ["", " ", "a", "A", "a ", "aa", "0", "00", "-1", "null", "undefined", "__proto__", "length", ",", "\"", "\n", "é", "e\u0301", "😀", "Ann", "Bob"]
const MAX = Number.MAX_SAFE_INTEGER
const whole = (n) => n === Math.trunc(n) // also true for a number so long that JSON.parse makes it Infinity
const isList = (l) => Array.isArray(l) && l.every((s) => typeof s === 'string' && s.isWellFormed())

export const valid = (x) => Array.isArray(x) && x.length === 2 && isList(x[0]) && Array.isArray(x[1]) && x[1].length === 2 && x[1].every(whole)

export const gen = (rand) => {
  if (rand() < 0.5) { // tiny; one time in four the item to move may be missing
    const n = Math.min(3, R(rand, 8))
    const near = () => R(rand, 2 * n + 5) - n - 2 // two before the front to two past the end
    return [list(rand, n, () => pick(rand, TINY)), [rand() < 0.75 ? R(rand, 2 * n + 1) - n : near(), near()]]
  }
  const n = 1 + R(rand, 12)
  const from0 = R(rand, 100)
  const kind = R(rand, 3) // all different, few values, odd strings
  const l = list(rand, n, (i) => kind === 0 ? 'i' + (from0 + i) : pick(rand, kind === 1 ? TINY : ODD))
  const edge = () => pick(rand, [0, 1, n - 1, n, n + 1, -1, -n + 1, -n, -n - 1, -n - 2, -2 * n, -2 * n - 1, 2 * n, 1000000, -1000000, 2 ** 31, -(2 ** 32), MAX, -MAX])
  const inside = () => R(rand, 2 * n) - n
  return [l, [rand() < 0.85 ? inside() : edge(), rand() < 0.5 ? inside() : edge()]]
}
