import { _numbers } from './original.js'
// "ellipsis" becomes null and a page number n becomes {some: n}. Array.from drops the extra DT_el property.
export const run = ([page, pages]) => Array.from(_numbers(page, pages), (b) => (b === 'ellipsis' ? null : { some: b }))
