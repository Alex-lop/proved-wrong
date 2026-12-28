const { lcfirst } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out.
exports.run = (input) => [...lcfirst(input.join(''))];
