// Node reads this name from its internal primordials; it is String.fromCharCode.
globalThis.StringFromCharCode = String.fromCharCode
const { check, splitHost } = require('./original.js')
exports.run = ([host, pattern]) => {
  try { return check(splitHost(host), pattern, true) } catch { return null }
}
