// node score4.mjs : wishes met, wishes asked about and ordinary tests for each group, from runs/sNN.json and sheet.json
import { readFileSync, readdirSync, writeFileSync, mkdtempSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path";
const here = (f) => new URL(f, import.meta.url), sheetAt = ["sheet.json", "../sheet.json"].find((f) => { try { return readFileSync(here(f)); } catch {} }), S = JSON.parse(readFileSync(here(sheetAt)));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b), dir = mkdtempSync(join(tmpdir(), "score4-")), G = {}; writeFileSync(join(dir, "package.json"), '{"type":"module"}');
const runs = readdirSync(here("runs")).filter((f) => /^s\d+\.json$/.test(f)).sort().map((f) => JSON.parse(readFileSync(here("runs/" + f))));
for (const r of runs) {
  const v = S[r.task]; let fn; if (r.code) { const p = join(dir, r.name + ".js"); writeFileSync(p, r.code); const m = await import(p); fn = m[r.task] ?? m.default; }
  const go = ([a, want]) => { try { return same(fn(...structuredClone(a)), want); } catch { return false; } };
  const met = v.wants.map((w) => go(w[2])), plain = v.plain.map(go), qs = r.turns.flatMap((t) => t.asked ?? []), asked = v.wants.map((_, i) => qs.some((q) => q.points.includes(i + 1)));
  const g = (G[r.group] ??= { sessions: 0, met: 0, asked: 0, plain: 0, questions: 0, turns: 0, told: 0, task: {} }), n = (x) => x.filter(Boolean).length; g.sessions++; g.met += n(met); g.asked += n(asked); g.plain += n(plain); g.questions += qs.length; g.turns += r.turns.length; g.told += n(asked.map((a, i) => a && met[i]));
  const t = (g.task[r.task] ??= { met: 0, asked: 0, plain: 0, of: 0, wishes: v.wants.map((w) => [w[0], 0, 0]) }); t.met += n(met); t.asked += n(asked); t.plain += n(plain); t.of += met.length; met.forEach((m, i) => { t.wishes[i][1] += m; t.wishes[i][2] += asked[i]; });
}
for (const k of ["none", "plain", "ours", "both"]) { const g = G[k]; if (!g) continue; console.log(`${k.padEnd(6)} ${g.sessions} sessions: wishes met ${g.met}, asked about ${g.asked} (and then met ${g.told}), ordinary tests ${g.plain}, questions ${(g.questions / g.sessions).toFixed(1)} a session`);
  for (const [t, x] of Object.entries(g.task).sort()) console.log(`   ${t}: met ${x.met} of ${x.of}, asked ${x.asked}, ordinary ${x.plain} | ` + x.wishes.map((w) => `${w[0]} ${w[1]}/${w[2]}`).join("; ")); }
