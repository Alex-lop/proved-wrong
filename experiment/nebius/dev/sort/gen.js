export const gen = (r) => Array.from({ length: Math.floor(r() * (r() < 0.5 ? 4 : 10)) }, () => Math.floor(r() * 6));
