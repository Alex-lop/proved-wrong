/* "Change the request": four versions of one request, 100 saved replies each. The marks come from data-marks on each radio button, one letter a reply.
   "What did Lean accept?": 300 saved specs. The programs and the specs are in change-data.js, fetched only when someone opens one. */
(function () {
  'use strict';
  var root = document.getElementById('change'); if (!root) return;
  var $ = function (s) { return root.querySelector(s); }, list = function (s, e) { return [].slice.call((e || root).querySelectorAll(s)); };
  var CLASS = { a: 'all', w: 'cut', b: 'cut', e: 'even' }, SAYS = { a: 'It makes one person pay everything.', w: 'The shares don’t add up to the bill.', b: 'It doesn’t run.', x: 'It doesn’t run.', e: 'It splits it evenly.' };
  var loading; function load() { return loading = loading || new Promise(function (ok, no) { var s = document.createElement('script'); s.src = 'change-data.js?v=ec7ae248'; s.onload = ok; s.onerror = function () { loading = null; no(); }; document.head.append(s); }); }
  // a row of marks: a click opens one. It is one stop for the Tab key, and the arrows walk through it
  function walk(row, box, fill) {
    var marks = list('i', row), at = -1, wanted;
    function open(i) {
      close(); marks[at = wanted = i].setAttribute('data-open', '');
      var put = function (t) { if (wanted !== i) return; box.querySelector('.which').textContent = t[0]; box.querySelector('code').textContent = t[1]; box.hidden = false; if (t[2]) t[2](box.querySelector('pre')); };
      load().then(function () { put(fill(i)); }, function () { put(['The saved replies didn’t load.', '']); });
    }
    function close() { wanted = -1; if (at >= 0) marks[at].removeAttribute('data-open'); box.hidden = true; }
    row.onclick = function (e) { var i = marks.indexOf(e.target); if (i >= 0) open(i); };
    row.onkeydown = function (e) { var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1, Enter: 0, ' ': 0 }[e.key]; if (d === undefined) return; e.preventDefault(); open(Math.max(0, Math.min(marks.length - 1, at + d))); };
    return close;
  }
  var asks = list('input[name=ask]'), tries = list('.tries i'), v = 0;
  var shut = walk($('.tries'), $('.reply'), function (i) {
    return ['Reply ' + (i + 1) + ' of ' + tries.length + '. ' + SAYS[asks[v].dataset.marks[i]], window.CHANGE[v][i] || 'This reply is empty.', function (pre) { // open it at the program itself
      var t = pre.textContent, k = t.search(/^\s*(?:@\[.*\]\s*)?def impl\b/m); pre.scrollTop = k > 0 ? t.slice(0, k + 1).split('\n').length * parseFloat(getComputedStyle(pre).lineHeight) - 24 : 0; }];
  });
  function show() {
    v = asks.findIndex(function (a) { return a.checked; }); var a = asks[v].dataset;
    list('[data-from], [data-only]').forEach(function (e) { e.classList.toggle('off', e.dataset.only ? v !== +e.dataset.only : v < +e.dataset.from); });
    tries.forEach(function (e, i) { e.className = CLASS[a.marks[i]]; });
    $('.n').textContent = a.n; $('.note').textContent = a.note; $('.rest').textContent = 'Of the rest, ' + a.say; shut();
  }
  asks.forEach(function (a) { a.onchange = show; }); show();

  var box = document.getElementById('spec'), rows = list('.got', document), closers = rows.map(function (row, k) {
    return walk(row, box, function (i) { var t = window.THROUGH[k][i]; closers.forEach(function (c, j) { if (j !== k) c(); }); row.parentNode.append(box);
      return [(t[1] ? 'Lean accepted this one. ' : 'Lean didn’t accept this one. ') + SAYS[t[0]], t[2]]; });
  });

  // the board: a button for each function, and its panel below
  var fns = list('.fns button', document); fns.forEach(function (b) { b.onclick = function () { fns.forEach(function (x) { x.setAttribute('aria-pressed', x === b); document.getElementById(x.getAttribute('aria-controls')).hidden = x !== b; }); }; });
})();
