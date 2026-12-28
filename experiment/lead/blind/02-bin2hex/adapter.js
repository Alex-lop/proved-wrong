const { bin2hex } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out.
exports.run = (input) => [...bin2hex(input.join(''))];
