// node score.mjs : the hidden tests of sheet.json on every function that was written
import { readFileSync, existsSync } from "node:fs"; const S = JSON.parse(readFileSync(new URL("sheet.json", import.meta.url)));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
for (const [t, v] of Object.entries(S)) for (const arm of ["none", "line"]) {
  const f = `./functions/${t}-${arm}.js`; if (!existsSync(new URL(f, import.meta.url))) { console.log(t, arm, "no function"); continue; }
  const m = await import(f), fn = m[t] ?? m.default, go = ([a, want]) => { let r; try { r = fn(...a); } catch (e) { r = "throws " + e.message; } return [same(r, want), r]; };
  const w = v.wants.map(([p, , c]) => [p, ...go(c), c]), p = v.plain.map(go);
  console.log(`${t} ${arm}: points ${w.filter((x) => x[1]).length} of ${w.length}, plain ${p.filter((x) => x[0]).length} of ${p.length}`); for (const [name, ok, r, c] of w) console.log(`   ${ok ? "ok  " : "MISS"} ${name}: ${JSON.stringify(c[0])} gave ${JSON.stringify(r)}, wanted ${JSON.stringify(c[1])}`);
}
