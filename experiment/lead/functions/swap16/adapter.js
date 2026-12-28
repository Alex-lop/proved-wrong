const original = require('./original.js');
exports.run = (input) => {
  try {
    return { some: original.call(input.slice()) };
  } catch (e) {
    if (e.message !== 'Buffer size must be a multiple of 16-bits') throw e;
    return null;
  }
};
