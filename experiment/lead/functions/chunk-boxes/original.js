/*
 * Source: https://github.com/jashkenas/underscore/blob/6b47c22d0271cc166391de342a71b024a609a48c/modules/chunk.js
 * Repo: jashkenas/underscore
 * Commit: 6b47c22d0271cc166391de342a71b024a609a48c
 * Path: modules/chunk.js, function at lines 5-13 (the whole upstream file follows, unchanged)
 * Licence: MIT, see LICENSE
 * Copyright (c) 2009-2022 Jeremy Ashkenas, Julian Gonggrijp, and DocumentCloud and Investigative Reporters & Editors
 * Helper files copied unchanged from the same commit: _setup.js (modules/_setup.js)
 */
import { slice } from './_setup.js';

// Chunk a single array into multiple arrays, each containing `count` or fewer
// items.
export default function chunk(array, count) {
  if (count == null || count < 1) return [];
  var result = [];
  var i = 0, length = array.length;
  while (i < length) {
    result.push(slice.call(array, i, i += count));
  }
  return result;
}
