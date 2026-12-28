// Input: [list, x]. Valid when the list is sorted from small to large, repeats allowed, and its numbers are below 2^53.
const MAX = Number.MAX_SAFE_INTEGER
export const valid = ([list]) => list.every((v, i) => v <= MAX && (i === 0 || list[i - 1] <= v))
export const gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1))
  const pick = (a) => a[int(0, a.length - 1)]
  const list = (lo, hi, item) => Array.from({ length: int(lo, hi) }, item).sort((a, b) => a - b)
  if (rand() < 0.5) return [list(0, 3, () => int(0, 3)), int(0, 4)]
  const item = pick([() => int(1, 4), () => int(0, 60), () => int(0, 1000000), () => pick([0, 1, 1000000, MAX])])
  const l = list(4, 40, item), v = pick(l)
  return [l, pick([v, v, l[0], l.at(-1), Math.max(0, v - 1), Math.min(MAX, v + 1), 0, MAX])]
}
