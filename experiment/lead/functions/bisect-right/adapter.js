import ascending from './ascending.js';
import bisector from './original.js';

// It documents no error, so nothing is caught: a crash must not look like an answer.
export function run(input) {
  return bisector(ascending).right(input[0], input[1]);
}
