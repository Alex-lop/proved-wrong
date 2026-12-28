const { ord } = require('./original.js');

// List Char is a JSON array of one-character strings.
exports.run = (input) => ord(input.join(''));
