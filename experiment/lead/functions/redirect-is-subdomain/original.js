/*
 * follow-redirects isSubdomain: may this site see your login?
 * Repo:      https://github.com/follow-redirects/follow-redirects
 * Commit:    0130c9ab9296132408319cf53b5e6bd47c055510
 * Path:      index.js, lines 686-694
 * Licence:   MIT (full text in ./LICENSE)
 * Copyright 2014–present Olivier Lalonde <olalonde@gmail.com>, James Talmage <james@talmage.io>, Ruben Verborgh
 * The code below is the original, unchanged. Every line that is ours is marked "added by us".
 */
var assert = function (ok) { if (!ok) throw new Error('assertion failed'); }; // added by us: stands in for Node's require("assert"), never fires on strings
function isSubdomain(subdomain, domain) {
  assert(isString(subdomain) && isString(domain));
  var dot = subdomain.length - domain.length - 1;
  return dot > 0 && subdomain[dot] === "." && subdomain.endsWith(domain);
}

function isString(value) {
  return typeof value === "string" || value instanceof String;
}
module.exports = { isSubdomain }; // added by us
