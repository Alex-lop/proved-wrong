const commonPathPrefix = require('./original.js')
exports.run = (input) => {
  try { return commonPathPrefix(input, '/') } catch { return null }
}
