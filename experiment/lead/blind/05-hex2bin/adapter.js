const { hex2bin } = require('./original.js');

// List Char is a JSON array of one-character strings, in and out. false -> none, a string -> some.
exports.run = (input) => {
  const out = hex2bin(input.join(''));
  return out === false ? null : { some: [...out] };
};
