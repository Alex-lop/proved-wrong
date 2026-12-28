// Source:    https://github.com/ljharb/shell-quote
// Commit:    487a9b41a7b6154d2a9c10bdffe65cf74d2c3ded
// Path:      quote.js, lines 3-19
// Licence:   MIT (full text in LICENSE)
// Copyright (c) 2013 James Halliday (mail@substack.net)
// The code below is copied unchanged.

module.exports = function quote(xs) {
	return xs.map(function (s) {
		if (s === '') {
			return '\'\'';
		}
		if (s && typeof s === 'object') {
			return s.op.replace(/(.)/g, '\\$1');
		}
		if ((/["\s\\]/).test(s) && !(/'/).test(s)) {
			return "'" + s.replace(/(['])/g, '\\$1') + "'";
		}
		if ((/["'\s]/).test(s)) {
			return '"' + s.replace(/(["\\$`!])/g, '\\$1') + '"';
		}
		return String(s).replace(/([A-Za-z]:)?([#!"$&'()*,:;<=>?@[\\\]^`{|}])/g, '$1\\$2');
	}).join(' ');
};
