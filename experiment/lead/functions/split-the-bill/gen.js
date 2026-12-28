// Inputs for split-the-bill. rand() returns a number in [0, 1).
const MAX_CENTS = 9007199254740991 // 2^53 - 1
const MAX_COUNT = 100000 // our round number; 1,000,000 parts can run out of memory (512 MB)

export function valid([cents, count]) {
  return Number.isInteger(cents) && Math.abs(cents) <= MAX_CENTS
    && Number.isInteger(count) && count >= 0 && count <= MAX_COUNT
}

export function gen(rand) {
  const int = (lo, hi) => lo + Math.floor(rand() * (hi - lo + 1))
  const pick = (a) => a[int(0, a.length - 1)]
  const make = (abs, count) => [abs !== 0 && rand() < 0.5 ? -abs : abs, count]
  if (rand() < 0.5) return make(int(0, 20), int(0, 5)) // tiny
  const count = rand() < 0.1 ? int(0, 1) : int(2, 60)
  switch (int(0, 5)) {
    case 0: return make(int(0, count), count) // fewer cents than people
    case 1: return make(Math.max(0, count * int(0, 5000) + int(-1, 1)), count) // even split, or one cent off
    case 2: return make(pick([1, 10, 99, 100, 101, 999, 1000, 1001, 9999, 10000, 1000000]), count) // round prices
    case 3: return make(pick([2 ** 31, 2 ** 32, 2 ** 52]) + int(-2, 2), count) // machine limits
    case 4: return make(MAX_CENTS - int(0, 3), count) // the largest exact whole numbers
    default: return make(int(0, 1000000), count)
  }
}
