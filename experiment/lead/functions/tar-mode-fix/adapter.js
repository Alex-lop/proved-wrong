const modeFix = require('./original.js')
exports.run = ([mode, [isDir, portable]]) => {
  try { return modeFix(mode, isDir, portable) } catch { return null }
}
