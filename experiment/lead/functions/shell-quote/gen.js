// gen(rand) -> one List String. Every list of well-formed strings is valid.
const pick = (rand, a) => a[Math.min(a.length - 1, Math.floor(rand() * a.length))]
const many = (rand, n, f) => Array.from({ length: n }, f)
const int = (rand, lo, hi) => Math.min(hi, lo + Math.floor(rand() * (hi - lo + 1)))

const TINY = ['a', 'C', ':', ' ', "'", '"', '\\', '$', '!', '~']
const SPECIAL = [...'#!"$&\'()*,:;<=>?@[\\]^`{|}']
const PLAIN = [...'abzACZ019-_./+%~']
// what JS \s does and does not call a space, and characters outside the 16-bit range
const ODD = ['\t', '\n', '\r', '\v', '\f', '\0', '\x7f', '\x85', '\xa0', '\u180e', '\u2003', '\u200b', '\u2028', '\u3000', '\ufeff', 'é', '😀', ' ', "'", '$', 'a', ':']
const WORDS = ['', '-rf', '~', '~/x', 'my photos', "it's", "it's!", "it's $HOME", 'hi; rm -rf ~', '$(whoami)', '`id`', 'C:=x', 'C:\\dir', 'a:b', 'ab:=c', 'C::', '1:*', 'z:|z:|', "''", '\\', "\\'", '&&', '*', '>out', '{a,b}', '#x', 'a=b', '$1', '$&']

exports.gen = function gen (rand) {
  const str = (n, set) => many(rand, n, () => pick(rand, set)).join('')
  if (rand() < 0.5) return many(rand, int(rand, 0, 3), () => str(int(rand, 0, 3), TINY))
  return many(rand, int(rand, 1, 5), () => {
    const r = rand()
    if (r < 0.3) return pick(rand, WORDS)
    if (r < 0.5) return str(int(rand, 1, 8), SPECIAL.concat(PLAIN))
    if (r < 0.65) return str(int(rand, 1, 8), SPECIAL.filter((c) => !'\'"\\'.includes(c)).concat(PLAIN)) // unquoted path
    if (r < 0.75) return pick(rand, PLAIN) + ':' + pick(rand, SPECIAL) + str(int(rand, 0, 3), PLAIN) // drive letter
    if (r < 0.85) return str(int(rand, 1, 8), ["'", '"', '\\', '$', '`', '!', ' ', 'a']) // double-quoted path
    if (r < 0.93) return str(int(rand, 1, 5), ODD)
    return pick(rand, WORDS) + pick(rand, ['', ' ', "'"]) + pick(rand, WORDS)
  })
}

exports.valid = (input) => Array.isArray(input) && input.every((s) => typeof s === 'string' && s.isWellFormed())
