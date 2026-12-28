// Source:    https://github.com/markdown-it/markdown-it
// Commit:    0fe7ccb4b7f30236fb05f623be6924961d296d3d
// Path:      lib/rules_block/table.mjs, lines 20-53
// Licence:   MIT (full text in LICENSE)
// Copyright (c) 2014 Vitaly Puzrin, Alex Kocharin.
// The code below is copied unchanged.

function escapedSplit (str) {
  const result = []
  const max = str.length

  let pos = 0
  let ch = str.charCodeAt(pos)
  let isEscaped = false
  let lastPos = 0
  let current = ''

  while (pos < max) {
    if (ch === 0x7c/* | */) {
      if (!isEscaped) {
        // pipe separating cells, '|'
        result.push(current + str.substring(lastPos, pos))
        current = ''
        lastPos = pos + 1
      } else {
        // escaped pipe, '\|'
        current += str.substring(lastPos, pos - 1)
        lastPos = pos
      }
    }

    isEscaped = (ch === 0x5c/* \ */)
    pos++

    ch = str.charCodeAt(pos)
  }

  result.push(current + str.substring(lastPos))

  return result
}
export { escapedSplit } // added by us
