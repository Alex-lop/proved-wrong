import { compareIdentifiers } from './original.js'

export function run (input) {
  try { return compareIdentifiers(input[0], input[1]) } catch { return null }
}
