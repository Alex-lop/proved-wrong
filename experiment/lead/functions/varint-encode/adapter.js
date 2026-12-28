const original = require('./original.js');
exports.run = (input) => {
  const bytes = [];
  original(input, bytes, 0);
  return bytes;
};
