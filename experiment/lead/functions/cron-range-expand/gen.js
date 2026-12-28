// Input: [a, b], the range "a-b". Valid when both are at most 59, the largest value any cron field allows.
export const valid = ([a, b]) => a <= 59 && b <= 59
export const gen = (rand) => {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1))
  const pick = (a) => a[int(0, a.length - 1)]
  if (rand() < 0.5) return [int(0, 3), int(0, 3)]
  const end = () => (rand() < 0.5 ? int(0, 59) : pick([0, 1, 5, 6, 7, 9, 10, 11, 12, 19, 20, 22, 23, 31, 58, 59]))
  const a = end()
  return [a, pick([end, end, end, () => a, () => Math.min(59, a + 1), () => Math.max(0, a - 1)])()]
}
