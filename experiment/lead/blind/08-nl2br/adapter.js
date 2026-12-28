const { nl2br } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out.
exports.run = ([str, isXhtml]) => [...nl2br(str.join(''), isXhtml)];
