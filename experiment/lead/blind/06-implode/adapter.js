const { implode } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out.
exports.run = ([separator, pieces]) => [...implode(separator.join(''), pieces.map((p) => p.join('')))];
