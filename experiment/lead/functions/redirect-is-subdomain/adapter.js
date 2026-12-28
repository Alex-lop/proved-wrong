const { isSubdomain } = require('./original.js');

exports.run = (input) => {
  try {
    return isSubdomain(input[0], input[1]);
  } catch {
    return null;
  }
};
