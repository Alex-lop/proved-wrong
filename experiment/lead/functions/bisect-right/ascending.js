/*
 * Original code, unchanged, from https://github.com/d3/d3-array
 * commit 6fda2773d31c2b3377d8b2dbd11a3e334a7cbc9e
 * src/ascending.js, lines 1-3
 * Licence: BSD-3-Clause (full text in LICENSE)
 * Copyright 2010-2020 Mike Bostock
 */
export default function(a, b) {
  return a < b ? -1 : a > b ? 1 : a >= b ? 0 : NaN;
}
