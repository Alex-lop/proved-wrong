const remove = require('./original.js')
// The original changes the array in place, so it gets a copy and we report both parts.
exports.run = ([list, i]) => {
  const after = [...list]
  const removed = remove(after, i)
  return [removed === undefined ? null : { some: removed }, after]
}
