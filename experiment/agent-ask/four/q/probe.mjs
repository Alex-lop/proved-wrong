// run all 12 functions of a task on each voter's input: do they return different things?
import { readFileSync, readdirSync, writeFileSync } from "node:fs"; writeFileSync("/tmp/package.json", '{"type":"module"}'); const F = {};
for (const f of readdirSync("/t/runs").filter((f) => /^s\d\d\.json$/.test(f)).sort()) { const r = JSON.parse(readFileSync("/t/runs/" + f)); writeFileSync(`/tmp/${r.name}.js`, r.code); const m = await import(`/tmp/${r.name}.js`); (F[r.task] ??= []).push(m[r.task] ?? m.default); }
const Q = JSON.parse(readFileSync("/t/q/sorted.json")), out = {};
for (const [k, q] of Object.entries(Q)) if (q.inputs?.length) out[k] = q.inputs.map((a) => { const g = {}; for (const f of F[q.task]) { let r; try { r = JSON.stringify(f(...structuredClone(a))) ?? "undefined"; } catch { r = "throws"; } g[r] = (g[r] ?? 0) + 1; } return { input: a, gave: g }; });
console.log(JSON.stringify(out, null, 1));
