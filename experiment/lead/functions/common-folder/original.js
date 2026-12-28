/*
 * Source: https://github.com/novemberborn/common-path-prefix/blob/ff573979a038f0946ce27498fd1e570489b8f27d/index.js
 * Repo: novemberborn/common-path-prefix
 * Commit: ff573979a038f0946ce27498fd1e570489b8f27d
 * Path: index.js, function at lines 1-33 (the whole upstream file follows, unchanged)
 * Licence: ISC, see LICENSE
 * Copyright (c) 2016, Mark Wubben
 */
'use strict'
const { sep: DEFAULT_SEPARATOR } = require('path')

const determineSeparator = paths => {
  for (const path of paths) {
    const match = /(\/|\\)/.exec(path)
    if (match !== null) return match[0]
  }

  return DEFAULT_SEPARATOR
}

module.exports = function commonPathPrefix (paths, sep = determineSeparator(paths)) {
  const [first = '', ...remaining] = paths
  if (first === '' || remaining.length === 0) return ''

  const parts = first.split(sep)

  let endOfPrefix = parts.length
  for (const path of remaining) {
    const compare = path.split(sep)
    for (let i = 0; i < endOfPrefix; i++) {
      if (compare[i] !== parts[i]) {
        endOfPrefix = i
      }
    }

    if (endOfPrefix === 0) return ''
  }

  const prefix = parts.slice(0, endOfPrefix).join(sep)
  return prefix.endsWith(sep) ? prefix : prefix + sep
}
