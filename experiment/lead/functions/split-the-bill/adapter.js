import currency from './original.js'
// + 0 turns -0 into 0, which JSON and Lean's Int can't tell apart. The original has no documented throw here, so nothing is caught.
export function run([cents, count]) {
  return currency(cents, { fromCents: true }).distribute(count).map((c) => c.intValue + 0)
}
