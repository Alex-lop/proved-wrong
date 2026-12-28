// Source:    https://github.com/sindresorhus/strip-indent
// Commit:    a554228432c72f531fc93041d711399001ffffa9
// Path:      index.js, lines 1-18
// Licence:   MIT (full text in LICENSE)
// Copyright (c) Sindre Sorhus <sindresorhus@gmail.com> (https://sindresorhus.com)
// The code below is copied unchanged.

export default function stripIndent(string) {
	const match = string.match(/^[ \t]*(?=\S)/gm);

	if (!match) {
		return string;
	}

	let minIndent = Number.POSITIVE_INFINITY;
	for (const indent of match) {
		minIndent = Math.min(minIndent, indent.length);
	}

	if (minIndent === 0 || minIndent === Number.POSITIVE_INFINITY) {
		return string;
	}

	return string.replace(new RegExp(`^[ \\t]{${minIndent}}`, 'gm'), '');
}
