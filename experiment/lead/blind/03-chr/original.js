/*
 * Repo:      https://github.com/locutusjs/locutus
 * Commit:    0f8ed0e29dd1d8073a718d4c2226a330eb9c4e46
 * Path:      src/php/strings/chr.ts (TypeScript source, lines 1 to 20)
 * Package:   npm locutus 3.0.36, file php/strings/chr.js (the code below, unchanged)
 * Licence:   MIT, see LICENSE
 * Copyright (c) 2007-2024 Kevin van Zonneveld (https://kvz.io) and Contributors (https://locutus.io/authors)
 */
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.chr = chr;
function chr(codePt) {
    //      discuss at: https://locutus.io/php/chr/
    // parity verified: PHP 8.3
    //     original by: Kevin van Zonneveld (https://kvz.io)
    //     improved by: Brett Zamir (https://brett-zamir.me)
    //          note 1: Unlike PHP (which wraps at 256), this implementation
    //          note 1: supports Unicode code points beyond 255 using surrogates
    //       example 1: chr(75) === 'K'
    //       returns 1: true
    if (codePt > 0xffff) {
        // Create a four-byte string (length 2) since this code point is high
        //   enough for the UTF-16 encoding (JavaScript internal use), to
        //   require representation with two surrogates (reserved non-characters
        //   used for building other characters; the first is "high" and the next "low")
        codePt -= 0x10000;
        return String.fromCharCode(0xd800 + (codePt >> 10), 0xdc00 + (codePt & 0x3ff));
    }
    return String.fromCharCode(codePt);
}
