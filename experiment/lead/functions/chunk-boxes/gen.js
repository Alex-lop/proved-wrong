// Input: [list, count]. Valid when every number in the list is below 2^53; the count can be anything.
const MAX = Number.MAX_SAFE_INTEGER
export const valid = ([list]) => list.every((v) => v <= MAX)
export const gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1))
  const pick = (a) => a[int(0, a.length - 1)]
  const list = (lo, hi, item) => Array.from({ length: int(lo, hi) }, item)
  if (rand() < 0.5) return [list(0, 3, () => int(0, 2)), int(0, 4)]
  const item = pick([() => int(0, 2), () => int(0, 1000000), () => pick([0, 1, 1000000, MAX])])
  const l = list(4, 30, item), n = l.length
  return [l, pick([0, 1, 2, 3, n >> 1, n - 1, n, n + 1, int(2, n), 1000000, MAX])]
}
