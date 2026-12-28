import dropRepeatsWith from './original.js'
export const run = (input) => {
  try { return dropRepeatsWith((a, b) => a === b, input) } catch { return null }
}
