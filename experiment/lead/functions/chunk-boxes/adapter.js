import chunk from './original.js'
// chunk documents no error, so nothing is caught: a crash must not look like an answer.
export const run = ([list, count]) => chunk(list, count)
