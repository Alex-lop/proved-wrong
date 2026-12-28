// gen(rand) -> array of whole numbers 0-255. Mostly near-signatures: a well-formed one, usually with one thing broken.
const EDGE = [0, 1, 2, 48, 127, 128, 255]
exports.valid = x => Array.isArray(x) && x.every(b => Number.isInteger(b) && b >= 0 && b <= 255)
exports.gen = rand => {
  const int = n => Math.min(n - 1, Math.floor(rand() * n))
  const pick = a => a[int(a.length)]
  const byte = () => rand() < 0.6 ? pick(EDGE) : int(256)
  const bytes = n => Array.from({ length: n }, byte)
  const sig = (r, s) => [48, 4 + r.length + s.length, 2, r.length, ...r, 2, s.length, ...s]
  // a number that is not negative and not padded
  const good = n => {
    const a = bytes(n)
    if (a[0] > 127) a[0] -= 128
    if (n > 1 && a[0] === 0 && a[1] < 128) a[1] += 128
    return a
  }
  // first bytes that decide negative / padded / fine
  const odd = n => {
    const a = bytes(n)
    a[0] = pick([0, 0, 0, 1, 127, 128, 255])
    if (n > 1) a[1] = pick([0, 1, 127, 128, 255])
    return a
  }
  const k = rand()
  if (k < 0.1) return bytes(int(4))                                   // length 0 to 3
  if (k < 0.15) return bytes(4 + int(6))                              // around the shortest allowed length, 8
  const tiny = k < 0.55
  const size = () => tiny ? 1 + int(3) : pick([1, 2, 20, 31, 32, 33, 33, 33, 34])
  let r = size(), s = size()
  if (!tiny && rand() < 0.1) { r = 1 + int(65); s = 66 - r }          // exactly 72 bytes, split anywhere
  const num = () => rand() < 0.5 ? good : odd
  const x = sig(num()(r), num()(s))
  if (rand() < 0.45) return x
  const at = pick([0, 1, 2, 3, 4 + r, 5 + r])                         // the six layout bytes
  switch (int(5)) {
    case 0: x[at] = byte(); break
    case 1: x[at] = Math.min(255, Math.max(0, x[at] + pick([-1, 1]))); break
    case 2: x[at] = 0; break
    case 3: x.push(byte()); if (rand() < 0.5) x[1]++; break           // a byte left over
    case 4: x.pop(); if (rand() < 0.5) x[1]--; break                  // a byte missing
  }
  return x
}
