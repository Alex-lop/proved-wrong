/*
 * Repo:      https://github.com/locutusjs/locutus
 * Commit:    0f8ed0e29dd1d8073a718d4c2226a330eb9c4e46
 * Path:      src/php/strings/quotemeta.ts (TypeScript source, lines 1 to 9)
 * Package:   npm locutus 3.0.36, file php/strings/quotemeta.js (the code below, unchanged)
 * Licence:   MIT, see LICENSE
 * Copyright (c) 2007-2024 Kevin van Zonneveld (https://kvz.io) and Contributors (https://locutus.io/authors)
 */
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.quotemeta = quotemeta;
function quotemeta(str) {
    //      discuss at: https://locutus.io/php/quotemeta/
    // parity verified: PHP 8.3
    //     original by: Paulo Freitas
    //       example 1: quotemeta(". + * ? ^ ( $ )")
    //       returns 1: '\\. \\+ \\* \\? \\^ \\( \\$ \\)'
    return (str + '').replace(/([.\\+*?[^\]$()])/g, '\\$1');
}
