/*
 * Repo:      https://github.com/locutusjs/locutus
 * Commit:    0f8ed0e29dd1d8073a718d4c2226a330eb9c4e46
 * Path:      src/php/strings/chunk_split.ts (TypeScript source, lines 1 to 22)
 * Package:   npm locutus 3.0.36, file php/strings/chunk_split.js (the code below, unchanged)
 * Licence:   MIT, see LICENSE
 * Copyright (c) 2007-2024 Kevin van Zonneveld (https://kvz.io) and Contributors (https://locutus.io/authors)
 */
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.chunk_split = chunk_split;
function chunk_split(body, chunklen, end) {
    //      discuss at: https://locutus.io/php/chunk_split/
    // parity verified: PHP 8.3
    //     original by: Paulo Freitas
    //        input by: Brett Zamir (https://brett-zamir.me)
    //     bugfixed by: Kevin van Zonneveld (https://kvz.io)
    //     improved by: Theriault (https://github.com/Theriault)
    //       example 1: chunk_split('Hello world!', 1, '*')
    //       returns 1: 'H*e*l*l*o* *w*o*r*l*d*!*'
    //       example 2: chunk_split('Hello world!', 10, '*')
    //       returns 2: 'Hello worl*d!*'
    const parsedChunklen = Number.parseInt(String(chunklen ?? 76), 10) || 76;
    const splitEnd = end || '\r\n';
    if (parsedChunklen < 1) {
        return false;
    }
    const chunks = body.match(new RegExp(`.{0,${parsedChunklen}}`, 'g')) ?? [];
    return chunks.join(splitEnd);
}
