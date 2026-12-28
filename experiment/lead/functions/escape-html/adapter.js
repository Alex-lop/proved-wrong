const escapeHtml = require('./original.js')

exports.run = function run (input) {
  try { return escapeHtml(input) } catch { return null }
}
