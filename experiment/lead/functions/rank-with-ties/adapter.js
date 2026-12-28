import rank from './original.js'
// Array.from: the original returns a Float64Array, which JSON would print as an object
export function run(values) {
  try { return Array.from(rank(values)) } catch { return null }
}
