const original = require('./original.js');
exports.run = (input) => {
  try { return original.check(input); } catch { return null; }
};
