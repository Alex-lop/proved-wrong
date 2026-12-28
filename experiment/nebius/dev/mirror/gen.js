const C = ['a', 'b', '\u0085', '\u2028', '\u2029', '\r', '\n', '\u000b', '\u001e'];
export const gen = (r) => Array.from({ length: Math.floor(r() * 6) }, () => C[Math.floor(r() * C.length)]);
