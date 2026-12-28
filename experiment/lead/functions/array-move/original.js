/*
 * Source: https://github.com/sindresorhus/array-move/blob/eb93aa311a97bb9b40e96440e05c9121021c9130/index.js
 * Repo: sindresorhus/array-move
 * Commit: eb93aa311a97bb9b40e96440e05c9121021c9130
 * Path: index.js, function at lines 1-16 (the whole upstream file follows, unchanged)
 * Licence: MIT, see LICENSE
 * Copyright (c) Sindre Sorhus <sindresorhus@gmail.com> (https://sindresorhus.com)
 */
export function arrayMoveMutable(array, fromIndex, toIndex) {
	const startIndex = fromIndex < 0 ? array.length + fromIndex : fromIndex;

	if (startIndex >= 0 && startIndex < array.length) {
		const endIndex = toIndex < 0 ? array.length + toIndex : toIndex;

		const [item] = array.splice(fromIndex, 1);
		array.splice(endIndex, 0, item);
	}
}

export function arrayMoveImmutable(array, fromIndex, toIndex) {
	const newArray = [...array];
	arrayMoveMutable(newArray, fromIndex, toIndex);
	return newArray;
}
