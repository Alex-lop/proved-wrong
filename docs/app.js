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
  var TYPES = '-- These two types are ours.\nabbrev In := Nat × Nat\nabbrev Out := Option (List Nat)', L = 0, since = 0, step, pick, moved = false;

  /* even shares, extra cents first: only used to place the ring and name the code's own answer in step 2 */
  function split(c, n) { return Array.from({ length: n }, function (_, i) { return Math.floor(c / n) + (i < c % n ? 1 : 0); }); }


  /* ---- the game: which marks to draw, where, and what a slider position means ---- */
  var sets = {}, CODES = split(100, 3), AI = SAVED.real.gives;
  Object.keys(SAVED.split.accepts).forEach(function (k) { sets[k] = new Set(SAVED.split.accepts[k]); });
  var game = {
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
  };

  /* ---- the picture ---- */
  var canvas = $('marks'), ctx = canvas && canvas.getContext('2d'), marks = [], W = 0, H = 0, raf = 0, last = 0, fellAt = 0, from = null, shown = 0, goal = 0;
  function layout() {
    var d = Math.min(devicePixelRatio || 1, 2); W = canvas.clientWidth; H = canvas.clientHeight;
    canvas.width = W * d; canvas.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0);
    marks.forEach(function (m) { var p = spot(m.y); m.px = p[0]; m.py = p[1]; m.s = p[2]; }); kick();
  }
  /* the last few answers stand a cent apart, too close to see: set them 15px apart around their middle */
  function spot(y) {
    var p = game.place(y, W, H); if (goal !== 3 || !game.accepts(y)) return p;
    var c = game.place([100 / 3, 100 / 3, 100 / 3], W, H), k = 15 / p[2]; return [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k, p[2]];
  }
  function text(s, x, y, align) { var half = ctx.measureText(s).width / 2; ctx.textAlign = align; ctx.fillText(s, align === 'center' ? Math.max(half, Math.min(W - half, x)) : x, y); } // keeps the corner labels on a narrow screen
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
    var q = spot(pick); ctx.strokeStyle = even(pick) ? '#ecebe6' : '#e6392d'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(q[0], q[1], 11, 0, 7); ctx.stroke(); // red: not a fair split
    ctx.fillStyle = '#9aa0aa'; ctx.font = '12px ui-monospace, Menlo, monospace'; game.corners(W, H, text);
    if (!L && !moved) { ctx.fillStyle = '#ecebe6'; text('← drag me down', q[0] + 18, q[1] + 4, 'left'); text('and pay nothing', q[0] + 32, q[1] + 20, 'left'); }
    if (shown !== goal) { var k = Math.min(1, (t - fellAt) / 900); shown = still || k === 1 ? goal : Math.round(tallyFrom + (goal - tallyFrom) * (1 - Math.pow(1 - k, 3))); tally(); busy = busy || shown !== goal; }
    raf = busy ? requestAnimationFrame(draw) : 0;
  }
  var tallyFrom = 0;
  function even(y) { return Math.max.apply(null, y) - Math.min.apply(null, y) < 2; }
  function kick() { if (!raf) raf = requestAnimationFrame(draw); }
  function tally() { $('tally').innerHTML = '<b>' + num(shown) + '</b>' + game.noun[shown === 1 ? 0 : 1] + '<br>the spec'; }

  /* ---- the words ---- */
  function stamp(word) { return '<p class="stamp">' + word + '</p>'; }
  function button(label, go, act) { var b = document.createElement('button'); b.type = 'button'; b.className = 'btn' + (go ? ' btn-go' : ''); b.textContent = label; b.onclick = act; $('actions').append(b); return b; }
  function verdict(html) { if ($('verdict').dataset.html !== html) { $('verdict').innerHTML = html; $('verdict').dataset.html = html; } }

  function saySplit() {
    var fair = even(pick);
    if (!L) {
      if (pick[0] === 100) return verdict(stamp('Accepted') + '<p class="big">The AI: you 100¢, Ana 0¢, Ben 0¢.</p><p class="more">Now you try. Drag the ring to the bottom and pay nothing.</p>');
      verdict(stamp('Accepted') + '<p class="big">' + (pick[0] ? 'You pay ' + cents(pick[0]) : 'You pay nothing') + ', Ana ' + cents(pick[1]) + ', Ben ' + cents(pick[2]) + '. ' + (fair ? 'That’s fair. But the spec accepts all the others, too.' : 'The spec accepts that too.') + '</p><p class="more">' + step.forgot + '</p>');
      return button(fair ? 'Tell the AI its own answer is wrong' : step.fix, true, function () { go(L + 1); });
    }
    if (!game.accepts(pick)) verdict(stamp('Refused') + '<p class="big">You ' + cents(pick[0]) + ', Ana ' + cents(pick[1]) + ', Ben ' + cents(pick[2]) + '.</p><p class="more">That breaks a promise: ' + step.adds[0] + '</p>');
    else verdict(stamp('Accepted') + '<p class="big">' + (same(pick, game.right) ? 'That’s the AI’s answer now.' : 'Also fair.') + '</p><p class="more">It keeps every promise.</p>');
    button('What did you forget to say?', true, function () {
      var bill = [].find.call($('meant').querySelectorAll('nav button'), function (b) { return b.textContent === 'split a bill between friends'; }); if (bill) bill.click(); // the same story goes on
      $('meant').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); $('meant').querySelector('h2').focus({ preventScroll: true }); }); button(step.next, false, function () { var h = $('fair-title'); h.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); h.focus({ preventScroll: true }); });
  }

  /* the model's file with the visitor's answer as one more theorem, opened in Lean's own web editor */
  function askLean(ai, types, claim, yes, by) {
    return 'https://live.lean-lang.org/#code=' + encodeURIComponent('/- Your answer is the last theorem in this file. Wait until Lean has finished. Then no red mark on it means Lean agrees.\n   Change the numbers and Lean checks again. -/\n\n' + types + '\n\n/- From here on, the model wrote every line. -/\n\n' + ai.source.trim() + '\n\n/- The model’s file ends here. The rest is ours. -/\n\ntheorem yours : ' + (yes ? '' : '¬ ') + claim + ' := by ' + by + '\n#print axioms yours\n');
  }
  function say() {
    $('ask').href = askLean(SAVED[step.saved], TYPES, 'Spec (100, 3) (some [' + pick.join(', ') + '])', game.accepts(pick), 'decide');
    $('actions').innerHTML = ''; saySplit();
    var s = $('slide'); s.value = game.slider(pick); s.setAttribute('aria-valuetext', game.speak(pick)); $('slide-out').textContent = game.out(pick);
    [].forEach.call($('chips').querySelectorAll('.chip'), function (c) { c.setAttribute('aria-pressed', c.dataset.y === pick.join()); });
  }
  function chips() {
    $('chips').innerHTML = ''; if (goal > 6) return;
    var p = document.createElement('p'), box = document.createElement('div'); p.textContent = step.ask; $('chips').append(p, box);
    marks.forEach(function (m) { if (m.want) return; var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.dataset.y = m.y.join();
      b.innerHTML = m.y.map(cents).join(' ') + '<small>' + (same(m.y, game.right) ? 'the AI’s answer' : 'you, Ana, Ben') + '</small>'; b.onclick = function () { move(m.y); reveal(); }; box.append(b); });
  }
  function promises() {
    var all = []; for (var i = 0; i <= L; i++) all = all.concat(LEVELS[i].adds.map(function (t) { return [t, i === L]; }));
    $('promise-head').textContent = step.head;
    $('promises').innerHTML = all.map(function (a) { return '<li>' + (a[1] && L ? '<b>New</b>' : '') + (L ? a[0].replace(', even if it’s 0¢', '') : a[0]) + '</li>'; }).join('');
  }

  function go(n) {
    var first = !step; L = n; since = performance.now(); step = LEVELS[n]; moved = false; from = pick || null;
    if (n === 0) { marks = game.marks(); marks.forEach(function (m) { m.fall = 0; }); pick = game.start.slice(); from = pick; shown = marks.length; }
    game.right = n ? CODES : AI;
    marks.forEach(function (m) { m.want = game.accepts(m.y) ? 0 : 1; if (first) m.fall = m.want; });
    tallyFrom = shown; goal = marks.filter(function (m) { return !m.want; }).length; if (first || n === 0) shown = goal; fellAt = performance.now();
    $('title').textContent = step.title; $('lede').innerHTML = step.lede; promises(); tally(); chips();
    var K = ['up', 'down', 'sq'];
    $('lean').textContent = TYPES + '\n\n-- The model wrote every line below. We changed nothing.\n\n' + SAVED[step.saved].source;
    $('legend').innerHTML = (goal > 6 ? game.legend : game.legend.slice(0, 2)).map(function (t, i) { return i === 1 && goal === marks.length ? '' : '<span><i class="k ' + K[i] + '"></i>' + t + '</span>'; }).join('');
    $('slide-label').textContent = game.label; $('slide').min = game.min; $('slide').max = game.max;
    $('source').innerHTML = !n ? 'We asked DeepSeek V4 Pro four times to “split an amount of cents into n shares”. The bill and the names are ours. Two of the four programs make you pay it all. Lean accepted this one’s proof on the second try, and judged all 5,151 splits. <a href="run.json">See the whole run</a>.'
      : 'The same conversation, saved. We told the model what its program answers and that its spec accepts it, then “No, that’s wrong.” Lean refused two tries and accepted the third. We ran this second round once. <a href="run.json">See the whole run</a>.';
    layout(); say();
    if (!first) { $('title').focus({ preventScroll: true }); scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); }
  }
  function move(y) { if (same(y, pick)) return; pick = y.slice(); moved = true; say(); kick(); }

  /* ---- input ---- */
  /* on a phone the verdict can sit below the screen: when a move ends, bring it in */
  function reveal() { ($('play').offsetHeight > innerHeight ? $('actions') : $('play')).scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); }
  if (canvas) { // lean.html has only the tasks further down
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
  }

  /* ---- lean.html: three tasks, three people. Bit 3 * person + task says that this person gets this task ---- */
  if ($('hand')) (function () {
    var types = '-- These two types are ours.\nabbrev In := List String × Nat\nabbrev Out := Option (List (List String))', PEOPLE = ['You', 'Ana', 'Ben'], TASKS = ['Dishes', 'Groceries', 'Trash'], now = 511, ai = SAVED.r38, quote = function (t) { return '"' + t + '"'; };
    var one = function (sets) { return sets.every(function (m) { m &= now; return m && !(m & (m - 1)); }); }; // exactly one bit of each set
    function press(m) { now = m; tell(); }
    function tell() {
      var yes = ai.says[now] === '1', all = one([73, 146, 292]), hog = PEOPLE.filter(function (_, p) { return now === 7 << 3 * p; })[0], // hog: one person does everything
         act = $('t-actions');
      $('t-verdict').innerHTML = yes ? stamp('Accepted') + '<p class="big">The AI: everybody does everything.</p><p class="more">Now you try. Give each task to one person.</p>'
        : hog ? stamp('Refused') + '<p class="big">' + (hog === 'You' ? 'You do' : hog + ' does') + ' everything.</p><p class="more">The spec refuses that. Now split the work.</p>'
        : all ? stamp('Refused') + '<p class="big">Proved. And wrong.</p><p class="more">' + (one([7, 56, 448]) ? 'One task each' : 'Every task has one person') + ', and the spec refuses it. It only accepts “whatever the program gives”: everybody does everything. That’s like a test that checks a function against itself.</p>'
        : stamp('Refused') + '<p class="big">The spec refuses that.</p><p class="more">Now give each task to one person.</p>';
      var b = document.createElement('button'), fair; b.type = 'button'; fair = all && !hog && !yes; b.className = 'btn' + (fair ? '' : ' btn-go'); b.textContent = fair ? 'Back to the AI’s answer' : 'One task each'; b.onclick = function () { press(fair ? 511 : 273); act.firstChild.focus({ preventScroll: true }); }; act.replaceChildren(b);
      [].forEach.call($('hand').querySelectorAll('.chip'), function (c) { c.setAttribute('aria-pressed', !!(now & c.dataset.bit)); });
      $('t-ask').href = askLean(ai, types, 'Spec ([' + TASKS.map(quote).join(', ') + '], 3) (some [' + PEOPLE.map(function (_, p) { return '[' + TASKS.filter(function (_, t) { return now >> 3 * p + t & 1; }).map(quote).join(', ') + ']'; }).join(', ') + '])', yes, 'simp [Spec, impl, List.replicate]');
    }
    PEOPLE.forEach(function (who, p) { var s = document.createElement('span'); s.textContent = who; $('hand').append(s);
      TASKS.forEach(function (what, t) { var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = what; b.setAttribute('aria-label', who + ': ' + what); b.dataset.bit = 1 << 3 * p + t; b.onclick = function () { press(now ^ b.dataset.bit); }; $('hand').append(b); }); });
    $('t-lean').textContent = types + '\n\n-- The model wrote every line below. We changed nothing.\n\n' + ai.source; tell();
  })();
})();
