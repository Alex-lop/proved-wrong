import { updateIOUOwnerAndTotal } from './original.js'
// Both currencies are always "USD". Nothing is caught: a crash must not look like an answer.
export function run([[ownerAccountID, [managerID, total]], [actorAccountID, [amount, isDeleting]]]) {
  const r = updateIOUOwnerAndTotal({ ownerAccountID, managerID, total, currency: 'USD' }, actorAccountID, amount, 'USD', isDeleting)
  return [r.ownerAccountID, [r.managerID, [r.total, r.hasOutstandingIOU]]]
}
