/*
 * Repo:      https://github.com/locutusjs/locutus
 * Commit:    0f8ed0e29dd1d8073a718d4c2226a330eb9c4e46
 * Path:      src/php/strings/addslashes.ts (TypeScript source, lines 1 to 17)
 * Package:   npm locutus 3.0.36, file php/strings/addslashes.js (the code below, unchanged)
 * Licence:   MIT, see LICENSE
 * Copyright (c) 2007-2024 Kevin van Zonneveld (https://kvz.io) and Contributors (https://locutus.io/authors)
 */
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.addslashes = addslashes;
function addslashes(str) {
    //      discuss at: https://locutus.io/php/addslashes/
    // parity verified: PHP 8.3
    //     original by: Kevin van Zonneveld (https://kvz.io)
    //     improved by: Ates Goral (https://magnetiq.com)
    //     improved by: marrtins
    //     improved by: Nate
    //     improved by: Onno Marsman (https://twitter.com/onnomarsman)
    //     improved by: Brett Zamir (https://brett-zamir.me)
    //     improved by: Oskar Larsson Högfeldt (https://oskar.pm)
    //        input by: Denny Wardhana
    //       example 1: addslashes("kevin's birthday")
    //       returns 1: "kevin\\'s birthday"
    // biome-ignore lint/suspicious/noControlCharactersInRegex: null byte escaping is intentional
    return (str + '').replace(/[\\"']/g, '\\$&').replace(/\u0000/g, '\\0');
}
