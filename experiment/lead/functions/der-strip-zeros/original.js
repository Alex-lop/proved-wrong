// Source: https://github.com/indutny/elliptic
// Commit: 9b77436a59cc35eccf4ffb848259c8762a492ee7
// File: lib/elliptic/ec/signature.js, lines 61-71
// Licence: MIT (see LICENSE)
// Copyright Fedor Indutny, 2014.
// Everything below is the original code, unchanged, except the last line.

function rmPadding(buf) {
  var i = 0;
  var len = buf.length - 1;
  while (!buf[i] && !(buf[i + 1] & 0x80) && i < len) {
    i++;
  }
  if (i === 0) {
    return buf;
  }
  return buf.slice(i);
}

module.exports = rmPadding; // added by us
