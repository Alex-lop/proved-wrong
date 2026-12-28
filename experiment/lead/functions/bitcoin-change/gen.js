// Our code, not the original. rand() gives a number from 0 to 1 (seeded by the caller).
const R = (rand, n) => Math.min(n - 1, Math.floor(rand() * n)) // 0 .. n-1, also when rand() is exactly 1
const pick = (rand, a) => a[R(rand, a.length)]
const list = (rand, n, f) => Array.from({ length: n }, () => f())
const sum = (l) => l.reduce((a, b) => a + b, 0)
const MAX = Number.MAX_SAFE_INTEGER // 2^53 - 1
const isNat = (n) => Number.isInteger(n) && n >= 0 && n <= MAX
// fee for the transaction with one more output, as the original counts it: 10 + 148 per coin + 34 per output
const feeWithChange = (coins, pays, rate) => rate * (10 + 148 * coins.length + 34 * (pays.length + 1))

// The fee needs no limit of its own: once payments + fee reach 2^53 they are more than the coins, also after rounding, so no change is added.
// The comparisons are exact in doubles: a sum of whole numbers that reaches 2^53 can't be rounded back below it.
export const valid = ([coins, [payments, feeRate]]) =>
  isNat(feeRate) && coins.every(isNat) && payments.every(isNat) && sum(coins) <= MAX && sum(payments) <= MAX

export const gen = (rand) => {
  const tiny = rand() < 0.5
  let rate = pick(rand, tiny ? [0, 0, 1, 2] : [0, 1, 1, 2, 10, 250, 1000, 1000000])
  const pool = pick(rand, tiny ? [[0, 1, 2, 3], [0, 100, 192, 500]] : [[0, 1], [0, 546, 5000, 9625], [1, 1000, 100000, 99999999, 100000000]])
  const coins = list(rand, R(rand, tiny ? 4 : 11), () => pick(rand, pool))
  const pays = list(rand, R(rand, tiny ? 4 : 11), () => pick(rand, pool))
  const how = R(rand, tiny ? 3 : 6)
  if (how === 3 && pays.length) pays[0] = MAX - sum(pays.slice(1)) - feeWithChange(coins, pays, rate) // payments + fee add up to 2^53 - 1
  if (how === 5) { // the largest payments, and now and then a fee far beyond 2^53
    if (pays.length) pays[0] = MAX - sum(pays.slice(1))
    rate = pick(rand, [rate, 2 ** 46, 2 ** 52, MAX])
  }
  if (coins.length) {
    const rest = sum(coins.slice(1)), need = sum(pays) + feeWithChange(coins, pays, rate)
    // leftover right at the limit for a change output (148 * rate), at zero, or far above it
    if (how === 1) coins[0] = Math.max(0, need + 148 * rate + pick(rand, [-1, 0, 1, 2]) - rest)
    if (how === 2) coins[0] = Math.max(0, need - pick(rand, [0, 1, 34 * rate, 34 * rate + 1]) - rest)
    if (how >= 3) coins[0] = MAX - rest // coins add up to the largest valid sum
  }
  return [coins, [pays, rate]]
}
