// Source: https://github.com/browserify/browserify-aes
// Commit: 85e0bd441c357b80c7523bf43656b69331de1455
// File: decrypter.js, lines 80-94
// Licence: MIT AND BSD-3-Clause (see LICENSE)
// browserify-aes contributions are Copyright (c) 2014-2017 browserify-aes contributors
// Everything below is the original code, unchanged, except the last line.

function unpad (last) {
  var padded = last[15]
  if (padded < 1 || padded > 16) {
    throw new Error('unable to decrypt data')
  }
  var i = -1
  while (++i < padded) {
    if (last[(i + (16 - padded))] !== padded) {
      throw new Error('unable to decrypt data')
    }
  }
  if (padded === 16) return

  return last.slice(0, 16 - padded)
}

module.exports = unpad; // added by us
