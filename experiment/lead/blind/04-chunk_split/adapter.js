const { chunk_split } = require('./original.js');

// List Char is a JSON array of one-character strings, a triple is [a, [b, c]]. false -> none, a string -> some.
exports.run = ([body, [chunklen, end]]) => {
  const out = chunk_split(body.join(''), chunklen, end.join(''));
  return out === false ? null : { some: [...out] };
};
