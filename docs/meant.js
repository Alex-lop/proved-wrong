/* "What did you forget to say?" Saved programs and answers come from meant-data.js (window.MEANT).
   Needs <section id="meant">. ?r=1&pick=21 replays clicks. */
(() => {
const DATA = window.MEANT;
const el = (t, c, ...kids) => { const e = document.createElement(t); if (c) e.className = c; e.append(...kids.filter(k => k != null)); return e; };
const btn = (c, text, f) => { const b = el('button', c, text); b.type = 'button'; b.onclick = f; return b; };
const spaces = s => s === '' ? '(empty)' : s.replace(/^ +| +$|  +/g, m => '␣'.repeat(m.length));
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const parse = o => { try { return JSON.parse(o); } catch { return o; } };
const money = v => typeof v !== 'number' ? String(v) : '$' + (Math.abs(v * 100 - Math.round(v * 100)) < 1e-6 ? v.toFixed(2) : v.toFixed(5).replace(/0+$/, '') + '…');
const FRIENDS = ['You', 'Ana', 'Ben', 'Cleo'];
const day = s => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s); return m ? `${+m[3]} ${['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][m[2] - 1]} ${m[1]}` : String(s); };
const lines = v => Array.isArray(v) ? v.map(x => spaces(String(x))).join('\n') : String(v);
// how each request shows its inputs and answers, and what a visitor can type
const KIND = {
  'split a full name': { things: 'names', input: a => spaces(a[0]), out: v => v && typeof v === 'object' ? `first: ${spaces(String(v.first))}\nlast: ${spaces(String(v.last))}` : String(v), fields: [['Your own name', 'text', 'Ludwig van Beethoven']], args: v => [v[0]] },
  'split a bill between friends': { things: 'bills', input: a => `${money(a[0])} between ${a[1] === 1 ? '1 person' : a[1] + ' people'}`,
    out: v => !Array.isArray(v) ? String(v) : v.length > 4 ? v.map(money).join(', ') : v.map((x, i) => `${FRIENDS[i]} ${money(x)}`).join('\n'),
    // rounding noise in the 16th digit isn't a wrong total, so compare at a hundredth of a cent
    odd: (v, a) => { const s = Array.isArray(v) ? v.reduce((t, x) => t + x, 0) : NaN; return Number.isFinite(s) && Math.abs(s - a[0]) > 1e-4 ? `adds up to ${money(+s.toFixed(4))}` : ''; },
    fields: [['The bill, in dollars', 'number', '47.50'], ['People', 'number', '3']], args: v => [+v[0], +v[1]], ok: a => a[0] >= 0 && Number.isInteger(a[1]) && a[1] > 0 && a[1] <= 50, penalty: a => (a[0] < 1 ? .5 : 0) + (a[1] > 4 ? .5 : 0) },
  'add a month to a date': { things: 'dates', input: a => `${day(a[0])}, plus one month`, out: day, fields: [['Your own date', 'date', '2026-01-31']], args: v => [v[0]] },
  'sort a list of file names': { things: 'lists', input: a => lines(a[0]), out: lines, fields: [['Your own file names, with commas between', 'text', 'img12.png, img2.png, Img3.png']], args: v => [v[0].split(',').map(s => s.trim()).filter(Boolean)], ok: a => a[0].length > 1 },
  'shorten a text to fit': { things: 'texts', input: a => `“${spaces(a[0])}”\nin ${a[1]} characters`, out: v => spaces(String(v)), fields: [['Your own text', 'text', 'Good morning everyone'], ['Characters', 'number', '10']], args: v => [v[0], +v[1]], ok: a => a[0] && a[1] > 0 && a[1] <= 500 },
};
// An ordinary input where the rule you just picked looks silly. Every answer shown is a saved one from the programs that agree with you.
const BACKFIRE = {
  'split a full name': r => { const at = n => parse(r.out[d.tests.findIndex(t => t[0] === n)]), a = at('Mary de la Cruz'), n = a.last === 'Cruz' ? 'Mary de la Cruz' : 'Dr. John Smith'; return [n, K.out(at(n))]; },
  'add a month to a date': r => { const at = x => parse(r.out[d.tests.findIndex(t => t[0] === x)]), a = at('2023-01-31'), b = at('2023-02-28');
    return a === '2023-02-28' ? ['31 January 2023, plus one month, plus one more', `${day(a)}, then ${day(b)}`] : ['31 January 2023, plus one month', `${day(a)}\nFebruary is gone`]; },
};
const root = document.getElementById('meant'), left = el('div'), right = el('div'); root.append(left, right);
const h1 = el('h2', '', 'What did you forget to say?'), lede = el('p', 'lede'), nav = el('nav', 'pick'); nav.setAttribute('aria-label', 'Requests'); h1.tabIndex = -1;
left.append(h1, lede, nav);
right.onpointermove = () => right.firstChild?.classList.remove('still'); // a new answer under a resting mouse shouldn't look picked
let d, K, live, asked;

