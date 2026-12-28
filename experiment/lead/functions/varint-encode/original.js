// Source: https://github.com/protobufjs/protobuf.js
// Commit: 798b4c942cca81a7ae0a2694f28ecd2985d386c9
// File: src/writer.js, lines 134-141
// Licence: BSD-3-Clause (see LICENSE)
// Copyright (c) 2016, Daniel Wirtz  All rights reserved.
// Everything below is the original code, unchanged, except the last line.

function writeVarint32(val, buf, pos) {
    while (val > 127) {
        buf[pos++] = val & 127 | 128;
        val >>>= 7;
    }
    buf[pos] = val;
    return pos + 1;
}

module.exports = writeVarint32; // added by us
