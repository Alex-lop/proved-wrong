const { quoted_printable_encode } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out.
exports.run = (input) => [...quoted_printable_encode(input.join(''))];
