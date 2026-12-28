// gen(rand) -> array of paths
exports.valid = x => Array.isArray(x) && x.every(s => typeof s === 'string' && s.isWellFormed())
exports.gen = rand => {
  const int = n => Math.min(n - 1, Math.floor(rand() * n))
  const pick = a => a[int(a.length)]
  const many = (n, f) => Array.from({ length: n }, f)
  if (rand() < 0.5) return many(int(4), () => many(int(4), () => pick(['/', '/', 'a', 'b'])).join('')) // 0 to 3 paths of 0 to 3 characters
  const names = ['a', 'b', 'ab', 'home', 'ann', 'anna', '', '', '.', '..', ' ', 'A', '\\', 'a\\b', 'é', 'e\u0301', '😀', '\n', '0', '00']
  const base = many(int(5), () => pick(names))
  if (rand() < 0.6) base.unshift('')                                  // leading slash
  const path = () => {
    const parts = base.slice(0, rand() < 0.7 ? base.length : int(base.length + 1))
    parts.push(...many(int(3), () => pick(names)))
    if (parts.length && rand() < 0.15) parts[int(parts.length)] = pick(names)
    if (rand() < 0.2) parts.push('')                                  // trailing slash
    return parts.join('/')
  }
  const out = many(rand() < 0.1 ? int(2) : 2 + int(4), path)
  if (out.length > 1 && rand() < 0.2) out[int(out.length)] = out[0]   // a repeat
  if (out.length && rand() < 0.05) out[int(out.length)] = ''
  return out
}
