/*
 * Repo:      https://github.com/locutusjs/locutus
 * Commit:    0f8ed0e29dd1d8073a718d4c2226a330eb9c4e46
 * Path:      src/php/strings/implode.ts (TypeScript source, lines 6 to 53)
 * Package:   npm locutus 3.0.36, file php/strings/implode.js (the code below, unchanged)
 * Licence:   MIT, see LICENSE
 * Copyright (c) 2007-2024 Kevin van Zonneveld (https://kvz.io) and Contributors (https://locutus.io/authors)
 */
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.implode = implode;
function implode(...providedArgs) {
    //      discuss at: https://locutus.io/php/implode/
    // parity verified: PHP 8.3
    //     original by: Kevin van Zonneveld (https://kvz.io)
    //     improved by: Waldo Malqui Silva (https://waldo.malqui.info)
    //     improved by: Itsacon (https://www.itsacon.net/)
    //     bugfixed by: Brett Zamir (https://brett-zamir.me)
    //       example 1: implode(' ', ['Kevin', 'van', 'Zonneveld'])
    //       returns 1: 'Kevin van Zonneveld'
    //       example 2: implode(' ', {first:'Kevin', last: 'van Zonneveld'})
    //       returns 2: 'Kevin van Zonneveld'
    let retVal = '';
    let tGlue = '';
    let actualGlue = '';
    let actualPieces;
    if (providedArgs.length === 1) {
        const [glueOrPieces] = providedArgs;
        actualPieces = glueOrPieces;
    }
    else {
        const [glueOrPieces, pieces] = providedArgs;
        actualGlue = String(glueOrPieces ?? '');
        actualPieces = pieces;
    }
    if (typeof actualPieces === 'object' && actualPieces !== null) {
        if (Array.isArray(actualPieces)) {
            return actualPieces.join(actualGlue);
        }
        for (const key in actualPieces) {
            retVal += tGlue + actualPieces[key];
            tGlue = actualGlue;
        }
        return retVal;
    }
    return String(actualPieces);
}
