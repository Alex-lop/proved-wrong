import { finalize } from './original.js'
// Nothing is caught: a crash must not look like an answer. The original also returns its inputs, unchanged; they're left out.
const wrap = (l) => l.map((value) => ({ value }))
export function run([coins, [payments, feeRate]]) {
  const { outputs, fee } = finalize(wrap(coins), wrap(payments), feeRate)
  return [outputs.map((o) => o.value), fee]
}
