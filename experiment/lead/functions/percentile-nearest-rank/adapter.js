import percentile from './original.js';

// undefined (no answer) becomes null. It documents no error, so nothing is caught: a crash must not look like "no answer".
export function run(input) {
  const y = percentile(input[0], input[1]);
  return y === undefined ? null : { some: y };
}
