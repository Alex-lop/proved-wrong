// Input: [page, pages], page counts from 0. Valid: at most 2^53 pages, any page.
// Above that the original's counting loop can get stuck (i++ no longer changes i) and fill the memory.
const MAX = Number.MAX_SAFE_INTEGER
export const valid = ([, pages]) => pages <= 2 ** 53
export const gen = (rand) => {
  const int = (lo, hi) => lo + Math.min(hi - lo, Math.floor(rand() * (hi - lo + 1)))
  const pick = (a) => a[int(0, a.length - 1)]
  if (rand() < 0.5) { const pages = int(0, pick([9, 20])); return [int(0, Math.max(0, pages - 1)), pages] } // around the limit of 7 buttons
  const pages = pick([int(8, 60), int(8, 10000), int(8, 10 ** int(3, 15)), 10 ** int(1, 15) + int(-1, 1), MAX])
  const page = rand() < 0.1
    ? pick([pages, pages + 1, 2 * pages, MAX]) // past the last page
    : pick([int(0, 6), pages - 1 - int(0, 6), int(0, pages - 1), pages >> 1])
  return [Math.min(MAX, Math.max(0, page)), pages]
}
