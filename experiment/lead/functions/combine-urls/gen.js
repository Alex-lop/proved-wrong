// gen(rand) -> [base, path]. Every pair of well-formed strings is valid.
const pick = (rand, a) => a[Math.min(a.length - 1, Math.floor(rand() * a.length))]
const many = (n, f) => Array.from({ length: n }, f)
const int = (rand, lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)))

const BASE = ['', '', 'https://bank.com', 'https://bank.com', 'https://a.com:80/api', 'http://', 'https:', '/api/v1', '/api//v1', 'a', '\\', 'https://a.com?x=1', 'https://a.com#h', '/ ', '/\t', 'é', '😀']
const PATH = ['', 'login', 'login', 'users/7', 'users//7/', 'evil.com', 'https://evil.com', '?q=1', '#h', '..', '.', ' ', 'a\\b', 'a\n/b', 'é', '😀']
// \v \f and the non-breaking space are not on the list the original drops
const LEAD = ['/', '/', '\\', '\t', '\n', '\r', '\v', '\f', ' ', '\xa0']

export function gen (rand) {
  const str = (n, set) => many(n, () => pick(rand, set)).join('')
  if (rand() < 0.5) return [str(int(rand, 0, 3), ['/', '/', 'a', '\\']), str(int(rand, 0, 3), ['/', '/', 'a', '\\', '\n'])]
  const base = pick(rand, BASE) + '/'.repeat(pick(rand, [0, 0, 1, 1, 2, 3, 6]))
  const lead = rand() < 0.5 ? '/'.repeat(int(rand, 0, 4)) : str(int(rand, 1, 5), LEAD)
  return [base, rand() < 0.1 ? '' : lead + pick(rand, PATH)]
}

export const valid = (input) => Array.isArray(input) && input.length === 2 && input.every((s) => typeof s === 'string' && s.isWellFormed())
