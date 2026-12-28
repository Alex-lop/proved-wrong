/*
 * superagent cleanHeader: drop secrets when a redirect leaves the site
 * Repo:      https://github.com/forwardemail/superagent
 * Commit:    d26bf6ae1a181a00dc71b756d03e8120b92207c4
 * Path:      src/utils.js, lines 80-92
 * Licence:   MIT (full text in ./LICENSE)
 * Copyright (c) 2014-2016 TJ Holowaychuk <tj@vision-media.ca>
 * The code below is the original, unchanged. Every line that is ours is marked "added by us".
 */
exports.cleanHeader = (header, changesOrigin) => {
  delete header['content-type'];
  delete header['content-length'];
  delete header['transfer-encoding'];
  delete header.host;
  // secuirty
  if (changesOrigin) {
    delete header.authorization;
    delete header.cookie;
  }

  return header;
};
