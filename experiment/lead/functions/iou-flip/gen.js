// Our code, not the original. rand() gives a number from 0 to 1 (seeded by the caller).
const R = (rand, n) => Math.min(n - 1, Math.floor(rand() * n)) // 0 .. n-1, also when rand() is exactly 1
const pick = (rand, a) => a[R(rand, a.length)]
const MAX = Number.MAX_SAFE_INTEGER // 2^53 - 1
const isNat = (n) => Number.isInteger(n) && n >= 0 && n <= MAX

// The sum only has to stay below 2^53 when the amount is added; a difference of two such numbers is always exact.
const adds = (ownerAccountID, actorAccountID, isDeleting) => (actorAccountID === ownerAccountID) !== isDeleting
export const valid = ([[owner, [manager, total]], [actor, [amount, isDeleting]]]) =>
  typeof isDeleting === 'boolean' && [owner, manager, total, actor, amount].every(isNat) &&
  (!adds(owner, actor, isDeleting) || total + amount <= MAX)

export const gen = (rand) => {
  const tiny = rand() < 0.5
  const ids = tiny ? [0, 1, 2] : [0, 1, 2, 7, 9, 10, 2 ** 31, 2 ** 32 + 1, MAX - 1, MAX]
  const ownerAccountID = pick(rand, ids)
  // usually two different people; now and then the same one twice
  const managerID = rand() < 0.1 ? ownerAccountID : pick(rand, ids.filter((i) => i !== ownerAccountID))
  // the owner, the manager, now and then somebody else
  const who = rand()
  const actorAccountID = who < 0.45 ? ownerAccountID : who < 0.9 ? managerID : pick(rand, ids)
  const isDeleting = rand() < 0.5
  let total, amount
  if (tiny) {
    total = R(rand, 5)
    amount = R(rand, 5)
  } else {
    total = pick(rand, [0, 1, 99, 100, 1000, R(rand, 1000001), R(rand, 1000001), 2 ** 31, 2 ** 52 - 1, MAX])
    // equal to the balance, one off, zero, unrelated, or as large as valid allows
    amount = pick(rand, [total, total + 1, Math.max(total - 1, 0), 0, R(rand, 1000001), 2 * total, MAX - total, MAX])
    amount = Math.min(amount, adds(ownerAccountID, actorAccountID, isDeleting) ? MAX - total : MAX)
  }
  return [[ownerAccountID, [managerID, total]], [actorAccountID, [amount, isDeleting]]]
}
