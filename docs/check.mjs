// node docs/check.mjs : every saved verdict the page can show, against plain arithmetic written separately from the Lean files.
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const here = f => readFileSync(new URL(f, import.meta.url), 'utf8');
// Every script, stylesheet and frame is loaded with the start of its own sha256, so a browser can't mix a new page with old files. After a change: node docs/check.mjs --stamp
let loaded = 0;
for (const f of ['change.js', 'runner.js', 'index.html']) { // index.html last: it loads the other two
  const now = here(f).replace(/(["'])([\w-]+\.(?:js|css|html))(\?v=\w*)?(?=\1)/g, (_, q, name) => (loaded++, `${q}${name}?v=${createHash('sha256').update(here(name)).digest('hex').slice(0, 8)}`));
  if (process.argv[2] === '--stamp') writeFileSync(new URL(f, import.meta.url), now); else assert.ok(now === here(f), f + ' loads a file that has changed since. Run: node docs/check.mjs --stamp');
}
assert.equal(loaded, 12);
const window = {}; new Function('window', here('data.js') + here('tasks-data.js') + here('levels.js'))(window);
const { split, real } = window.SAVED, run = JSON.parse(here('run.json')), count = {};
const spread = y => Math.max(...y) - Math.min(...y);
const rule = { spec2: () => true, spec3: y => spread(y) < 2, spec4: y => spread(y) < 2 && y[0] >= y[1] && y[1] >= y[2] };
for (const k in rule) {
  const saved = new Set(split.accepts[k]); count[k] = 0;
  for (let a = 0; a <= 100; a++) for (let b = 0; b <= 100 - a; b++) {
    const y = [a, b, 100 - a - b]; assert.equal(saved.has(y.join(' ')), rule[k](y), k + ' ' + y); count[k] += saved.has(y.join(' '));
  }
}
assert.deepEqual(count, { spec2: 5151, spec3: 3, spec4: 1 });
const says = window.SAVED.r38.says; assert.equal(says, '0'.repeat(511) + '1'); assert.ok(window.SAVED.r38.source.includes('some (List.replicate n tasks)') && window.SAVED.r38.source.includes('y = impl x'));
assert.equal(run.program_on_100_cents_and_3_people, 'some [' + real.gives.join(', ') + ']');
assert.ok(run.round_2.reply.includes(real.source.trim())); assert.ok(run.round_1.messages[0].content.includes('Task: Split an amount of cents into n shares.'));
const fair = JSON.parse(here('fair.json')), steps = [...here('index.html').matchAll(/data-tries="(\w+)".*?<p class="st-n[^>]*>(?:<span[^>]*>[^<]*<\/span>)?(\d+|\?)/g)];
assert.deepEqual(['code', 'spec', 'proof', 'evenly'].map(a => fair.proofpull5.runs.filter(r => r.arm === a && r.group === 'ONE PAYS ALL').length), [0, 5, 18, 0]);
assert.deepEqual(steps.map(m => [m[1].length, m[1].split('a').length - 1, m[2]]), [[100, 0, '0'], [100, 5, '5'], [100, 18, '18'], [100, 0, '?']]);
console.log('ok', count, 'one of 512 ways, steps 0 5 18 0');
