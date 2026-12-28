/* "Was the request just too vague?": four versions of one request, 100 saved replies each, one mark a reply. The letters and answers are on each .st-step.
   "Lean accepted 30 of 300": 300 saved specs. The programs and the specs are in change-data.js, fetched only when someone opens one. */
(function () {
  'use strict';
  var root = document.getElementById('steps'); if (!root) return;
  var $ = function (s, e) { return (e || root).querySelector(s); }, list = function (s, e) { return [].slice.call((e || root).querySelectorAll(s)); };
  var SAYS = { a: 'It makes one person pay everything.', w: 'The shares don’t add up to the bill.', b: 'It doesn’t run.', x: 'It doesn’t run.', e: 'It splits it evenly.' };
  var loading; function load() { return loading = loading || new Promise(function (ok, no) { var s = document.createElement('script'); s.src = 'change-data.js?v=dce54c46'; s.onload = ok; s.onerror = function () { loading = null; no(); }; document.head.append(s); }); }
  function nearest(marks, e) { var best = -1, near = Infinity; [].forEach.call(marks, function (m, i) { var r = m.getBoundingClientRect(), d = Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2); if (d < near) { near = d; best = i; } }); return best; } // the marks are too small for a finger
  // a row of marks: a click opens the nearest one. It is one stop for the Tab key, and the arrows walk through it
  function walk(row, box, fill) {
    var marks = list('i', row), at = -1, wanted;
    function open(i) {
      close(); marks[at = wanted = i].setAttribute('data-open', '');
      var put = function (t) { if (wanted !== i) return; box.querySelector('.which').textContent = t[0]; box.querySelector('code').textContent = t[1]; box.hidden = false; if (t[2]) t[2](box.querySelector('pre')); box.scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' }); };
      load().then(function () { put(fill(i)); }, function () { put(['The saved replies didn’t load.', '']); });
    }
    function close() { wanted = -1; if (at >= 0) marks[at].removeAttribute('data-open'); box.hidden = true; }
    row.onclick = function (e) { var i = nearest(marks, e); if (i >= 0) open(i); };
    row.onkeydown = function (e) { var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1, Enter: 0, ' ': 0 }[e.key]; if (d === undefined) return; e.preventDefault(); open(Math.max(0, Math.min(marks.length - 1, at + d))); };
    return close;
  }
  var calm = matchMedia('(prefers-reduced-motion: reduce)'), steps = list('.st-step'), button = $('button'), reply = $('.reply'), leave = null, wanted;
  function toImpl(pre) { // the program can start far down in the file. Long lines wrap, so we ask the browser where it is
    var t = pre.textContent, at = t.search(/^[ \t]*(?:@\[.*\]\s*)?def impl\b/m), range = document.createRange(); pre.scrollTop = 0; if (at < 0) return;
    range.setStart(pre.firstChild.firstChild, at); range.setEnd(pre.firstChild.firstChild, at + 3); pre.scrollTop = range.getBoundingClientRect().top - pre.getBoundingClientRect().top - 14;
  }
  function wrote(k, i) { // its reasoning comes first, if there's a quote for this program
    var box = $('.wrote'), n = ((window.NOTES || {})[k] || {})[i]; if (!box) return; box.hidden = !n; if (!n) return;
    $('blockquote', box).textContent = n[2]; $('.small', box).textContent = 'Character ' + n[0].toLocaleString('en-US') + ' of ' + n[1].toLocaleString('en-US') + ' in its reasoning.' + (n[3] ? ' Before that, it had planned an even split.' : '');
  }
  function read(k, i, el) { // the program behind a mark, right below the marks it belongs to
    var now = wanted = {}; load().then(function () { return window.CHANGE[k][i] || 'This reply is empty.'; }, function () { return 'The saved replies didn’t load.'; }).then(function (text) {
      if (now !== wanted) return; el.after(reply); $('.which').textContent = 'Reply ' + (i + 1) + ' of 100, a program in Lean. ' + SAYS[el.dataset.tries[i]] + (el.dataset.ok ? [' Lean didn’t accept the file.', ' Lean accepted the proof, but another part of the file doesn’t compile.', ' Lean accepted the whole file.'][el.dataset.ok[i]] : ''); $('code').textContent = text; reply.hidden = false; wrote(k, i); toImpl($('pre')); reply.scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' });
    });
  }
  /* One field: the marks, a range input for the keyboard, and a readout of what the chosen program answers.
     example = the kind of mark to show while nobody is pointing: the last one in the first row, right under the readout. */
  function draw(k, example) {
    var el = steps[k], tries = el.dataset.tries, answers = el.dataset.answers.split('|'), field = $('.st-field', el), marks = document.createElement('div'), range = document.createElement('input'), tip = document.createElement('p');
    marks.className = 'st-marks'; tip.className = 'st-tip'; tip.hidden = true;
    tries.split('').forEach(function (t, i) { var m = document.createElement('i'); m.dataset.t = t; m.style.setProperty('--d', Math.round(500 + 1900 * Math.pow(i / 100, .7)) + 'ms'); marks.append(m); });
    range.type = 'range'; range.min = 1; range.max = tries.length; range.value = 1; range.setAttribute('aria-label', el.dataset.asked + ', 100 programs. The arrow keys pick one, Enter shows it.');
    field.replaceChildren(marks, range, tip); matchMedia('(max-width: 1130px)').addEventListener('change', rest);
    function cols() { return +getComputedStyle(field).getPropertyValue('--cols'); }
    function rest() { show(example ? tries.lastIndexOf(example, cols() - 1) : -1); }
    function show(i) {
      var on = $('.st-on', marks); if (on) on.classList.remove('st-on');
      tip.hidden = i < 0; if (i < 0) return;
      marks.children[i].classList.add('st-on');
      var a = answers[i], lost = a && a.split(', ').reduce(function (left, share) { return left - share; }, 100), says = a ? a.replace(/\d+/g, '$&¢') : 'doesn’t run', of = '$1 for three' + (lost ? ', ' + lost + '¢ lost' : ' people');
      var small = document.createElement('small'), mark = document.createElement('i'); small.textContent = of; mark.dataset.t = tries[i]; tip.replaceChildren(small, mark, says);
      range.value = i + 1; range.setAttribute('aria-valuetext', 'Program ' + (i + 1) + '. ' + of + ': ' + says);
    }
    function choose(i) { if (leave && leave !== rest) leave(); leave = rest; show(i); }
    function at(e) { return nearest(marks.children, e); }
    marks.onpointerdown = marks.onpointermove = function (e) { var i = at(e); if (i >= 0) choose(i); };
    marks.onclick = function (e) { var i = at(e); if (i >= 0) { choose(i); read(k, i, el); } };
    marks.onpointerleave = function (e) { if (e.pointerType === 'mouse' && reply.hidden) rest(); };
    range.onfocus = function () { if (range.matches(':focus-visible')) choose(range.value - 1); };
    range.oninput = function () { choose(range.value - 1); };
    range.onkeydown = function (e) {
      if (e.key === 'Enter') return read(k, range.value - 1, el);
      var row = { ArrowUp: -1, ArrowDown: 1 }[e.key], to = range.value - 1 + row * cols(); if (row) { e.preventDefault(); if (marks.children[to]) choose(to); }
    };
    show(0); show(-1); return rest;
  }
  draw(0); draw(1); draw(2, 'a')();
  button.onclick = function () {
    var word = $('.st-gap b'), end = $('.st-end'), from = button.getBoundingClientRect(), byKey = button.matches(':focus-visible'), rest = draw(3, 'e'), says = steps[3].dataset.tries;
    if (leave) leave();
    root.classList.add('st-done'); $('b', end).textContent = '\u00a0';
    var to = word.getBoundingClientRect();
    if (!calm.matches) word.animate([{ transform: 'translate(' + (from.left + from.width / 2 - to.left - to.width / 2) + 'px,' + (from.top + from.height / 2 - to.top - to.height / 2) + 'px) scale(1.5)' }, { transform: 'none' }], { duration: 500, easing: 'cubic-bezier(.3,.9,.4,1)' });
    $(byKey ? 'input' : '.st-field', steps[3]).focus({ preventScroll: true });
    setTimeout(function () {
      if (leave !== rest) rest();
      root.classList.add('st-told'); if (!calm.matches) end.animate([{ opacity: 0 }, { opacity: 1 }], 500);
      $('.st-n', steps[3]).textContent = says.split('a').length - 1; $('b', end).textContent = 'With one more word, it never happened in 100 tries. 91 split it evenly, 7 don’t run and 2 lose a few cents.';
    }, calm.matches ? 0 : 2700);
  };

  var box = document.getElementById('spec'), rows = list('.got', document), closers = rows.map(function (row, k) {
    return walk(row, box, function (i) { var t = window.THROUGH[k][i]; closers.forEach(function (c, j) { if (j !== k) c(); }); row.after(box);
      return [['', 'Lean accepted the whole file. ', 'Lean accepted the whole file, after we removed two repeated lines. ', 'Lean accepted the proof, but another part of the file doesn’t compile. '][t[1]] + SAYS[t[0]], window.CHANGE[t[2]][t[3]] || 'This reply is empty.', toImpl]; });
  });

  // the board: a button for each function, with its panel below. In one panel you can try answers; each button carries what Lean said about it
  var one = function (all, now) { all.forEach(function (x) { x.setAttribute('aria-pressed', x === now); }); };
  var fns = list('.fns [aria-controls]', document); fns.forEach(function (b) { b.onclick = function () { one(fns, b); fns.forEach(function (x) { document.getElementById(x.getAttribute('aria-controls')).hidden = x !== b; }); }; });
  var tries = list('.beat button', document); tries.forEach(function (b) { b.onclick = function () { one(tries, b); $('.beat p[role=status]', document).textContent = b.dataset.says; }; });
})();
