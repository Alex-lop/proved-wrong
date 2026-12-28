// Source:    https://github.com/npm/node-semver
// Commit:    10745038c12c6f98e0079b3f28365f28bf74f8e2
// Path:      internal/identifiers.js, lines 3-22
// Licence:   ISC (full text in LICENSE)
// Copyright (c) Isaac Z. Schlueter and Contributors
// The code below is copied unchanged.

const numeric = /^[0-9]+$/
const compareIdentifiers = (a, b) => {
  if (typeof a === 'number' && typeof b === 'number') {
    return a === b ? 0 : a < b ? -1 : 1
  }

  const anum = numeric.test(a)
  const bnum = numeric.test(b)

  if (anum && bnum) {
    a = +a
    b = +b
  }

  return a === b ? 0
    : (anum && !bnum) ? -1
    : (bnum && !anum) ? 1
    : a < b ? -1
    : 1
}
export { compareIdentifiers } // added by us
