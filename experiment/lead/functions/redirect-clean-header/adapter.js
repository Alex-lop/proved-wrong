const { cleanHeader } = require('./original.js');

exports.run = (input) => {
  try {
    const [pairs, changesOrigin] = input;
    return Object.entries(cleanHeader(Object.fromEntries(pairs), changesOrigin));
  } catch {
    return null;
  }
};
