// node docs/check.mjs : every saved verdict the page can show, against plain arithmetic written separately from the Lean files.
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const here = f => readFileSync(new URL(f, import.meta.url), 'utf8');
const window = {}; new Function('window', here('data.js') + here('levels.js'))(window);
const { split, leap, real } = window.SAVED, run = JSON.parse(here('run.json')), count = {};
const spread = y => Math.max(...y) - Math.min(...y);
const rule = { spec2: () => true, spec3: y => spread(y) < 2, spec4: y => spread(y) < 2 && y[0] >= y[1] && y[1] >= y[2] };
for (const k in rule) {
  const saved = new Set(split.accepts[k]); count[k] = 0;
  for (let a = 0; a <= 100; a++) for (let b = 0; b <= 100 - a; b++) {
    const y = [a, b, 100 - a - b]; assert.equal(saved.has(y.join(' ')), rule[k](y), k + ' ' + y); count[k] += saved.has(y.join(' '));
  }
}
assert.deepEqual(count, { spec2: 5151, spec3: 3, spec4: 1 });
const wrong = [];
for (let y = 1900; y <= 2100; y++) {
  const says = leap.says[y - leap.first] === '1'; assert.equal(says, y % 4 === 0 && y % 100 !== 0);
  if (says !== (y % 4 === 0 && y % 100 !== 0 || y % 400 === 0)) wrong.push(y);
}
assert.deepEqual(wrong, [2000]);
assert.equal(run.program_on_100_cents_and_3_people, 'some [' + real.gives.join(', ') + ']');
assert.ok(run.round_2.reply.includes(real.source.trim())); assert.ok(run.round_1.messages[0].content.includes('Task: Split an amount of cents into n shares.'));
console.log('ok', count, 'wrong years', wrong);
