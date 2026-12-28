/* "What did you forget to say?" Saved programs and answers come from meant-data.js (window.MEANT).
   Needs <section id="meant"> and runner.js. In the local app you can also type your own request (the last part of this file). ?r=1&pick=21 replays clicks. */
(() => {
const DATA = window.MEANT; DATA.unshift(DATA.splice(DATA.findIndex(x => x.req === 'split a bill between friends'), 1)[0]); // the bill first: the page has just told its story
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
  'turn a duration like 1h30m into seconds': { things: 'durations', input: a => `“${spaces(a[0])}”`, out: v => typeof v === 'number' ? `${v.toLocaleString('en-US')} second${v === 1 ? '' : 's'}` : v === null ? 'not a number' : v === '!' ? '(an error)' : String(v), fields: [['Your own duration', 'text', '2h 5m']], args: v => [v[0]],
    first: '1 hour 30 minutes' }, // we ask this one first: it's the plainest input they disagree on. The tool would start with “90m”; index.html says so
  'split a full name': { things: 'names', input: a => spaces(a[0]), out: v => v && typeof v === 'object' ? `first: ${spaces(String(v.first))}\nlast: ${spaces(String(v.last))}` : String(v), fields: [['Your own name', 'text', 'Ludwig van Beethoven']], args: v => [v[0]] },
  'split a bill between friends': { things: 'bills', input: a => `${money(a[0])} between ${a[1] === 1 ? '1 person' : a[1] + ' people'}`,
    out: v => !Array.isArray(v) ? String(v) : v.length > 4 ? v.map(money).join(', ') : v.map((x, i) => `${FRIENDS[i]} ${money(x)}`).join('\n'),
    // rounding noise in the 16th digit isn't a wrong total, so compare at a hundredth of a cent
    odd: (v, a) => { const s = Array.isArray(v) ? v.reduce((t, x) => t + x, 0) : NaN; return Number.isFinite(s) && Math.abs(s - a[0]) > 1e-4 ? `adds up to ${money(+s.toFixed(4))}` : ''; },
    fields: [['The bill, in dollars', 'number', '47.50'], ['People', 'number', '3']], args: v => [+v[0], +v[1]], ok: a => a[0] >= 0 && Number.isInteger(a[1]) && a[1] > 0 && a[1] <= 50, penalty: a => (a[0] < 1 ? .5 : 0) + (a[1] > 4 ? .5 : 0) },
  'add a month to a date': { things: 'dates', input: a => `${day(a[0])}, plus one month`, out: day, fields: [['Your own date', 'date', '2026-01-31']], args: v => [v[0]] },
  'sort a list of file names': { things: 'lists', input: a => `Files: ${a[0].map(x => spaces(String(x))).join(', ')}`, out: lines, fields: [['Your own file names, with commas between', 'text', 'img12, img2, Img3']], args: v => [v[0].split(',').map(s => s.trim()).filter(Boolean)], ok: a => a[0].length > 1 },
  'shorten a text to fit': { things: 'texts', input: a => `“${spaces(a[0])}”\nin ${a[1]} characters`, out: v => `“${spaces(String(v))}”`, odd: (v, a) => [...String(v)].length > a[1] ? `${[...String(v)].length} characters` : '', hint: v => String(v).endsWith('…') ? '… is one character' : '', fields: [['Your own text', 'text', 'Good morning everyone'], ['Characters', 'number', '10']], args: v => [v[0], +v[1]], ok: a => a[0] && a[1] > 0 && a[1] <= 500 },
};
// An ordinary input where the rule you just picked looks silly. Every answer shown is a saved one from the programs that agree with you.
const BACKFIRE = {
  'split a full name': r => { const at = n => parse(r.out[d.tests.findIndex(t => t[0] === n)]), a = at('Mary de la Cruz'), n = a.last === 'Cruz' ? 'Mary de la Cruz' : 'Dr. John Smith'; return [n, K.out(at(n))]; },
  'add a month to a date': r => { const at = x => parse(r.out[d.tests.findIndex(t => t[0] === x)]), a = at('2023-01-31'), b = at('2023-02-28');
    return a === '2023-02-28' ? ['31 January 2023, plus one month, plus one more', `${day(a)}, then ${day(b)}`] : ['31 January 2023, plus one month', `${day(a)}\nFebruary is gone`]; },
};
const root = document.getElementById('meant'), left = el('div'), right = el('div'), below = el('div'); root.append(left, right, below); // the search comes after the question, on a phone too
const h1 = el('h2', '', 'What did you forget to say?'), hook = el('p', 'hook', 'You don’t ask for proofs? AI still has to guess what you left out.'), lede = el('p', 'lede'), nav = el('nav', 'pick'); nav.setAttribute('aria-label', 'Requests'); h1.tabIndex = -1;
left.append(h1, hook, lede, nav);
right.onpointermove = () => right.firstChild?.classList.remove('still'); // a new answer under a resting mouse shouldn't look picked
let d, K, live, asked, skipped, twist, wide, ctl, drawn = 0; // drawn: the second tap of a double tap must not answer the next question

// Two answers to input j with at least two models behind each, so it isn't one model's bug. A crash is no answer
function twoSides(j) {
  const by = {}; d.programs.forEach(p => { const r = d.readings[p.c], o = r.out[j]; if (live.includes(r) && o !== '!') (by[o] = by[o] || new Set()).add(p.m); });
  return Object.values(by).filter(s => s.size > 1).length > 1;
}
// With an order from a model (the inputs people really use, those first): the first one with two models on both sides, or else the first where the programs split well, as in ask.py. Otherwise the input that leaves
// the fewest programs on average; short ones and the hand-written ones win near-ties
function among(order) {
  const N = live.reduce((s, r) => s + r.n, 0); let best = null, usual = null, both = null;
  (order || [...d.tests.keys()]).forEach(j => { const a = d.tests[j]; if (skipped.has(j)) return; const c = {}; live.forEach(r => c[r.out[j]] = (c[r.out[j]] || 0) + r.n); const v = Object.values(c); if (v.length < 2) return;
    if (order && !both && v.length <= 5 && twoSides(j)) both = { j, c };
    if (order && !usual && v.length <= 5 && Math.max(...v) <= .75 * N) usual = { j, c };
    const s = v.reduce((t, n) => t + n * n, 0) / N / N + .004 * JSON.stringify(a).length - (j < d.hand ? .1 : 0) + (K.penalty?.(a) || 0) - (K.first && a[0] === K.first ? 1 : 0) - (d.first === j && !asked.length && !skipped.size ? 9 : 0) + (d.kind && v.length > 5 ? .5 : 0); if (!best || s < best.s) best = { s, j, c }; });
  return both || usual || best;
}
// d.opens: what a model would ask you about your own request, input -> { question, outs }. Those inputs come first where the programs differ, then our own (wide: also the rare ones),
// and then the model's where all programs that are left agree, and may still all be wrong: there you can also pick an answer that none of them gives. As in ask.py, but five questions at most, and the one that's wrong on purpose
const full = () => !!d.opens && !wide && asked.length + [...skipped.values()].filter(Boolean).length >= 5;
const next = () => full() ? null : (d.opens && among([...d.opens.keys()])) || among(wide ? null : d.order) || agreed();
function agreed() {
  for (const [j, { outs }] of d.opens || []) { const o = live[0].out[j], n = live.reduce((s, r) => s + r.n, 0), text = x => typeof parse(x) === 'string';
    const others = outs.filter(x => x !== o && (text(o) || !text(x))); // where the programs give a list, "the list unchanged" describes an answer and isn't one
    if (n && others.length && o !== '!' && !skipped.has(j) && !asked.some(a => a[0] === j) && live.every(r => r.out[j] === o)) return { j, all: true, c: { [o]: n, ...Object.fromEntries(others.map(x => [x, 0])) } }; }
  return null;
}
// which of the programs that are left go together on input j: if it doesn't matter here, it doesn't matter wherever they part the same way
const split = j => live.map(r => live.findIndex(x => x.out[j] === r.out[j])).join();
const answer = (o, a) => { const v = parse(o), odd = K.odd?.(v, a), hint = K.hint?.(v); return el('span', '', K.out(v), odd && el('em', '', '\n' + odd), hint && el('em', 'hint', '\n' + hint)); };
const flat = s => s.replace(/\n/g, ', ');
const ways = j => { const c = {}; live.forEach(r => c[r.out[j]] = (c[r.out[j]] || 0) + r.n); return Object.entries(c).sort((x, y) => y[1] - x[1]).map(([o, k]) => `${flat(answer(o, d.tests[j]).textContent)} (${plural(k, 'program')})`).join(', '); };
function start(x, focus) { ctl?.abort(); ctl = null; d = x; K = d.kind || KIND[d.req]; live = d.readings.slice(); asked = []; skipped = new Map(); twist = ''; wide = false; tried = null; if (d.order && !among(d.order)) d.order = null; draw(); if (focus) { h1.focus({ preventScroll: true }); if (root.getBoundingClientRect().top < 0) root.scrollIntoView(); } }
// The buttons: our own examples, and between them the Stack Overflow titles we picked, once their list is here
const PICKED = [5767325, 263965, 171251]; let list = [];
function tabs() {
  const ours = DATA.map(x => ({ req: x.req, on: x === d, open: f => start(x, f) })), theirs = PICKED.flatMap(id => list.filter(q => q.id === id)).map(q => ({ req: q.req, on: d.id === q.id, open: f => load(q, f) }));
  return theirs.length ? ours.slice(0, 4).flatMap((t, i) => [t, theirs[i]]).filter(Boolean) : ours;
}
function bar() {
  nav.replaceChildren(...tabs().map(t => { const b = btn('', t.req.length > 40 ? t.req.slice(0, 38) + '…' : t.req, () => { const f = below.querySelector('[type=search]'); if (f?.value) { f.value = ''; f.oninput(); } t.open(); }); b.setAttribute('aria-current', t.on); return b; }));
  const c = nav.querySelector('[aria-current=true]'); if (c) nav.scrollLeft = c.offsetLeft - nav.offsetLeft - 18;
}
const nextTab = () => { const all = tabs(), t = all[(all.findIndex(t => t.on) + 1) % all.length]; return btn('btn', 'Next: ' + t.req, async () => { await t.open(true); root.scrollIntoView(); }); };
function draw(moved) {
  hook.hidden = !!d.kind; const total = d.programs.length, models = new Set(d.programs.map(p => p.m)).size, n = live.reduce((s, r) => s + r.n, 0);
  lede.replaceChildren(...(d.kind ? [d.title ? 'We asked for “' : 'You asked: “', el('b', '', d.req), '”. '] : ['You ask AI to ', el('b', '', d.req), '. ']), `Here ${total === 1 ? 'is' : 'are'} ${plural(total, 'program')} from ${plural(models, 'AI model')}${d.kind && !d.title ? ' on Nebius Token Factory' : ''}${d.kind ? '' : ', in plain JavaScript and without a proof'}. ${d.readings.length > 1 ? 'They don’t all do the same thing.' : ''}`, d.title ? credit(d) : '');
  bar();
  const marks = el('div', 'marks', ...d.programs.map(p => el('i', live.includes(d.readings[p.c]) ? '' : 'off'))); marks.setAttribute('aria-hidden', true);
  const q = next(), box = el('div'); box.tabIndex = -1; box.style.outline = 'none';
  const count = asked.length ? `${n} of ${total} programs agree with you${q ? ' so far' : ''}.` : `Each mark is a program: ${total} of ${d.asked} tries${d.run ? ' in one run' : ''} gave one that runs. The ones that disagree with you will fall.`;
  // the tool settles this by itself, so it has to say so, also when there's nothing to ask
  if (!asked.length && !skipped.size && d.sig.includes('returns ')) box.append(el('p', 'note', `Every program was told to give back: ${d.sig.slice(d.sig.indexOf('returns ') + 8).replace(/^(number|string|boolean|list)$/, 'a $1').replace(/\bjson\b/g, 'JSON')}.${d.kind && !d.title ? ' Not what you want? Say it in your request.' : ''}`));
  if (q) {
    box.append(el('p', 'label', q.all ? 'You didn’t say. Is this what you mean?' : asked.length || skipped.size ? 'Got it. They still disagree here:' : 'You didn’t say. Which one did you mean?'), el('p', 'asked', K.input(d.tests[q.j])));
    if (d.opens?.has(q.j)) box.append(el('p', 'note', `A model asks: “${d.opens.get(q.j).question}”`));
    if (K.first && !asked.length && !skipped.size) box.append(el('p', 'note', `We put this question first.`));
    if (d.title && !asked.length && !skipped.size) box.append(el('p', 'note', `Saved from one run of the tool.${q.j === d.first ? '' : ' Since then we’ve changed how it picks the first question.'}`));
    Object.entries(q.c).sort((x, y) => (x[0] === '!') - (y[0] === '!') || y[1] - x[1]).forEach(([o, k]) => { if (o === '!') return box.append(el('p', 'note', `${plural(k, 'program')} ${k === 1 ? 'crashes' : 'crash'} here.`)); const b = btn('answer', answer(o, d.tests[q.j]), e => { if (early(e)) return; asked.push([q.j, o]); live = live.filter(r => r.out[q.j] === o); if (!live.length) live = [nobody()]; draw(true); }); b.append(el('small', '', !k ? 'no program' : q.all && k > 1 ? `all ${k} programs` : plural(k, 'program'))); box.append(b); });
    box.append(el('p', 'actions', btn('btn', 'None of these', () => none()), btn('btn', 'Doesn’t matter', e => { if (early(e)) return; const same = split(q.j); d.tests.forEach((_, j) => { if (j === q.j || (!q.all && split(j) === same && !d.opens?.has(j))) skipped.set(j, j === q.j); }); // true: the one we asked about
      draw(true); })), d.kind && !d.title && window.pictureButton ? window.pictureButton(d, useExample) : '', marks, el('p', 'note', count));
  } else if (twistFits()) wrongOnPurpose(box);
  else end(box, live[0], n, total, marks);
  box.classList.add('still'); right.replaceChildren(box, tryBox());
  if (moved) { drawn = performance.now(); box.focus({ preventScroll: true }); if (box.getBoundingClientRect().top < 0) box.scrollIntoView(); else if (!q && twistFits()) box.scrollIntoView({ block: 'nearest' }); }
}
// One answer that keeps to the words of the request and is wrong on purpose. d.twist = { j, out, code }: input j, where all programs that are left agree on another answer
const nobody = () => ({ out: [], n: 0, say: null }); // no program gives this answer, so what's left is your answers
const early = e => e.isTrusted && performance.now() - drawn < 400;
const twistFits = () => { const t = d.twist, o = t && live[0].out[t.j]; return !!t && live[0].n > 0 && !twist && !asked.some(([j]) => j === t.j) && !skipped.get(t.j) && o !== '!' && o !== t.out && live.every(r => r.out[t.j] === o); };
function wrongOnPurpose(box) {
  const t = d.twist, n = live.reduce((s, r) => s + r.n, 0), code = el('details', '', el('summary', '', 'The program that does this'), el('pre', '', t.code));
  box.append(el('p', 'label', 'One more question'), el('p', 'note', `We asked a model for something else your words allow. ${t.readers ? `Then we asked three other AI models: ${t.readers === 3 ? 'all 3 say' : `${t.readers} of them say`}` : 'Then we asked a model three times, and it says'} it keeps to your words.`), el('div', 'backfire', el('p', 'asked', K.input(d.tests[t.j])), el('p', 'note', `Your ${n === 1 ? 'program gives' : 'programs give'}`), el('p', 'right', K.out(parse(live[0].out[t.j]))), el('p', 'note', 'This one gives'), el('p', 'right', K.out(parse(t.out)))), el('p', 'say', 'Your words may also allow this. Is it what you meant?'),
    el('p', 'actions', btn('btn', 'No, that’s wrong', e => { if (early(e)) return; twist = 'no'; if (d.kind) live[0].say = null; // a sentence from before this answer doesn't count
      asked.push([t.j, live[0].out[t.j]]); draw(true); }), btn('btn', 'Either is fine', e => { if (early(e)) return; twist = 'yes'; draw(true); }), btn('btn', 'Yes, that’s what I meant', e => { if (early(e)) return; twist = 'meant'; asked.push([t.j, t.out]); live = [nobody()]; draw(true); })), t.code ? code : '');
}
// an answer that didn't come from our question: a new input can split programs that agreed so far, so they're grouped again. args: the inputs, out: the value itself
async function useExample(args, out) {
  const on = d, want = window.sameJson(out), both = await inFile(d.programs.map(p => p.code), [args]), outs = both.map(b => b.out); if (d !== on) return false;
  const got = outs.map(([o]) => o); if (!d.programs.some((p, i) => got[i] === want && live.includes(d.readings[p.c]))) { none(flat(K.input(args))); return false; } // false: stop, nobody agrees
  const readings = [], seen = new Map(), left = new Set(), j = d.tests.push(args) - 1;
  d.programs.forEach((p, i) => { if (!both[i].file) p.file = false; const old = d.readings[p.c], k = p.c + ' ' + got[i]; if (!seen.has(k)) { seen.set(k, readings.length); readings.push({ out: [...old.out, got[i]], n: 0, say: null }); } const r = readings[p.c = seen.get(k)]; r.n++; if (got[i] === want && live.includes(old)) left.add(r); });
  d.readings = readings; live = [...left]; tried = null; asked.push([j, want]); draw(true);
}
// every program that is left gets this input wrong, so the questions stop here
function none(input) {
  if (!input && performance.now() - drawn < 400) return; const f = document.querySelector('#own input'), n = live.reduce((s, r) => s + r.n, 0);
  const box = el('div', '', el('p', 'label', 'None of them got it'), el('p', 'say', `${n === 1 ? 'The one program left doesn’t do' : `None of the ${n} programs ${asked.length ? 'left ' : ''}does`} what you mean. Say in your request what you want for ${input || flat(K.input(d.tests[next().j]))}.`),
    el('p', 'actions', ...(asked.length ? [copy(['Copy your answers as JavaScript tests', `${testsOf()}// still open, none of the programs did what you mean: ${input || `f(${d.tests[next().j].map(x => JSON.stringify(x)).join(', ')})`}\n`])] : []), btn('btn', 'Back to the question', () => draw(true)), f ? '' : nextTab()), f ? '' : el('p', 'note', 'The programs here are saved. On your computer, you can add that to the request and ask again. ', link('How to set it up', HOW)));
  box.tabIndex = -1; box.style.outline = 'none'; right.replaceChildren(box); if (f) { f.value = d.req; f.focus({ preventScroll: true }); f.form.scrollIntoView({ block: 'center' }); } else { box.focus({ preventScroll: true }); if (box.getBoundingClientRect().top < 0) box.scrollIntoView(); }
}
// your answers as a test file for the program you end up with
const testsOf = () => `// ${d.req}: what I meant\nimport assert from 'node:assert/strict';\n// ${d.sig.split('//')[0].trim()}\n` + asked.filter(([, o]) => o !== '!').map(([j, o]) => `assert.deepEqual(f(${d.tests[j].map(x => JSON.stringify(x)).join(', ')}), ${o});\n`).join('') + (twist === 'yes' ? `// also fine: ${d.twist.out} for f(${d.tests[d.twist.j].map(x => JSON.stringify(x)).join(', ')})\n` : '');
function end(box, r, n, total, marks) {
  if (!asked.length && !skipped.size) return box.append(el('p', 'label', 'Nothing to ask you'), el('p', 'say', `All ${total} programs gave the same answers.`), el('p', 'note', `We compared them on ${d.tests.length} inputs. Another input could still split them.`), marks);
  // what we didn't ask: it splits the programs in the same way as an input that didn't matter, or it isn't in the order, so nobody would type it
  const differ = [...d.tests.keys()].filter(j => new Set(live.map(r => r.out[j])).size > 1), seen = differ.filter(j => skipped.get(j)).length, rare = differ.filter(j => !skipped.has(j)).length, alike = differ.length - seen - rare;
  const rest = differ.length ? el('details', '', el('summary', '', `The ${n} programs that ${asked.length ? 'agree with you' : 'are left'} still differ on ${plural(differ.length, 'input')}`), el('p', 'note', [seen && `You said it doesn’t matter for ${seen}.`, alike && `${alike} split${alike === 1 ? 's' : ''} the programs the same way, so we didn’t ask.`, rare && (full() ? `We stop after five questions, so we didn’t ask about ${rare === differ.length ? 'these' : `${rare} of them`}.` : `A model says people rarely use ${rare === differ.length ? 'them' : `${rare} of them`}, so we didn’t ask.`)].filter(Boolean).join(' ')), ...differ.map(j => el('p', 'note', `${flat(K.input(d.tests[j]))}: ${ways(j)}`)), rare ? el('p', 'actions', btn('btn', 'Ask me about these, too', e => { if (early(e)) return; wide = true; draw(true); })) : '') : null;
  if (!asked.length) return box.append(el('p', 'label', 'No more questions'), el('p', 'say', `${plural(n, 'program')} left, and they still differ.`), marks, rest, el('p', 'actions', btn('btn', 'Start again', () => start(d, true))));
  const one = live.length === 1 && n > 0; // inputs that don't matter can leave several kinds of programs
  const mine = o => asked.every(([j, a]) => o[j] === a), fresh = r.say?.fresh || [], good = fresh.filter(mine), ex = r.say?.examples, unsure = twist === 'no' && r.say && !ex && r.say.fits === undefined, still = twist === 'no' && !ex && (unsure || r.say?.fits >= 2), holds = unsure ? 'we couldn’t check whether that other answer still fits it' : 'that other answer still fits it', s = (one || d.kind) && !still && good.length * 2 > fresh.length ? r.say.s : null, tries = r.say?.tried ? ` It’s the best of the ${r.say.tried} sentences we tried.` : '';
  box.append(el('p', 'label', !s ? 'Your answers' : ex ? 'What you forgot to say' : 'What you forgot to say, in a model’s words'), el('p', 'say', s || asked.map(([j, o]) => `${flat(K.input(d.tests[j]))} should give ${flat(K.out(parse(o)))}`).join('. ') + '.'));
  let gap = null; const second = (r.say?.second || '').replace(/^0 of/, 'none of the'), own = asked.some(([, o]) => o !== '!');
  if (s) {
    const all = fresh.length === 2 ? 'both' : `all ${fresh.length}`, same = one ? fresh.filter(o => o.every((x, j) => x === r.out[j])).length : 0;
    box.append(el('p', '', `${ex ? 'No single sentence did it. Your request with examples did' : 'We gave that sentence to models again'}: ${good.length === fresh.length ? all : `${good.length} of ${fresh.length}`} new programs ${same === fresh.length ? `gave the same answers as the ${n === 1 ? 'one' : n} that agreed with you, on all ${d.tests.length} ${K.things} we compared` : `gave your answers to the questions we asked${one ? `. On all ${d.tests.length} ${K.things} we compared, ${same || 'none'} of them did the same as ${n === 1 ? 'the program' : `the ${n}`} that agreed with you` : ''}`}.${!d.kind && fresh.length === 2 ? ' We’d planned four, but our spending limit stopped two.' : ''}${tries}`));
    const differs = fresh.filter(mine).flatMap(o => o.map((x, j) => [j, x]).filter(([j, x]) => x !== r.out[j] && (!d.order || d.order.includes(j)))),
      off = differs.find(([j]) => !/^ | $|  /.test(String(d.tests[j][0]))) || differs[0]; // an ordinary input makes a better example than one with stray spaces
    if (off && one) { const j = off[0], c = {}; fresh.forEach(o => c[o[j]] = (c[o[j]] || 0) + 1);
      gap = el('details', '', el('summary', '', 'Where the new programs still differ'), el('p', '', `${flat(K.input(d.tests[j]))}. ${r.say.gap || 'You were never asked about this one, and the programs don’t agree:'}`),
        el('div', 'row', answer(r.out[j], d.tests[j]), el('small', '', n === 1 ? 'the program that agreed with you' : `the ${n} that agreed with you`)), ...Object.entries(c).map(([o, k]) => el('div', 'row', answer(o, d.tests[j]), el('small', '', `${k} of ${fresh.length} new ones`)))); gap.open = true; }
    if (twist === 'no' && r.say.fits < 2) box.append(el('p', '', `We asked three AI models again: ${r.say.fits ? '2 of them say' : 'all 3 say'} that other answer doesn’t fit this sentence.`));
    if (twist === 'yes') box.append(el('p', '', `You said the other answer is fine, too. ${ex || r.say.fits === undefined ? 'We haven’t checked whether this sentence allows it.' : r.say.fits < 2 ? 'This sentence is stricter: three AI models read it, and most say it rules that answer out.' : 'This sentence still allows it.'}`));
    if (r.say.but) box.append(el('p', '', r.say.but));
  } else if (!d.kind) box.append(el('p', 'note', one && still ? `Our sentence was “${r.say.s}”, but ${holds}. So these are your own answers.` : one && r.say?.tried ? `${r.say.tried === 1 ? 'The one sentence we tried didn’t work' : `None of the ${r.say.tried} sentences we tried worked`} for more than half of the new programs, so here are your own answers.${second && ` Your request with these answers as examples didn’t do it either: ${second}.`}` : `We don’t have one sentence that says this, so here are your own answers.${second && ` Your request with these answers as examples didn’t do it: ${second}.`}`));
  else if (r.say) box.append(el('p', 'note', `The model’s sentence was “${r.say.s}”, but ${still ? holds : (good.length ? `only ${good.length} of ${fresh.length}` : `none of the ${fresh.length}`) + ' new programs did what you meant'}.${second && ` Your request with your answers as examples didn’t do it either: ${second}.`} So these are your own answers.`));
  else if (d.title) box.append(el('p', 'note', 'These are your own answers. On your computer, the tool can turn them into one sentence and test it.'));
  else { const say = btn('btn btn-go', 'Turn that into one sentence', () => sentence(r)); box.append(el('p', 'note', 'These are your own answers. A model can turn them into one sentence, and new programs will test it.'), el('p', 'actions', say)); }
  const sure = s && !r.say.but && (!one || fresh.some(o => o.every((x, j) => x === r.out[j]))); // no new program does the same everywhere: then your tests are worth more than the sentence
  if (s) box.append(el('p', 'actions', copy([ex ? 'Copy the request' : 'Copy the sentence', s], sure ? 'btn btn-go' : 'btn')));
  // the shortest of them, as in ask.py: there's always something to take away, also when no sentence works
  const agree = d.programs.filter(p => live.includes(d.readings[p.c])), best = agree.filter(p => p.file !== false).reduce((a, b) => a && a.code.length <= b.code.length ? a : b, null); // the saved ones have no file: all of them do the same in strict mode
  // where most of the others that agree with you do something else than the program we hand over
  const alone = p => { const o = d.readings[p.c].out, by = j => { const c = {}; live.forEach(r => c[r.out[j]] = (c[r.out[j]] || 0) + r.n); return Object.entries(c).sort((x, y) => y[1] - x[1])[0]; }, j = differ.find(j => !skipped.get(j) && by(j)[0] !== o[j] && by(j)[1] * 2 > n); if (j === undefined) return ''; const [top, k] = by(j), say = x => flat(answer(x, d.tests[j]).textContent); return ` For ${flat(K.input(d.tests[j]))} it gives ${say(o[j])}, but ${k} of the ${n} programs that agree with you give ${say(top)}.`; };
  if (own && !best) box.append(el('p', 'actions', copy(['Copy your answers as JavaScript tests', testsOf()])));
  else if (own) { const pre = el('pre', '', best.code.trim()); pre.tabIndex = 0; box.append(el('p', 'label got', 'A program that gives all your answers'), pre, el('p', 'note', `A model wrote it, so read it before you use it.${alone(best)}`), el('p', 'actions', copy(['Copy it with your tests', `${best.code.trim()}\n\n${testsOf()}`], sure ? 'btn' : 'btn btn-go'))); }
  const bf = d.kind || !one ? null : BACKFIRE[d.req]?.(r);
  if (bf) box.append(el('div', 'backfire', el('p', 'label', 'The program you ended up with also does this'), el('p', 'asked', bf[0]), el('p', 'result', bf[1]), el('p', 'note', 'If you didn’t mean that, say it in your request, too.')));
  box.append(marks, el('p', 'note', n ? `${n} of ${total} programs did it your way from the start.` : `None of the ${total} programs gives all your answers, so there’s no program to copy, only your answers as tests.`));
  if (gap) box.append(gap);
  const code = el('details', '', el('summary', '', `All ${n} programs that agree with you`)); agree.forEach((p, i) => code.append(el('p', 'note', `${i + 1}. ${p.m}`), el('pre', '', p.code))); if (rest) { rest.open = differ.length <= 3; box.append(rest); } if (n > 1 || !own) box.append(code);
  box.append(el('p', 'actions', nextTab(), btn('btn', 'Start again', () => start(d, true))));
}
function copy([label, text], look = 'btn') { const b = btn(look, label, () => { b.style.minWidth = b.offsetWidth + 'px'; const say = t => { b.textContent = t; setTimeout(() => b.textContent = label, 4000); }; navigator.clipboard.writeText(text).then(() => say('Copied'), () => say('The browser said no')); }); return b; }
document.getElementById('agent-copy')?.append(copy(['Copy the line', document.getElementById('agent-line').textContent]));
document.getElementById('run-copy')?.append(copy(['Copy the command', document.getElementById('run-line').textContent]));
// the visitor's own input: the saved programs run in runner.html, a sandboxed frame with no network
let tried = null, turn = 0;
function tryBox() {
  const out = el('div'); out.setAttribute('role', 'status');
  const form = el('form', '', ...K.fields.map(([l, type, ph], i) => { const f = el('input'); f.type = type; f.required = true; if (type === 'number') f.step = i && !d.kind ? '1' : 'any'; if (type === 'date' || !d.kind) f.value = ph; else f.placeholder = ph; if (!d.kind) f.onfocus = () => f.select(); if (tried) f.value = tried.raw[i]; return el('label', '', K.fields.length === 1 && /^Your own [^,]+$/.test(l) ? el('span', 'sr', l) : l, f); })); // the heading above already says it
  const go = el('button', 'btn', 'Run them'); go.type = 'submit'; form.append(go);
  const show = () => { if (!tried) return; const c = {}; const key = r => r === '!' ? r : answer(r, tried.args).textContent; // rounding noise in the 16th digit isn't another answer
    tried.res.forEach((r, i) => (c[key(r)] ||= []).push(i));
    const yours = who => asked.length && who.some(i => live.includes(d.readings[d.programs[i].c])), several = Object.values(c).filter(yours).length > 1;
    out.replaceChildren(several ? el('p', 'note', 'The programs that agree with you so far don’t agree here:') : '', ...Object.entries(c).sort((a, b) => b[1].length - a[1].length).map(([, who]) => { const r = tried.res[who[0]], y = yours(who);
      return el('div', 'row' + (y ? ' yours' : ''), r === '!' ? el('span', '', '(an error)') : answer(r, tried.args), el('small', '', plural(who.length, 'program') + (y ? several ? `, ${who.filter(i => live.includes(d.readings[d.programs[i].c])).length} of yours` : ', your pick' : ''))); })); };
  form.onsubmit = async e => { e.preventDefault(); const raw = [...form.querySelectorAll('input')].map(f => f.value), args = K.args(raw), me = ++turn;
    if (K.ok && !K.ok(args)) return out.replaceChildren(el('p', 'note', 'Those programs can’t use that. Try something closer to the example.'));
    out.replaceChildren(el('p', 'note', 'Running…')); const res = (await window.runPrograms(d.programs.map(p => p.code), [args])).map(r => r[0]); if (me !== turn) return; tried = { raw, args, res }; show(); out.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };
  show();
  return el('section', 'try', el('p', 'label', `Try your own ${K.things.slice(0, -1)}`), form, out);
}
// Your own request. Only the local app (python3 -m proved_wrong) has a server to ask the models; it sends their programs here as text,
// and they run in runner.html like the saved ones. Everything a model wrote is added as text, never as HTML.
// a long text as an input: its start and its length are enough for a heading
const brief = v => typeof v === 'string' && v.length > 200 ? `${JSON.stringify(v.slice(0, 40) + '…')} (${v.length.toLocaleString('en-US')} characters)` : plain(v);
const plain = v => v === '!' ? '(an error)' : typeof v === 'string' ? spaces(v) : v && typeof v === 'object' && !Array.isArray(v) ? Object.entries(v).map(([k, x]) => `${k}: ${typeof x === 'string' ? spaces(x) : JSON.stringify(x)}`).join('\n') : JSON.stringify(v);
const answerOf = o => o === '!' ? '!' : parse(o);
async function* events(path, body, signal) {
  const res = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal }), rd = res.body.pipeThrough(new TextDecoderStream()).getReader(); let s = '';
  for (;;) { const { value, done } = await rd.read(); if (done) return; s += value; const ls = s.split('\n'); s = ls.pop(); for (const l of ls) if (l) yield JSON.parse(l); }
}
// asks the server, shows the programs as they arrive, and returns what came back, or null if it was stopped or failed
async function gather(body, title, onTests) {
  const stay = () => { ctl?.abort(); ctl = null; draw(true); }; // back to where the visitor was, with their answers
  const mine = ctl = new AbortController(), got = { programs: [], tests: [], asked: 0 }, marks = el('div', 'marks'), note = el('p', 'note', 'Asking…'), box = el('div', '', el('p', 'label', title), marks, note, el('p', 'actions', btn('btn', 'Stop', stay))); let back = 0, money = '', bad = null, ended = false;
  box.tabIndex = -1; box.style.outline = 'none'; note.setAttribute('role', 'status'); right.replaceChildren(box); box.focus({ preventScroll: true }); box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  try {
    for await (const e of events('/api/meant', body, mine.signal)) {
      if (e.type === 'start') Object.assign(got, { sig: e.sig, params: e.params, asked: e.asked });
      else if (e.type === 'tests') { got.tests = e.tests; onTests?.(e.tests); }
      else if (e.type === 'order') got.order = e.order;
      else if (e.type === 'open') got.open = e.questions;
      else if (e.type === 'sentence') got.sentence = e.text;
      else if (e.type === 'program' || e.type === 'failed') { back++; if (e.code) got.programs.push(e); marks.append(el('i', e.code ? '' : 'off')); }
      else if (e.type === 'cost') money = ` $${e.spent.toFixed(3)} of your $${e.limit.toFixed(2)} limit spent.`;
      else if (e.type === 'error') bad = e.message;
      else if (e.type === 'done') ended = true; // the app always ends with one of these two
      if (got.asked) note.textContent = `${back} of ${got.asked} answers back.${money}`;
    }
  } catch (x) { bad = mine.signal.aborted ? null : 'The connection to the local app broke.'; }
  if (mine !== ctl) return null; // stopped, or something else was opened meanwhile
  if (!bad && !ended) bad = 'The connection to the local app broke.';
  if (bad) { box.replaceChildren(el('p', 'label', 'That didn’t work'), el('p', 'say', bad), el('p', 'actions', btn('btn', 'Back', stay))); return null; }
  note.textContent = 'Running them…'; return got;
}
function kindOf(params, eg) { // eg: one input, as an example of what a JSON field takes
  const field = (p, i) => [p.name, p.type === 'number' ? 'number' : 'text', p.type === 'boolean' ? 'true or false' : p.type === 'json' ? eg ? JSON.stringify(eg[i]).slice(0, 40) : '["a", 1]' : ''];
  const read = (p, v) => p.type === 'number' ? +v : p.type === 'string' ? v : JSON.parse(v);
  return { things: 'inputs', input: a => a.map((v, i) => `${params[i].name}: ${brief(v)}`).join('\n'), out: plain, fields: params.map(field),
    args: raw => { try { return raw.map((v, i) => read(params[i], v)); } catch { return null; } }, ok: a => a !== null };
}
// Runs them once more in strict mode, as in a copied file, where x = 1 without let crashes. file: it does the same there, and has no invisible characters.
async function inFile(codes, tests) {
  const outs = await window.runPrograms([...codes, ...codes.map(c => '"use strict";\n' + c)], tests);
  return codes.map((c, i) => ({ out: outs[i], file: outs[i].join() === outs[codes.length + i].join() && !/[^\P{C}\n\r\t]/u.test(c) }));
}
// At most one answer that keeps to the words and is wrong on purpose: { j, out, code }, or null. The same rule as twisted() in ask.py.
// It starts while the normal programs are still coming in, and waits for them (ready) before it compares.
async function twisted(req, ready, tests, signal) {
  const got = [], seen = new Set(), check = [], good = [];
  for await (const e of events('/api/twist', { request: req }, signal)) if (e.type === 'twist') got.push(e);
  const outs = got.length ? await window.runPrograms(got.map(e => e.code), tests) : [], readings = await ready;
  outs.forEach((o, i) => {
    const k = JSON.stringify(o); if (seen.has(k) || new Set(o).size < 2 || o.filter(x => x === '!').length * 2 > o.length) return; seen.add(k); // seen before, always the same answer, or it mostly crashes
    o.map((x, j) => ({ j, out: x, code: got[i].code })).filter(c => !['!', 'undefined', 'null'].includes(c.out) && c.out.length <= 500 && readings.every(r => r.out[c.j] !== c.out)).slice(0, 2)
      .forEach(c => { if (!check.some(x => x.j === c.j && x.out === c.out)) check.push(c); }); });
  if (check.length) for await (const e of events('/api/fits', { request: req, check: check.map(c => ({ args: tests[c.j], out: c.out })) }, signal)) if (e.type === 'vote' && e.words === 3 && e.unwanted === 3) good.push(check[e.i]);
  const size = c => JSON.stringify(tests[c.j]).length + c.out.length; return good.sort((a, b) => size(a) - size(b))[0] || null;
}
let side = null; // the wrong-on-purpose request that is still running
async function own(req) {
  side?.abort(); const mySide = side = new AbortController(); let ready, late = null; const all = new Promise(r => ready = r);
  const got = await gather({ request: req }, 'Asking five models on Nebius Token Factory', tests => { late = twisted(req, all, tests, mySide.signal).catch(() => null); }); if (!got) return mySide.abort();
  const mine = ctl, opens = new Map(); let tests = [...got.tests]; // a model's question about one of our own inputs belongs to that one, and the other inputs keep their numbers
  (got.open || []).forEach(({ question, args, outs }) => { const same = JSON.stringify(args), at = tests.findIndex(t => JSON.stringify(t) === same), j = at < 0 ? tests.push(args) - 1 : at; if (!opens.has(j)) opens.set(j, { question, outs: outs.map(o => window.sameJson(JSON.parse(o))) }); });
  const codes = got.programs.map(p => p.code); let outs = await inFile(codes, tests); if (mine !== ctl) return;
  if (opens.size && outs.every(o => o.out.every(x => x === '!'))) { opens.clear(); tests = [...got.tests]; outs = await inFile(codes, tests); if (mine !== ctl) return; } // the model's inputs were too much for them
  const readings = [], programs = [], seen = new Map();
  got.programs.forEach((p, i) => { const { out, file } = outs[i], k = JSON.stringify(out); if (out.every(o => o === '!')) return; // it never ran
    if (!seen.has(k)) { seen.set(k, readings.length); readings.push({ out, n: 0, say: null }); }
    readings[seen.get(k)].n++; programs.push({ m: p.model, code: p.code, c: seen.get(k), file }); });
  ready(readings);
  if (!programs.length) return right.replaceChildren(el('div', '', el('p', 'label', 'That didn’t work'), el('p', 'say', 'None of the programs ran.'), el('p', 'actions', btn('btn', 'Back', () => start(d)))));
  const x = { req, sig: got.sig, asked: got.asked, tests, order: got.order, opens: opens.size ? opens : null, hand: 0, readings, programs, params: got.params, kind: kindOf(got.params) };
  if (DATA[0].kind) DATA.shift(); const twin = DATA.findIndex(s => s.req.toLowerCase() === x.req.toLowerCase()); if (twin >= 0) DATA.splice(twin, 1); DATA.unshift(x); start(x); right.firstChild.focus({ preventScroll: true });
  x.twist = await late; if (d === x && !next() && twistFits()) right.firstChild.prepend(el('p', 'actions', btn('btn btn-go', 'One more question', () => draw(true)))); // it came after the last question
}
async function sentence(r) {
  // two inputs where every program already agrees, so the model also sees what shouldn't change
  const same = d.tests.map((_, j) => [j, r.out[j]]).filter(([j, o]) => d.readings.every(x => x.out[j] === o)).slice(0, 2), mine = o => asked.every(([j, a]) => o[j] === a);
  const send = as => as.filter(([, o]) => o !== '!').map(([j, o]) => ({ args: d.tests[j], out: answerOf(o), ...(twist === 'no' && j === d.twist.j ? { not: answerOf(d.twist.out) } : {}) }));
  const round = async (body, title) => { const got = await gather({ request: d.req, ...body }, title), c = ctl; if (!got) return null; const fresh = await window.runPrograms(got.programs.map(p => p.code), d.tests); return c === ctl ? { s: got.sentence, fresh } : null; };
  const say = await round({ answers: send([...asked, ...same]) }, 'Writing the sentence, then testing it'), c = ctl; if (!say) return;
  if (twist === 'no') try { for await (const e of events('/api/fits', { request: d.req, sentence: say.s, check: [{ args: d.tests[d.twist.j], out: d.twist.out }] }, c.signal)) if (e.type === 'vote') say.fits = e.words; } catch { /* then fits stays open, and the page says so */ }
  if (c !== ctl) return; r.say = say;
  // no sentence works: the visitor's own words with their answers as examples, and four new programs again
  if (say.fresh.filter(mine).length * 2 <= say.fresh.length || (twist === 'no' && !(say.fits < 2))) {
    const two = await round({ answers: send(asked), examples: true }, 'That sentence didn’t do it. Trying your request with your answers as examples'); if (!two) return;
    const n = two.fresh.filter(mine).length, of = two.fresh.length; if (n * 2 > of) r.say = { ...two, examples: true }; else say.second = of ? `${n || 'none'} of ${n ? of : `the ${of}`} new programs followed it` : 'no program came back';
  }
  draw(true);
}
const HOW = 'https://github.com/Alex-lop/proved-wrong/blob/main/README.md#see-what-your-own-words-leave-open';
const link = (t, u) => { const a = el('a', '', t); a.href = u; return a; }, outside = (t, u) => /^https:\/\/stackoverflow\.com\//.test(u || '') ? link(t, u) : t;
// titles are from Stack Overflow, under CC BY-SA, so each one gets its link, its author and its licence
const credit = x => { const v = /^CC BY-SA (\d\.\d)$/.exec(x.license || ''); return el('small', 'credit', 'From Stack Overflow: ', outside(x.title, x.link), ...(x.author ? [' by ', outside(x.author, x.author_link)] : []), ', ', v ? link(x.license, `https://creativecommons.org/licenses/by-sa/${v[1]}/`) : 'CC BY-SA', '.'); };
// Search the requests we've already run. No match: the finished command with the visitor's own words. asked/index.json is the list, asked/<id>.json one request, loaded on a click.
const SMALL = new Set('a an the to of in on for from into with and or is are it do does can how what why i my me you your javascript js function write make using'.split(' '));
const wordsOf = s => s.toLowerCase().split(/[^a-z0-9]+/).filter(w => w && !SMALL.has(w)).map(w => /^lists?$/.test(w) ? 'array' : w); // people say list, the titles say array
const share = (words, text) => { const t = wordsOf(text); return words.filter(w => t.some(x => x.startsWith(w) || (x.length > 3 && w.startsWith(x)))).length / words.length; }; // "dates" finds "date", and "dat" finds both
const quoted = s => `'${s.replace(/'/g, `'\\''`)}'`; // for a shell
async function away() {
  list = await fetch('asked/index.json').then(r => r.ok ? r.json() : []).catch(() => []); if (list.length) bar();
  const all = !list.length ? [] : [...DATA.map(x => ({ title: x.req, open: () => start(x) })), ...list.map(q => ({ title: q.title, req: q.req, note: { agreed: 'nothing to ask', failed: 'didn’t work', 'not run': 'not run' }[q.result], open: () => load(q) }))];
  const f = el('input'), found = el('div', 'found'), says = el('p', 'note'); f.type = 'search'; f.maxLength = 300; f.placeholder = list.length ? 'date' : 'validate an email address'; f.autocomplete = 'off'; says.setAttribute('role', 'status');
  const show = every => { const q = f.value.trim(), words = wordsOf(q), near = x => share(words, `${x.title} ${x.req || ''}`), some = words.length ? all.filter(x => near(x) > .5) : every ? all : [], sure = some.filter(x => !words.length || near(x) === 1), hits = sure.length ? sure : some;
    says.textContent = hits.length ? sure.length ? `${plural(hits.length, 'saved request')}${words.length ? '' : ', ours first, then the most voted'}:` : 'Not quite that, but close:' : q ? `${list.length ? 'We haven’t run that one. ' : ''}On your computer, this asks the models:` : list.length ? `Our ${DATA.length} examples and the titles of ${list.length} popular Stack Overflow questions. ${PICKED.length} of the titles, picked by us, are buttons above.` : 'You get a command to run on your computer. This page only has the six saved ones.';
    found.replaceChildren(...hits.map(x => btn('', '', e => { [...found.children].forEach(b => b.setAttribute('aria-current', b === e.currentTarget)); x.open(); if (right.getBoundingClientRect().top > innerHeight - 160 || right.getBoundingClientRect().top < 0) right.scrollIntoView(); })));
    hits.forEach((x, i) => found.children[i].append(el('span', '', x.title), x.note ? el('small', '', x.note) : ''));
    if (!sure.length && q) { const line = `uvx --from git+https://github.com/Alex-lop/proved-wrong proved-wrong ask ${quoted(q)}`; found.append(hits.length ? el('p', 'note or', 'Or ask for yours, on your computer:') : '', el('pre', '', line), el('p', 'actions', copy(['Copy the command', line])), el('p', 'note after', 'It needs uv, Docker and a key from Nebius Token Factory, a service that runs open models. ', link('How to set it up', HOW))); }
    else if (!q && !every && list.length) found.append(btn('all', 'Show them all', () => { show(true); found.firstChild.focus(); })); };
  f.oninput = () => show(); const form = el('form', 'own', el('label', '', list.length ? 'Search the requests we’ve already run' : 'Your own request', f), says, found); form.setAttribute('role', 'search'); form.onsubmit = e => { e.preventDefault(); found.querySelector('button')?.focus(); }; show(); below.append(form);
}
async function load(q, focus) {
  const x = await fetch(`asked/${+q.id}.json`).then(r => r.ok ? r.json() : null).catch(() => null);
  if (x && x.programs.length) { x.kind = kindOf(x.params, x.tests[0]); start(x, focus); } // the lists are empty if it failed
  else { ctl?.abort(); right.replaceChildren(el('div', '', el('p', 'label', 'That didn’t work'), el('p', 'say', x ? x.result === 'not run' ? 'We didn’t get to this one.' : 'We asked, but got no programs we could compare.' : 'This one didn’t load. Are you offline?'), x?.failed ? el('p', 'note', `The tool said: ${x.failed}`) : '', x ? el('p', 'note', credit(x)) : '', el('p', 'actions', btn('btn', 'Back', () => start(d))))); }
}
if (!/^(127\.0\.0\.1|localhost)$/.test(location.hostname)) away();
else fetch('/api/status').then(r => r.ok ? r.json() : null).catch(() => null).then(st => {
  if (!st || !('key' in st)) return away(); // a plain web server, not the local app
  const f = el('input'), form = el('form', 'own', el('label', '', 'Your own request', f)), top = el('a', '', 'Your own request'); f.type = 'text'; f.required = true; f.minLength = 3; f.maxLength = 300; f.placeholder = 'round a price';
  top.href = '#own'; document.querySelector('.top').lastElementChild.before(top); form.id = 'own'; h1.after(form);
  if (st.key) {
    const go = el('button', 'btn btn-go', 'Ask the models'); go.type = 'submit'; form.append(go, el('p', 'note', `Up to 20 programs from 5 models on Nebius Token Factory, on your key. It stops at $${st.limit.toFixed(2)}.`));
    form.onsubmit = e => { e.preventDefault(); own(f.value.trim()); };
  } else {
    const how = el('div', 'found'); how.setAttribute('role', 'status'); form.append(how); form.onsubmit = e => e.preventDefault();
    f.oninput = () => { if (!f.value.trim() !== !how.firstChild) how.replaceChildren(...(how.firstChild ? [] : [el('p', 'note', 'Asking the models needs your key. In the terminal, stop this with Ctrl+C and start it again. Then type your request here once more:'),
      el('pre', '', `export NEBIUS_API_KEY=your-key\n${st.me || 'python3 -m proved_wrong'}`), el('p', 'note', 'You get a key at ', link('tokenfactory.nebius.com', 'https://tokenfactory.nebius.com'), '. One request cost us about 1 cent. The key never reaches this page.')])); };
  }
}).catch(() => {});
const url = new URLSearchParams(location.search); start(DATA[+url.get('r')] || DATA[0]);
for (const c of url.get('pick') || '') root.querySelectorAll('.answer')[c - 1]?.click();
})();
