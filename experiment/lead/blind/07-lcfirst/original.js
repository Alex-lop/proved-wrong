/*
 * Repo:      https://github.com/locutusjs/locutus
 * Commit:    0f8ed0e29dd1d8073a718d4c2226a330eb9c4e46
 * Path:      src/php/strings/lcfirst.ts (TypeScript source, lines 1 to 11)
 * Package:   npm locutus 3.0.36, file php/strings/lcfirst.js (the code below, unchanged)
 * Licence:   MIT, see LICENSE
 * Copyright (c) 2007-2024 Kevin van Zonneveld (https://kvz.io) and Contributors (https://locutus.io/authors)
 */
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.lcfirst = lcfirst;
function lcfirst(str) {
    //      discuss at: https://locutus.io/php/lcfirst/
    // parity verified: PHP 8.3
    //     original by: Brett Zamir (https://brett-zamir.me)
    //       example 1: lcfirst('Kevin Van Zonneveld')
    //       returns 1: 'kevin Van Zonneveld'
    str += '';
    const f = str.charAt(0).toLowerCase();
    return f + str.substr(1);
}
