// Input: whole cents. Every whole number is valid ("arbitrary large and precise", the library's README).
// TOP is the last number whose rounded-up answer still fits exactly in a JavaScript number.
const TOP = Number.MAX_SAFE_INTEGER - 1
export const valid = () => true
export const gen = (rand) => {
  const int = (lo, hi) => lo + Math.min(hi - lo, Math.floor(rand() * (hi - lo + 1)))
  const pick = (a) => a[int(0, a.length - 1)]
  if (rand() < 0.5) return int(0, pick([9, 120, 999])) // one to three digits: the converters pad the short ones with zeros
  const near = 10 ** int(2, 15) * int(1, 9) + int(-11, 11) // both sides of a round number: carries
  return Math.min(TOP, pick([near, near, int(0, 10 ** int(3, 15)), TOP - int(0, 20)]))
}
