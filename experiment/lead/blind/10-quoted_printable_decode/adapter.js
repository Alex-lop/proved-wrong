const { quoted_printable_decode } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out.
exports.run = (input) => [...quoted_printable_decode(input.join(''))];
