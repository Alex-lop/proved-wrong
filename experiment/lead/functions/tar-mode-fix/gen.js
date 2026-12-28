// gen(rand) -> [mode, [isDir, portable]]
exports.valid = x => Array.isArray(x) && x.length === 2 && Number.isSafeInteger(x[0]) && x[0] >= 0 &&
  Array.isArray(x[1]) && x[1].length === 2 && x[1].every(b => typeof b === 'boolean')
exports.gen = rand => {
  const int = n => Math.min(n - 1, Math.floor(rand() * n))
  const pick = a => a[int(a.length)]
  const k = rand()
  let mode
  if (k < 0.15) mode = int(8)                                         // tiny
  else if (k < 0.5) mode = int(512)                                   // rwxrwxrwx
  else if (k < 0.65) mode = int(4096)                                 // with setuid, setgid, sticky
  else if (k < 0.75) mode = pick([0o40000, 0o100000, 0o120000]) + int(4096) // real stat modes: folder, file, link
  else if (k < 0.85) mode = 2 ** int(53)                              // one bit
  else if (k < 0.95) mode = Math.max(0, pick([0o777, 0o7777, 65535, 2 ** 31, 2 ** 32, 2 ** 52]) + int(3) - 1)
  else mode = Number.MAX_SAFE_INTEGER - int(5000)
  return [mode, [rand() < 0.5, rand() < 0.5]]
}
