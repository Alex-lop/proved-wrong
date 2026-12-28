/* The engine. It asks SAVED (what Lean printed) for every verdict and decides nothing itself. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var calm = matchMedia('(prefers-reduced-motion: reduce)');
  var cents = function (n) { return n + '¢'; }, same = function (a, b) { return a.join() === b.join(); };
  var num = function (n) { return n.toLocaleString('en-US'); };
  var L = 0, step, game, pick, moved = false, fine = false, tries = 0, wasLie = false;

  /* even shares, extra cents first: only used to place the ring and name the code's own answer in levels 2 and 3 */
  function split(c, n) { return Array.from({ length: n }, function (_, i) { return Math.floor(c / n) + (i < c % n ? 1 : 0); }); }
  var calendar = function (y) { return new Date(Date.UTC(y, 1, 29)).getUTCMonth() === 1; };

  /* ---- games: which marks to draw, where, and what a slider position means ---- */
  var sets = {}, who = ['you', 'Ana', 'Ben'], CODES = split(100, 3), AI = SAVED.real.gives;
  Object.keys(SAVED.split.accepts).forEach(function (k) { sets[k] = new Set(SAVED.split.accepts[k]); });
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
      legend: ['accepted', 'refused', 'the AI’s answer'], noun: ['way to split $1 passes', 'ways to split $1 pass']
    },
    leap: {
      right: null, start: [2024], min: 1900, max: 2100, label: 'Year',
      marks: function () { var m = []; for (var y = 1900; y <= 2100; y++) m.push({ y: [y] }); return m; },
      accepts: function (y) { return SAVED.leap.says[y[0] - SAVED.leap.first] === '1'; },
      /* 20 years to a row, so the century years all stand in the first column */
      place: function (y, W, H) { var n = y[0] - 1900, w = (W - 44) / 20, h = H / 11; return [44 + (n % 20 + .5) * w, (Math.floor(n / 20) + .5) * h, Math.min(w, h)]; },
      corners: function (W, H, text) { for (var r = 0; r < 11; r++) text(1900 + r * 20, 0, (r + .5) * H / 11 + 4, 'left'); },
      slider: function (y) { return y[0]; }, out: function (y) { return y[0]; }, speak: function (y) { return String(y[0]); }, fromSlider: function (v) { return [v]; },
      legend: ['it says leap year', 'it says no']
    }
  };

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
    ctx.fillStyle = '#9aa0aa'; ctx.font = '11px ui-monospace, Menlo, monospace'; game.corners(W, H, text);
    if (shown !== goal) { var k = Math.min(1, (t - fellAt) / 900); shown = still || k === 1 ? goal : Math.round(tallyFrom + (goal - tallyFrom) * (1 - Math.pow(1 - k, 3))); tally(); busy = busy || shown !== goal; }
    raf = busy ? requestAnimationFrame(draw) : 0;
  }
  var tallyFrom = 0;
  function kick() { if (!raf) raf = requestAnimationFrame(draw); }
  function tally() { $('tally').innerHTML = game.noun ? '<b>' + num(shown) + '</b>' + game.noun[shown === 1 ? 0 : 1] + '<br>the proof' : ''; }

  /* ---- the words ---- */
  function stamp(word, lie) { return '<p class="stamp' + (lie ? ' lie' + (wasLie ? '' : ' fresh') : '') + '">' + word + '</p>'; }
  function button(label, go, act) { var b = document.createElement('button'); b.type = 'button'; b.className = 'btn' + (go ? ' btn-go' : ''); b.textContent = label; b.onclick = act; $('actions').append(b); return b; }
  function verdict(html, lie) { if ($('verdict').dataset.html !== html) { $('verdict').innerHTML = html; $('verdict').dataset.html = html; } wasLie = !!lie; }

  function saySplit() {
    var fair = Math.max.apply(null, pick) - Math.min.apply(null, pick) < 2;
    if (!L) {
      if (pick[0] === 100) return verdict(stamp('Accepted') + '<p class="big">The AI: you 100¢, Ana 0¢, Ben 0¢.</p><p class="more">Now you try. Drag the ring to the bottom and pay nothing.</p>');
      verdict(stamp('Accepted', !fair) + '<p class="big">' + (pick[0] ? 'You pay ' + cents(pick[0]) + '. ' : 'You pay nothing. ') + (fair ? 'Fair, and it passes too.' : 'The same proof accepts that too.') + '</p><p class="more">' + step.forgot + '</p>', !fair);
      return button(step.fix, true, function () { go(1); });
    }
    if ((L === 2 || fine) && !moved) return verdict('<p class="big">Proved means it keeps its promises. Someone still has to choose them.</p>');
    if (!game.accepts(pick)) verdict(stamp('Refused') + '<p class="big">It breaks a promise:</p><p class="more">' + LEVELS[fair ? 2 : 1].adds[0] + '</p>');
    else verdict(stamp('Accepted') + '<p class="big">' + (same(pick, game.right) ? 'That’s what the code gives.' : 'Also fair.') + '</p>');
    if (L === 1 && !fine) { button(step.fix, false, function () { go(2); }); button(step.fine, false, stop); }
  }
  function sayLeap() {
    var y = pick[0], says = game.accepts(pick), truth = calendar(y);
    if (says !== truth) {
      verdict(stamp('Proved. And wrong.', true) + '<p class="big">You found it. ' + y + ' was a leap year, and the program says no.</p><p class="more">The spec refuses the right answer, because nobody wrote down the rule for years that 400 divides.</p>', true);
      $('title').textContent = step.doneTitle; $('lede').textContent = step.doneLede; done(); return;
    }
    if (!moved) return verdict('<p class="big">Tap a year, or slide.</p>');
    verdict('<p class="big">' + y + (says ? ': leap year. ' : ': not a leap year. ') + 'Correct.</p>' + (tries > 3 ? '<p class="more">Hint: try the years that end in 00.</p>' : ''));
    if (tries > 12) button('Show me', false, function () { pick = [2000]; say(); kick(); });
  }
  function done() {
    var more = $('meant'); if (more) button('What did you forget to say?', true, function () { more.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); more.querySelector('h2').focus({ preventScroll: true }); });
    button('Start again', false, function () { go(0); }); }

  function askLean() {
    var ai = [SAVED.real, SAVED.repair][L], yes = game.accepts(pick), leap = game === GAMES.leap;
    var claim = leap ? 'Spec ' + pick[0] + ' true' : ai ? 'Spec (100, 3) (some [' + pick.join(', ') + '])' : step.spec.replace('spec', 'Spec') + ' (100, 2) [' + pick.join(', ') + ']';
    var src = ai ? 'abbrev In := Nat × Nat\nabbrev Out := Option (List Nat)\n\n/- From here on, the model wrote every line. -/\n\n' + ai.source.trim() + '\n\n/- The model’s file ends here. The rest is ours. -/' : SAVED[leap ? 'leap' : 'split'].source;
    if (!leap && !ai) src = src.slice(0, src.indexOf('theorem impl_addsUp'));  /* the specs are enough to judge an answer */
    return 'https://live.lean-lang.org/#code=' + encodeURIComponent('/- Your answer is the last theorem in this file. No red mark on it means Lean agrees.\n   Change the numbers and Lean checks again. -/\n\n' + src.trim() + '\n\ntheorem yours : ' + (yes ? '' : '¬ ') + claim + ' := by decide\n#print axioms yours\n');
  }
  function say() {
    $('ask').href = askLean();
    $('actions').innerHTML = '';
    if (step.game === 'leap') sayLeap(); else saySplit();
    if (step.next || fine) button(LEVELS[2].next, true, function () { go(3); });
    var s = $('slide'); s.value = game.slider(pick); s.setAttribute('aria-valuetext', game.speak(pick)); $('slide-out').textContent = game.out(pick);
    [].forEach.call(document.querySelectorAll('.chip'), function (c) { c.setAttribute('aria-pressed', String(c.dataset.y === pick.join())); });
  }
  function chips() {
    $('chips').innerHTML = ''; if (!game.right || goal > 6 || goal === 1) return;
    var p = document.createElement('p'), box = document.createElement('div'); p.textContent = fine ? 'Still passing:' : step.ask; $('chips').append(p, box);
    marks.forEach(function (m) { if (m.want) return; var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.dataset.y = m.y.join();
      b.innerHTML = m.y.map(cents).join(' ') + '<small>' + (same(m.y, game.right) ? 'the AI’s answer' : 'you, Ana, Ben') + '</small>'; b.onclick = function () { move(m.y); reveal(); }; box.append(b); });
  }
  function promises() {
    var all = []; for (var i = L; i >= 0; i--) { all = LEVELS[i].adds.map(function (t) { return [t, i === L && !step.fresh]; }).concat(all); if (LEVELS[i].game) break; }
    $('promise-head').textContent = step.head;
    $('promises').innerHTML = all.map(function (a) { return '<li>' + (a[1] && !step.game && !fine ? '<b>New</b>' : '') + a[0] + '</li>'; }).join('');
  }
  function stop() { fine = true; moved = false; count(2); chips(); promises(); $('title').textContent = step.fineTitle; $('lede').textContent = step.fineLede; say(); $('title').focus({ preventScroll: true }); scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); }

  function count(n) { $('level').innerHTML = 'Level ' + (n + 1) + ' of ' + LEVELS.length + '<span aria-hidden="true">' + LEVELS.map(function (_, i) { return '<i class="' + (i < n ? 'done' : i === n ? 'now' : '') + '"></i>'; }).join('') + '</span>'; }
  function go(n) {
    var old = game, first = !step; L = n; step = LEVELS[n]; fine = moved = wasLie = false; tries = 0; from = pick || null;
    for (var i = n; i >= 0; i--) if (LEVELS[i].game) { game = GAMES[LEVELS[i].game]; break; }
    if (game !== old || n === 0) { marks = game.marks(); marks.forEach(function (m) { m.fall = 0; }); pick = game.start.slice(); from = pick; shown = marks.length; }
    if (game === GAMES.split) game.right = n ? CODES : AI;
    if (n === 2) pick = game.right.slice();
    marks.forEach(function (m) { m.want = game.accepts(m.y) ? 0 : 1; if (game !== old && first) m.fall = m.want; });
    tallyFrom = shown; goal = marks.filter(function (m) { return !m.want; }).length; if (first || n === 0) shown = goal; fellAt = performance.now();
    count(n);
    $('title').textContent = step.title; $('lede').innerHTML = step.lede; promises(); tally(); chips();
    var name = game === GAMES.leap ? 'leap' : 'split', K = ['up', 'down', 'sq'];
    var ai = [SAVED.real, SAVED.repair][n]; $('lean').textContent = ai ? '-- The model wrote every line below. We changed nothing.\n\n' + ai.source : SAVED[name].source;
    $('legend').innerHTML = (goal > 6 ? game.legend : game.legend.slice(0, 2)).map(function (t, i) { return i === 1 && goal === marks.length ? '' : '<span><i class="k ' + K[i] + '"></i>' + t + '</span>'; }).join('');
    $('slide-label').textContent = game.label; $('slide').min = game.min; $('slide').max = game.max;
    $('source').innerHTML = !n ? 'A saved run of ' + SAVED.real.model + ' on Nebius Token Factory: ' + SAVED.real.seconds + ' seconds, $' + SAVED.real.dollars + '. The prompt asked for a spec “written naturally, the way you would explain it to a colleague”. ' + SAVED.real.odds + ' <a href="run.json">See the whole run</a>.'
      : n === 1 ? 'The same conversation, saved: ' + SAVED.repair.seconds + ' more seconds, $' + SAVED.repair.dollars + '. We told the model what its program answers and that its spec accepts it, then “No, that’s wrong.” Lean refused two tries and accepted the third. We ran this second round once. The proof that only the order can change, on any bill, was written by Claude, another AI. <a href="run.json">See the whole run</a>.'
      : name === 'split' ? 'DeepSeek didn’t write this last promise or its proof. Claude, another AI, did. Every accepted or refused mark is saved from Lean ' + SAVED.split.lean + '.'
      : 'Our own example, written to make this point. Lean ' + SAVED.leap.lean + ' checked the proofs. The right answers come from your browser’s calendar.';
    layout(); say();
    if (!first) { $('title').focus({ preventScroll: true }); if ($('level').getBoundingClientRect().top < 0) scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); }
  }
  function move(y) { if (same(y, pick)) return; pick = y.slice(); moved = true; tries++; say(); kick(); }

  /* ---- input ---- */
  /* on a phone the verdict can sit below the screen: when a move ends, bring it in */
  function reveal() { $('play').scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); }
  $('slide').oninput = function () { move(game.fromSlider(+this.value)); };
  $('slide').onchange = function () { this.focus({ preventScroll: true }); reveal(); };
  function nearest(e) {
    var r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = marks[0], bd = 1e9;
    marks.forEach(function (m) { var d = (m.px - x) * (m.px - x) + (m.py - y) * (m.py - y); if (d < bd) { bd = d; best = m; } }); return game.snap ? game.snap(best.y) : best.y;
  }
  /* a touch that starts near the ring drags it; anywhere else still scrolls the page */
  canvas.addEventListener('touchstart', function (e) { var r = canvas.getBoundingClientRect(), t = e.touches[0], p = spot(pick); if (Math.hypot(t.clientX - r.left - p[0], t.clientY - r.top - p[1]) < 48) e.preventDefault(); }, { passive: false });
  var held = false;
  canvas.onpointerdown = function (e) {
    var r = canvas.getBoundingClientRect(), p = spot(pick);
    held = e.pointerType !== 'touch' || Math.hypot(e.clientX - r.left - p[0], e.clientY - r.top - p[1]) < 48;
    if (held) { canvas.setPointerCapture(e.pointerId); if (e.pointerType !== 'touch') move(nearest(e)); }
  };
  canvas.onpointermove = function (e) { if (held) move(nearest(e)); };
  canvas.onpointerup = function (e) { if (held) { move(nearest(e)); reveal(); } held = false; }; canvas.onpointercancel = function () { held = false; };
  canvas.onclick = function (e) { move(nearest(e)); reveal(); };
  addEventListener('resize', layout);
  go(0);
})();
