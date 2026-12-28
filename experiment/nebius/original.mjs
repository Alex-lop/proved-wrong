// Runs inside a container with no network. Runs the unchanged original through its adapter, and makes test inputs.
//   node original.mjs gen N SEED   -> one line per different valid input {"x","y"}
//   node original.mjs run          <- one JSON input per line on stdin, same output
// y is what the adapter returned. {"skip": reason} means "no result": that input is thrown away, never counted.
import { pathToFileURL } from 'node:url';
import { createInterface } from 'node:readline';
const load = async (f) => { const m = await import(pathToFileURL(f)); return { ...m, ...(m.default ?? {}) }; };
const { run } = await load('/work/adapter.js');
const { gen, valid = () => true } = await load('/work/gen.js');
const bad = (v) => typeof v === 'number' ? !Number.isSafeInteger(v) && 'a number JSON cannot carry exactly'
  : typeof v === 'string' ? !v.isWellFormed() && 'half of a surrogate pair'
  : v === undefined ? 'undefined' : v && typeof v === 'object' ? Object.values(v).map(bad).find(Boolean) : false;
const one = (text) => {
  const x = JSON.parse(text);
  if (!valid(JSON.parse(text))) return JSON.stringify({ x, skip: 'not a valid input' }); // never run it: some originals eat all memory
  if (bad(x)) return JSON.stringify({ x, skip: 'input: ' + bad(x) });
  try {
    const y = run(JSON.parse(text)); // a fresh copy, so an original that changes its argument cannot change x
    return JSON.stringify(bad(y) ? { x, skip: 'output: ' + bad(y) } : { x, y });
  } catch (e) { return JSON.stringify({ x, skip: 'the adapter threw: ' + String(e?.message ?? e).slice(0, 200) }); }
};
if (process.argv[2] === 'gen') {
  let s = Number(process.argv[4]) >>> 0; // mulberry32
  const rand = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const seen = new Set(), n = Number(process.argv[3]);
  for (let i = 0; i < n * 20 && seen.size < n; i++) {
    const t = JSON.stringify(gen(rand));
    if (seen.has(t) || !valid(JSON.parse(t))) continue;
    seen.add(t); console.log(one(t));
  }
} else for await (const l of createInterface({ input: process.stdin })) if (l.trim()) console.log(one(l));
