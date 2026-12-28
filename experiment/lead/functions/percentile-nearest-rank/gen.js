// Input: [list, percent]. Valid when every number in the list is below 2^53, in any order; the percent can be anything.
const MAX = Number.MAX_SAFE_INTEGER
export const valid = ([list]) => list.every((v) => v <= MAX)
export const gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1))
  const pick = (a) => a[int(0, a.length - 1)]
  const list = (lo, hi, item) => Array.from({ length: int(lo, hi) }, item)
  if (rand() < 0.5) return [list(0, 3, () => int(0, 3)), pick([0, 1, 33, 34, 50, 51, 66, 67, 99, 100, 101])]
  const item = pick([() => int(1, 4), () => int(0, 60), () => int(0, 1000000), () => pick([0, 1, 1000000, MAX])])
  const l = list(4, 40, item), n = l.length
  const order = int(0, 3) // 0 and 1: as made, 2: sorted, 3: sorted backwards
  if (order > 1) l.sort((a, b) => (order === 2 ? a - b : b - a))
  const edge = Math.floor((100 * int(1, n)) / n) // where the answer moves to the next item
  return [l, pick([edge, edge + 1, int(1, 100), int(1, 100), 1, 25, 50, 75, 99, 100, pick([0, 101, 1000, MAX])])]
}
