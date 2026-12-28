const original = require('./original.js');
exports.run = (input) => {
  try {
    const out = original(input);
    return { some: out === undefined ? [] : out };
  } catch (e) {
    if (e.message !== 'unable to decrypt data') throw e;
    return null;
  }
};
