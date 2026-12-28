const { pathMatch } = require('./original.js')
exports.run = ([page, cookiePath]) => {
  try { return pathMatch(page, cookiePath) } catch { return null }
}
