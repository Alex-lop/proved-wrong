/*
 * tough-cookie defaultPath: which pages get your cookie?
 * Repo:      https://github.com/salesforce/tough-cookie
 * Commit:    cacbc37936bd4824693d885e1e65dca626ed3c8c
 * Path:      lib/cookie.js, lines 405-426
 * Licence:   BSD-3-Clause (full text in ./LICENSE)
 * Copyright (c) 2015, Salesforce.com, Inc. All rights reserved. (the header of lib/cookie.js says 2015-2020)
 * The code below is the original, unchanged. Every line that is ours is marked "added by us".
 */
function defaultPath(path) {
  // "2. If the uri-path is empty or if the first character of the uri-path is not
  // a %x2F ("/") character, output %x2F ("/") and skip the remaining steps.
  if (!path || path.substr(0, 1) !== "/") {
    return "/";
  }

  // "3. If the uri-path contains no more than one %x2F ("/") character, output
  // %x2F ("/") and skip the remaining step."
  if (path === "/") {
    return path;
  }

  const rightSlash = path.lastIndexOf("/");
  if (rightSlash === 0) {
    return "/";
  }

  // "4. Output the characters of the uri-path from the first character up to,
  // but not including, the right-most %x2F ("/")."
  return path.slice(0, rightSlash);
}
module.exports = { defaultPath }; // added by us
