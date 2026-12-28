// Our code, not the original. rand() gives a number from 0 to 1 (seeded by the caller).
const R = (rand, n) => Math.min(n - 1, Math.floor(rand() * n)) // 0 .. n-1, also when rand() is exactly 1
const pick = (rand, a) => a[R(rand, a.length)]
const list = (rand, n, f) => Array.from({ length: n }, (_, i) => f(i))
const MAX = Number.MAX_SAFE_INTEGER // 2^53 - 1
const isList = (l) => Array.isArray(l) && l.every((n) => Number.isInteger(n) && n >= 0 && n < 2 ** 53)

export const valid = (x) => Array.isArray(x) && x.length === 2 && x.every(isList)

export const gen = (rand) => {
  if (rand() < 0.5) return [0, 1].map(() => list(rand, R(rand, 4), () => R(rand, 4)))
  const pool = pick(rand, [
    [0, 1, 2],
    [0, 1, 10, 100, 99, 9, 11],
    [0, 1, 2 ** 31 - 1, 2 ** 31, 2 ** 32 - 1, 2 ** 32, 2 ** 32 + 1, MAX - 1, MAX],
    Array.from({ length: 30 }, (_, i) => i),
  ])
  const l = list(rand, R(rand, 13), () => pick(rand, pool))
  const how = R(rand, 5) // nothing blocked, all blocked, first or last blocked, any, long with repeats
  const blocked = how === 0 ? [] : how === 1 ? [...new Set(l)].reverse()
    : how === 2 ? (l.length ? [pick(rand, [l[0], l[l.length - 1]])] : [0])
    : list(rand, how === 3 ? 1 + R(rand, 3) : 4 + R(rand, 9), () => pick(rand, pool))
  return [l, blocked]
}
