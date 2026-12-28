/* The engine. It asks SAVED (what Lean printed) for every verdict and decides nothing itself. */
(function () {
  'use strict';
  // GitHub lets browsers keep a page for ten minutes, so an old page can meet this newer script and break. Then we load the page again, once.
  function again() { if (performance.getEntriesByType('navigation')[0].type !== 'reload') location.reload(); }
  addEventListener('error', again); addEventListener('load', function () { removeEventListener('error', again); });
  var $ = function (id) { return document.getElementById(id); };
  var calm = matchMedia('(prefers-reduced-motion: reduce)');
  var cents = function (n) { return n + '¢'; }, same = function (a, b) { return a.join() === b.join(); };
  var num = function (n) { return n.toLocaleString('en-US'); };
  var L = 0, since = 0, step, game, pick, moved = false, tries = 0, wasLie = false;

  /* even shares, extra cents first: only used to place the ring and name the code's own answer in levels 2 and 3 */
  function split(c, n) { return Array.from({ length: n }, function (_, i) { return Math.floor(c / n) + (i < c % n ? 1 : 0); }); }


  /* ---- games: which marks to draw, where, and what a slider position means ---- */
  var sets = {}, who = ['you', 'Ana', 'Ben'], CODES = split(100, 3), AI = SAVED.real.gives;
  Object.keys(SAVED.split.accepts).forEach(function (k) { sets[k] = new Set(SAVED.split.accepts[k]); });
  var PEOPLE = ['You', 'Ana', 'Ben'], TASKS = ['Dishes', 'Groceries', 'Trash'];
  var GAMES = {
    split: {
      right: AI, start: AI, min: 0, max: 100, label: 'You pay',
      marks: function () { var m = []; for (var a = 0; a <= 100; a++) for (var b = 0; b <= 100 - a; b++) m.push({ y: [a, b, 100 - a - b] }); return m; },
      accepts: function (y) { return sets[step.spec].has(y.join(' ')); },
      place: function (y, W, H) {
        var side = Math.min(W - 20, (H - 60) / .866), top = (H - side * .866) / 2;
        return [W / 2 + (y[2] - y[1]) / 200 * side, top + (1 - y[0] / 100) * side * .866, side / 100];
      },
      corners: function (W, H, text) {
        var side = Math.min(W - 20, (H - 60) / .866), top = (H - side * .866) / 2;
        text('you pay it all', W / 2, top - 17, 'center'); text('Ana pays it all', W / 2 - side / 2, H - top + 23, 'center'); text('Ben pays it all', W / 2 + side / 2, H - top + 23, 'center');
      },
      snap: function (y) { return y[0] < 5 ? [0, y[1], 100 - y[1]] : y; },
      slider: function (y) { return y[0]; }, out: function (y) { return cents(y[0]); }, speak: function (y) { return 'You pay ' + y[0] + ' cents, Ana ' + y[1] + ', Ben ' + y[2]; },
      fromSlider: function (v) { return [v].concat(split(100 - v, 2)); },
      legend: ['fits the spec', 'refused', 'the AI’s answer'], noun: ['way to split $1 fits', 'ways to split $1 fit']
    },
    /* three tasks, three people: bit 3 * person + task says that this person gets this task. The buttons are the whole picture */
    tasks: {
      right: null, start: [511], board: true,
      marks: function () { return Array.from({ length: 512 }, function (_, i) { return { y: [i] }; }); },
      accepts: function (y) { return SAVED[step.saved].says[y[0]] === '1'; },
      place: function () { return [0, 0, 9]; }, corners: function () {}, legend: [], noun: ['of 512 ways to hand them out fits', 'of 512 ways to hand them out fit']
    }
  };
  function bits(m) { return m.toString(2).split('1').length - 1; }

  /* ---- the picture ---- */
  var canvas = $('marks'), ctx = canvas.getContext('2d'), marks = [], W = 0, H = 0, raf = 0, last = 0, fellAt = 0, from = null, shown = 0, goal = 0;
  function layout() {
    var d = Math.min(devicePixelRatio || 1, 2); W = canvas.clientWidth; H = canvas.clientHeight;
    canvas.width = W * d; canvas.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0);
    marks.forEach(function (m) { var p = spot(m.y); m.px = p[0]; m.py = p[1]; m.s = p[2]; }); kick();
  }
  /* the last few answers stand a cent apart, too close to see: set them 15px apart around their middle */
  function spot(y) {
    var p = game.place(y, W, H); if (goal !== 3 || !game.noun || !game.accepts(y)) return p;
    var c = game.place([100 / 3, 100 / 3, 100 / 3], W, H), k = 15 / p[2]; return [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k, p[2]];
  }
  function text(s, x, y, align) { ctx.textAlign = align; ctx.fillText(s, x, y); }
  function draw(t) {
    var dt = Math.min(50, t - last || 16), busy = false, still = calm.matches; last = t;
    var up = new Path2D(), down = new Path2D(), kept = new Path2D(), few = goal <= 6, o = from ? game.place(from, W, H) : [W / 2, H / 2];
    marks.forEach(function (m) {
      if (m.fall !== m.want) {
        if (still) m.fall = m.want;
        else if (t - fellAt > Math.hypot(m.px - o[0], m.py - o[1]) * 1.6) m.fall = m.want > m.fall ? Math.min(m.want, m.fall + dt / 260) : Math.max(m.want, m.fall - dt / 260);
        if (m.fall !== m.want) busy = true;
      }
      var e = m.fall * m.fall, len = (!m.want && few ? 12 : Math.min(m.s * .78, 16)) / 2, s = Math.sin(e * Math.PI / 2) * len, c = Math.cos(e * Math.PI / 2) * len;
      var p = few && !m.want ? kept : m.fall > .6 ? down : up; p.moveTo(m.px - s, m.py + c); p.lineTo(m.px + s, m.py - c);
    });
    ctx.clearRect(0, 0, W, H); ctx.strokeStyle = ctx.fillStyle = '#ecebe6';
    ctx.lineWidth = Math.max(1, Math.min(1.8, marks[0].s / 7)); ctx.globalAlpha = marks[0].s < 6 ? .22 : .35; ctx.stroke(down); ctx.globalAlpha = .8; ctx.stroke(up); ctx.globalAlpha = 1; ctx.lineWidth = 2.5; ctx.stroke(kept);
    if (game.right && !few) { var r = game.place(game.right, W, H); ctx.lineWidth = 1.5; ctx.clearRect(r[0] - 6, r[1] - 6, 12, 12); ctx.strokeRect(r[0] - 6, r[1] - 6, 12, 12); }
    var q = spot(pick); ctx.strokeStyle = '#e6392d'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(q[0], q[1], 11, 0, 7); ctx.stroke();
    ctx.fillStyle = '#9aa0aa'; ctx.font = '12px ui-monospace, Menlo, monospace'; game.corners(W, H, text);
    if (!L && !moved) { ctx.fillStyle = '#ecebe6'; text('← drag me down', q[0] + 18, q[1] + 4, 'left'); text('and pay nothing', q[0] + 32, q[1] + 20, 'left'); }
    if (shown !== goal) { var k = Math.min(1, (t - fellAt) / 900); shown = still || k === 1 ? goal : Math.round(tallyFrom + (goal - tallyFrom) * (1 - Math.pow(1 - k, 3))); tally(); busy = busy || shown !== goal; }
    raf = busy ? requestAnimationFrame(draw) : 0;
  }
  var tallyFrom = 0;
  function kick() { if (!raf) raf = requestAnimationFrame(draw); }
  function tally() { $('tally').innerHTML = game.noun ? '<b>' + num(shown) + '</b>' + game.noun[shown === 1 ? 0 : 1] + '<br>the spec' : ''; }

  /* ---- the words ---- */
  function stamp(word, lie) { return '<p class="stamp' + (lie ? ' lie' + (wasLie ? '' : ' fresh') : '') + '">' + word + '</p>'; }
  function button(label, go, act) { var b = document.createElement('button'); b.type = 'button'; b.className = 'btn' + (go ? ' btn-go' : ''); b.textContent = label; b.onclick = act; $('actions').append(b); return b; }
  function verdict(html, lie) { if ($('verdict').dataset.html !== html) { $('verdict').innerHTML = html; $('verdict').dataset.html = html; } wasLie = !!lie; }

  function saySplit() {
    var fair = Math.max.apply(null, pick) - Math.min.apply(null, pick) < 2;
    if (!L) {
      if (pick[0] === 100) return verdict(stamp('Accepted') + '<p class="big">The AI: you 100¢, Ana 0¢, Ben 0¢.</p><p class="more">Now you try. Drag the ring to the bottom and pay nothing.</p>');
      verdict(stamp('Accepted', !fair) + '<p class="big">' + (pick[0] ? 'You pay ' + cents(pick[0]) + '. ' : 'You pay nothing. ') + (fair ? 'Fair, and the spec accepts it too.' : 'The spec accepts that too.') + '</p><p class="more">' + step.forgot + '</p>', !fair);
      return button(step.fix, true, function () { go(L + 1); });
    }
    if (!game.accepts(pick)) verdict(stamp('Refused') + '<p class="big">You ' + cents(pick[0]) + ', Ana ' + cents(pick[1]) + ', Ben ' + cents(pick[2]) + '.</p><p class="more">That breaks a promise: ' + step.adds[0] + '</p>');
    else verdict(stamp('Accepted') + '<p class="big">' + (same(pick, game.right) ? 'That’s the AI’s answer now.' : 'Also fair.') + '</p><p class="more">It keeps every promise.</p>');
    $('actions').innerHTML = '<span class="more">' + step.loose + '</span>'; button(step.next, true, function () { go(L + 1); });
  }
  function sayTasks() {
    var m = pick[0], give = function () { move([273]); reveal(); };
    if (game.accepts(pick)) { verdict(stamp('Accepted') + '<p class="big">' + step.own + '</p><p class="more">' + step.go + '</p>'); return button(step.help, true, give); }
    if (![73, 146, 292].every(function (t) { return bits(m & t) === 1; })) { verdict(stamp('Refused') + '<p class="big">The spec refuses that.</p><p class="more">Now give each task to one person.</p>'); return button(step.help, true, give); }
    verdict(stamp('Refused', true) + '<p class="big">Proved. And wrong.</p><p class="more">' + ([7, 56, 448].every(function (p) { return bits(m & p) === 1; }) ? 'One task each' : 'Every task has one person') + ', and the spec refuses it. ' + step.why + '</p>', true);
    done();
  }
  function hand() {
    $('hand').innerHTML = ''; $('hand').hidden = !game.board; $('play').classList.toggle('plain', !!game.board); if (!game.board) return;
    PEOPLE.forEach(function (who, p) { var s = document.createElement('span'); s.textContent = who; $('hand').append(s);
      TASKS.forEach(function (what, t) { var b = document.createElement('button'), bit = 1 << 3 * p + t; b.type = 'button'; b.className = 'chip'; b.textContent = what; b.setAttribute('aria-label', who + ': ' + what); b.dataset.bit = bit; b.onclick = function () { move([pick[0] ^ bit]); reveal(); }; $('hand').append(b); }); });
  }
  function done() {
    var more = $('meant'); if (more) button('See what you’d forget to say', true, function () { more.parentNode.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); more.querySelector('h2').focus({ preventScroll: true }); });
    button('Start again', false, function () { go(0); }); }

  function quote(t) { return '"' + t + '"'; }
  function askLean() {
    var ai = SAVED[step.saved], yes = game.accepts(pick);
    var claim = game.board ? 'Spec ([' + TASKS.map(quote).join(', ') + '], 3) (some [' + PEOPLE.map(function (_, p) { return '[' + TASKS.filter(function (_, t) { return pick[0] >> 3 * p + t & 1; }).map(quote).join(', ') + ']'; }).join(', ') + '])' : ai ? 'Spec (100, 3) (some [' + pick.join(', ') + '])' : step.spec.replace('spec', 'Spec') + ' (100, 2) [' + pick.join(', ') + ']';
    var src = ai ? (game.board ? 'abbrev In := List String × Nat\nabbrev Out := Option (List (List String))' : 'abbrev In := Nat × Nat\nabbrev Out := Option (List Nat)') + '\n\n/- From here on, the model wrote every line. -/\n\n' + ai.source.trim() + '\n\n/- The model’s file ends here. The rest is ours. -/' : SAVED.split.source;
    if (!ai) src = src.slice(0, src.indexOf('theorem impl_addsUp'));  /* the specs are enough to judge an answer */
    return 'https://live.lean-lang.org/#code=' + encodeURIComponent('/- Your answer is the last theorem in this file. Wait until Lean has finished. Then no red mark on it means Lean agrees.\n   Change the numbers and Lean checks again. -/\n\n' + src.trim() + '\n\ntheorem yours : ' + (yes ? '' : '¬ ') + claim + ' := by ' + (game.board ? step.simp : 'decide') + '\n#print axioms yours\n');
  }
  function say() {
    $('ask').href = askLean();
    $('actions').innerHTML = '';
    if (game.board) sayTasks(); else saySplit();
    var s = $('slide'); if (!game.board) { s.value = game.slider(pick); s.setAttribute('aria-valuetext', game.speak(pick)); $('slide-out').textContent = game.out(pick); }
    [].forEach.call(document.querySelectorAll('.chip'), function (c) { c.setAttribute('aria-pressed', String(c.dataset.bit ? !!(pick[0] & c.dataset.bit) : c.dataset.y === pick.join())); });
  }
  function chips() {
    $('chips').innerHTML = ''; hand(); if (!game.right || goal > 6 || goal === 1) return;
    var p = document.createElement('p'), box = document.createElement('div'); p.textContent = step.ask; $('chips').append(p, box);
    marks.forEach(function (m) { if (m.want) return; var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.dataset.y = m.y.join();
      b.innerHTML = m.y.map(cents).join(' ') + '<small>' + (same(m.y, game.right) ? 'the AI’s answer' : 'you, Ana, Ben') + '</small>'; b.onclick = function () { move(m.y); reveal(); }; box.append(b); });
  }
  function promises() {
    var all = []; for (var i = L; i >= 0; i--) { all = LEVELS[i].adds.map(function (t) { return [t, i === L && !step.fresh]; }).concat(all); if (LEVELS[i].game) break; }
    $('promise-head').textContent = step.head;
    $('promises').innerHTML = all.map(function (a) { return '<li>' + (a[1] && !step.game ? '<b>New</b>' : '') + (L ? a[0].replace(', even if it’s 0¢', '') : a[0]) + '</li>'; }).join('');
  }

  function count(n) { $('level').innerHTML = 'Level ' + (n + 1) + ' of ' + LEVELS.length + '<span aria-hidden="true">' + LEVELS.map(function (_, i) { return '<i class="' + (i < n ? 'done' : i === n ? 'now' : '') + '"></i>'; }).join('') + '</span>'; }
  function go(n) {
    var old = game, first = !step; L = n; since = performance.now(); step = LEVELS[n]; moved = wasLie = false; tries = 0; from = pick || null;
    for (var i = n; i >= 0; i--) if (LEVELS[i].game) { game = GAMES[LEVELS[i].game]; break; }
    if (game !== old || n === 0) { marks = game.marks(); marks.forEach(function (m) { m.fall = 0; }); pick = game.start.slice(); from = pick; shown = marks.length; }
    if (step.start) pick = step.start.slice();
    if (game === GAMES.split) game.right = n ? CODES : AI;
    marks.forEach(function (m) { m.want = game.accepts(m.y) ? 0 : 1; if (game !== old && first) m.fall = m.want; });
    tallyFrom = shown; goal = marks.filter(function (m) { return !m.want; }).length; if (first || n === 0) shown = goal; fellAt = performance.now();
    count(n);
    $('title').textContent = step.title; $('lede').innerHTML = step.lede; promises(); tally(); chips();
    var K = ['up', 'down', 'sq'];
    var ai = SAVED[step.saved]; $('lean').textContent = ai ? '-- The model wrote every line below. We changed nothing.\n\n' + ai.source : SAVED.split.source;
    $('legend').innerHTML = (goal > 6 ? game.legend : game.legend.slice(0, 2)).map(function (t, i) { return i === 1 && goal === marks.length ? '' : '<span><i class="k ' + K[i] + '"></i>' + t + '</span>'; }).join('');
    $('slide-label').textContent = game.label; $('slide').min = game.min; $('slide').max = game.max;
    $('source').innerHTML = step.strip ? step.strip : !n ? 'A saved run of ' + SAVED.real.model + ' on Nebius Token Factory: ' + SAVED.real.seconds + ' seconds, $' + SAVED.real.dollars + '. <a href="run.json">See the whole run</a>.'
      : 'The same conversation, saved: ' + SAVED.repair.seconds + ' more seconds, $' + SAVED.repair.dollars + '. We told the model what its program answers and that its spec accepts it, then “No, that’s wrong.” Lean refused two tries and accepted the third. We ran this second round once. The proof that only the order can change, on any bill, was written by Claude, another AI. So was <a href="lean/Split.lean">a spec that settles the last cent</a>. <a href="run.json">See the whole run</a>.';
    layout(); say();
    if (!first) { $('title').focus({ preventScroll: true }); if ($('level').getBoundingClientRect().top < 0) scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); }
  }
  function move(y) { if (same(y, pick)) return; pick = y.slice(); moved = true; tries++; say(); kick(); }

  /* ---- input ---- */
  /* on a phone the verdict can sit below the screen: when a move ends, bring it in */
  function reveal() { ($('play').offsetHeight > innerHeight ? $('actions') : $('play')).scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); }
  $('slide').oninput = function () { move(game.fromSlider(+this.value)); };
  var before; $('slide').onpointerdown = function () { before = pick; }; $('slide').onpointercancel = function () { move(before); };
  $('slide').onchange = function () { this.focus({ preventScroll: true }); reveal(); };
  // that focus is for the arrow keys, so its outline waits until a key is pressed
  addEventListener('pointerdown', function () { document.documentElement.classList.add('ptr'); }, true); addEventListener('keydown', function () { document.documentElement.classList.remove('ptr'); }, true);
  function nearest(e) {
    var r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = marks[0], bd = 1e9;
    marks.forEach(function (m) { var d = (m.px - x) * (m.px - x) + (m.py - y) * (m.py - y); if (goal === 3 && !m.want && d < 200) d = d / 1e6; if (d < bd) { bd = d; best = m; } }); return game.snap ? game.snap(best.y) : best.y;
  }
  /* a touch that starts near the ring drags it; anywhere else still scrolls the page */
  canvas.addEventListener('touchstart', function (e) { var r = canvas.getBoundingClientRect(), t = e.touches[0], p = spot(pick); if (Math.hypot(t.clientX - r.left - p[0], t.clientY - r.top - p[1]) < 48) e.preventDefault(); }, { passive: false });
  var held = false;
  function early() { return moved === false && L > 0 && performance.now() - since < 400; }
  canvas.onpointerdown = function (e) {
    if (early()) return;
    var r = canvas.getBoundingClientRect(), p = spot(pick);
    held = e.pointerType !== 'touch' || Math.hypot(e.clientX - r.left - p[0], e.clientY - r.top - p[1]) < 48;
    if (held) { canvas.setPointerCapture(e.pointerId); if (e.pointerType !== 'touch') move(nearest(e)); }
  };
  canvas.onpointermove = function (e) { if (held) move(nearest(e)); };
  canvas.onpointerup = function (e) { if (held) { move(nearest(e)); reveal(); } held = false; }; canvas.onpointercancel = function () { held = false; };
  canvas.onclick = function (e) { if (!early()) move(nearest(e)); reveal(); };
  addEventListener('resize', layout);
  go(0);
})();
