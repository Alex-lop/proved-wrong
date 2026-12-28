import convertAllRanges from './original.js';

// It documents no error, so nothing is caught: a crash must not look like an answer.
export function run(input) {
  return convertAllRanges([`${input[0]}-${input[1]}`])[0].split(',').map(Number);
}
