// Our code, not the original. rand() gives a number from 0 to 1 (seeded by the caller).
const R = (rand, n) => Math.min(n - 1, Math.floor(rand() * n)) // 0 .. n-1, also when rand() is exactly 1
const pick = (rand, a) => a[R(rand, a.length)]
const list = (rand, n, f) => Array.from({ length: n }, () => f())
const MAX = Number.MAX_SAFE_INTEGER // 2^53 - 1

export const valid = (x) => Array.isArray(x) && x.every((n) => Number.isInteger(n) && n >= 0 && n <= MAX)

export const gen = (rand) => {
  if (rand() < 0.5) return list(rand, R(rand, 4), () => R(rand, 4))
  const pool = pick(rand, [
    [0, 1],
    [1, 2, 3, 4, 5],
    [0, 2, 9, 10, 11, 99, 100, 1000], // sorted as text these come out in another order
    [0, 2 ** 31 - 1, 2 ** 31, 2 ** 32 - 1, 2 ** 32, 2 ** 32 + 1, MAX - 1, MAX],
    Array.from({ length: 40 }, (_, i) => i),
  ])
  const l = list(rand, 1 + R(rand, 24), () => pick(rand, pool))
  const how = R(rand, 5) // any order twice as often, rising, falling, all equal
  if (how === 2) l.sort((a, b) => a - b)
  if (how === 3) l.sort((a, b) => b - a)
  return how === 4 ? l.map(() => l[0]) : l
}
