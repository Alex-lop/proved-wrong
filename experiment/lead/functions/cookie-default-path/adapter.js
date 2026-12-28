const { defaultPath } = require('./original.js');

exports.run = (input) => {
  try {
    return defaultPath(input);
  } catch {
    return null;
  }
};
