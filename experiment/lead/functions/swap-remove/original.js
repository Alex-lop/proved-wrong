/*
 * Source: https://github.com/mafintosh/unordered-array-remove/blob/042b0d664b0b1a73c41e084998caad0df29d25a1/index.js
 * Repo: mafintosh/unordered-array-remove
 * Commit: 042b0d664b0b1a73c41e084998caad0df29d25a1
 * Path: index.js, function at lines 1-12 (the whole upstream file follows, unchanged)
 * Licence: MIT, see LICENSE
 * Copyright (c) 2015 Mathias Buus
 */
module.exports = remove

function remove (arr, i) {
  if (i >= arr.length || i < 0) return
  var last = arr.pop()
  if (i < arr.length) {
    var tmp = arr[i]
    arr[i] = last
    return tmp
  }
  return last
}
