/*
 * Source: https://github.com/jonschlinkert/arr-diff/blob/ea84b7d68a26c29bd9c8715879f6714a0986752f/index.js
 * Repo: jonschlinkert/arr-diff
 * Commit: ea84b7d68a26c29bd9c8715879f6714a0986752f
 * Path: index.js, function at lines 10-47 (the whole upstream file follows, unchanged)
 * Licence: MIT, see LICENSE
 * Copyright (c) 2014-2017, Jon Schlinkert
 */
/*!
 * arr-diff <https://github.com/jonschlinkert/arr-diff>
 *
 * Copyright (c) 2014-2017, Jon Schlinkert.
 * Released under the MIT License.
 */

'use strict';

module.exports = function diff(arr/*, arrays*/) {
  var len = arguments.length;
  var idx = 0;
  while (++idx < len) {
    arr = diffArray(arr, arguments[idx]);
  }
  return arr;
};

function diffArray(one, two) {
  if (!Array.isArray(two)) {
    return one.slice();
  }

  var tlen = two.length
  var olen = one.length;
  var idx = -1;
  var arr = [];

  while (++idx < olen) {
    var ele = one[idx];

    var hasEle = false;
    for (var i = 0; i < tlen; i++) {
      var val = two[i];

      if (ele === val) {
        hasEle = true;
        break;
      }
    }

    if (hasEle === false) {
      arr.push(ele);
    }
  }
  return arr;
}
