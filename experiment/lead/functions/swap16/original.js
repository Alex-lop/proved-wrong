// Source: https://github.com/feross/buffer
// Commit: d02bd0a30d9b0bbd0189d5a7c424b0ab165fe5ab
// File: index.js, lines 572-587
// Licence: MIT (see LICENSE)
// Copyright (c) Feross Aboukhadijeh, and other contributors.
// Everything below is the original code, unchanged, except the last line.

function swap (b, n, m) {
  const i = b[n]
  b[n] = b[m]
  b[m] = i
}

Buffer.prototype.swap16 = function swap16 () {
  const len = this.length
  if (len % 2 !== 0) {
    throw new RangeError('Buffer size must be a multiple of 16-bits')
  }
  for (let i = 0; i < len; i += 2) {
    swap(this, i, i + 1)
  }
  return this
}

module.exports = Buffer.prototype.swap16; function Buffer () {} // added by us