// the input that leaves the fewest programs on average; short ones and the hand-written ones win near-ties
function next(rs = live) {
  const N = rs.reduce((s, r) => s + r.n, 0); let best = null;
  d.tests.forEach((a, j) => { const c = {}; rs.forEach(r => c[r.out[j]] = (c[r.out[j]] || 0) + r.n); const v = Object.values(c); if (v.length < 2) return;
    const s = v.reduce((t, n) => t + n * n, 0) / N / N + .004 * JSON.stringify(a).length - (j < d.hand ? .1 : 0) + (K.penalty?.(a) || 0); if (!best || s < best.s) best = { s, j, c }; });
  return best;
}
const answer = (o, a) => { const v = parse(o), odd = K.odd?.(v, a); return el('span', '', K.out(v), odd && el('em', '', '\n' + odd)); };
const flat = s => s.replace(/\n/g, ', ');
function start(x, focus) { d = x; K = KIND[d.req]; live = d.readings.slice(); asked = []; tried = null; draw(); if (focus) h1.focus({ preventScroll: true }); }
function draw(moved) {
  const total = d.programs.length, models = new Set(d.programs.map(p => p.m)).size, n = live.reduce((s, r) => s + r.n, 0);
  lede.replaceChildren('You ask AI to ', el('b', '', d.req), `. We asked ${models} AI models, ${d.asked} tries in all, and got ${total} programs that run. They don’t all do the same thing.`);
  nav.replaceChildren(...DATA.map(x => { const b = btn('', x.req, () => start(x)); b.setAttribute('aria-current', x === d); return b; }));
  { const c = nav.querySelector('[aria-current=true]'); nav.scrollLeft = c.offsetLeft - nav.offsetLeft - 18; }
  const marks = el('div', 'marks', ...d.programs.map(p => el('i', live.includes(d.readings[p.c]) ? '' : 'off'))); marks.setAttribute('aria-hidden', true);
  const q = next(), box = el('div'); box.tabIndex = -1; box.style.outline = 'none';
  const count = asked.length ? `${n} of ${total} programs agree with you${q ? ' so far' : ''}.` : `Each mark is a program. The ones that disagree with you will fall.`;
  if (q) {
    box.append(el('p', 'label', asked.length ? 'They still disagree. Which one did you mean?' : 'You didn’t say. Which one did you mean?'), el('p', 'asked', K.input(d.tests[q.j])));
    Object.entries(q.c).sort((x, y) => y[1] - x[1]).forEach(([o, k]) => { const b = btn('answer', answer(o, d.tests[q.j]), () => { asked.push([q.j, o]); live = live.filter(r => r.out[q.j] === o); draw(true); }); b.append(el('small', '', plural(k, 'program'))); box.append(b); });
    box.append(marks, el('p', 'note', count));
  } else end(box, live[0], n, total, marks);
  box.classList.add('still'); right.replaceChildren(box, tryBox());
  if (moved) box.focus({ preventScroll: true });
}
function end(box, r, n, total, marks) {
  const mine = o => asked.every(([j, a]) => o[j] === a), fresh = r.say ? r.say.fresh : [], good = fresh.filter(mine), s = good.length * 2 > fresh.length ? r.say.s : null;
  box.append(el('p', 'label', 'What you forgot to say'), el('p', 'say', s || asked.map(([j, o]) => `${flat(K.input(d.tests[j]))} should give ${flat(K.out(parse(o)))}`).join('. ') + '.'));
  let gap = null;
  if (s) {
    const all = fresh.length === 2 ? 'both' : `all ${fresh.length}`, same = fresh.filter(o => o.every((x, j) => x === r.out[j])).length;
    box.append(el('p', '', `We gave that sentence to models again: ${good.length === fresh.length ? all : `${good.length} of ${fresh.length}`} new programs answered the way you did${same === fresh.length ? `, on every one of the ${d.tests.length} ${K.things} we compared` : ''}.`));
    const differs = fresh.filter(mine).flatMap(o => o.map((x, j) => [j, x]).filter(([j, x]) => x !== r.out[j])),
      off = differs.find(([j]) => !/^ | $|  /.test(String(d.tests[j][0]))) || differs[0]; // an ordinary input makes a better example than one with stray spaces
    if (off) { const j = off[0], c = {}; fresh.forEach(o => c[o[j]] = (c[o[j]] || 0) + 1);
      gap = el('details', '', el('summary', '', 'What the sentence still doesn’t settle'), el('p', '', `${flat(K.input(d.tests[j]))}. You were never asked about this one, and the programs don’t agree:`),
        el('div', 'row', answer(r.out[j], d.tests[j]), el('small', '', n === 1 ? 'the program that agreed with you' : `the ${n} that agreed with you`)), ...Object.entries(c).map(([o, k]) => el('div', 'row', answer(o, d.tests[j]), el('small', '', `${k} of ${fresh.length} new ones`)))); }
  } else box.append(el('p', 'note', 'We have no sentence that passed our test here, so these are your own answers.'));
  const bf = BACKFIRE[d.req]?.(r);
  if (bf) box.append(el('div', 'backfire', el('p', 'label', 'Now watch your rule on this one'), el('p', 'asked', bf[0]), el('p', 'result', bf[1]), el('p', 'note', 'Is that what you meant? There’s always one more thing you forgot to say.')));
  box.append(marks, el('p', 'note', `${n} of ${total} programs did it your way from the start.`));
  if (gap) box.append(gap);
  const code = el('details', '', el('summary', '', n === 1 ? 'The program that agrees with you' : `The ${n} programs that agree with you`)); d.programs.filter(p => d.readings[p.c] === r).forEach((p, i) => code.append(el('p', 'note', `${i + 1}. ${p.m}`), el('pre', '', p.code))); box.append(code);
  const nx = DATA[(DATA.indexOf(d) + 1) % DATA.length]; box.append(el('p', 'actions', btn('btn btn-go', 'Next: ' + nx.req, () => { start(nx, true); root.scrollIntoView(); }), btn('btn', 'Start again', () => start(d, true))));
}
// the visitor's own input: the saved programs run in runner.html, a sandboxed frame with no network
let tried = null, turn = 0;
function tryBox() {
  const out = el('div'); out.setAttribute('role', 'status');
  const form = el('form', '', ...K.fields.map(([l, type, ph], i) => { const f = el('input'); f.type = type; f.required = true; if (type === 'number') f.step = i ? '1' : 'any'; if (type === 'date') f.value = ph; else f.placeholder = ph; if (tried) f.value = tried.raw[i]; return el('label', '', l, f); }));
  const go = el('button', 'btn', 'Run them'); go.type = 'submit'; form.append(go);
  const show = () => { if (!tried) return; const c = {}; tried.res.forEach((r, i) => (c[r] ||= []).push(i));
    out.replaceChildren(...Object.entries(c).sort((a, b) => b[1].length - a[1].length).map(([r, who]) => { const y = asked.length && who.some(i => live.includes(d.readings[d.programs[i].c]));
      return el('div', 'row' + (y ? ' yours' : ''), r === '!' ? el('span', '', '(crashed)') : answer(r, tried.args), el('small', '', plural(who.length, 'program') + (y ? ', yours' : ''))); })); };
  form.onsubmit = async e => { e.preventDefault(); const raw = [...form.querySelectorAll('input')].map(f => f.value), args = K.args(raw), me = ++turn;
    if (K.ok && !K.ok(args)) return out.replaceChildren(el('p', 'note', 'Those programs can’t use that. Try something closer to the example.'));
    out.replaceChildren(el('p', 'note', 'Running…')); const res = (await window.runPrograms(d.programs.map(p => p.code), [args])).map(r => r[0]); if (me !== turn) return; tried = { raw, args, res }; show(); out.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };
  show();
  return el('section', 'try', el('p', 'label', 'Try your own'), form, out);
}
const url = new URLSearchParams(location.search); start(DATA[+url.get('r') || 0] || DATA[0]);
for (const c of url.get('pick') || '') root.querySelectorAll('.answer')[c - 1]?.click();
})();
