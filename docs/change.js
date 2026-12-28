/* "Change the request": four versions of one request, 100 saved replies each. The marks come from data-marks on each radio button, one letter a reply.
   The programs themselves are in change-data.js, fetched only when someone opens one. */
(function () {
  'use strict';
  var root = document.getElementById('change'); if (!root) return;
  var $ = function (s) { return root.querySelector(s); }, asks = [].slice.call(root.querySelectorAll('input[name=ask]')), marks = [].slice.call(root.querySelectorAll('.tries i')), box = $('.reply'), at = 0, open = -1, v = 0;
  var CLASS = { a: 'all', o: 'odd', w: 'cut', b: 'cut', c: 'cut', e: 'even' }, SAYS = { a: 'It makes one person pay everything.', o: 'It splits unevenly.', w: 'It loses cents.', b: 'It doesn’t run.', c: 'The reply was cut off at our length limit.', e: 'It splits evenly.' };
  function show() {
    v = asks.findIndex(function (a) { return a.checked; }); var m = asks[v].dataset.marks;
    root.querySelectorAll('[data-from], [data-only]').forEach(function (e) { e.classList.toggle('off', e.dataset.only ? v !== +e.dataset.only : v < +e.dataset.from); });
    marks.forEach(function (e, i) { e.className = CLASS[m[i]]; });
    $('.n').textContent = asks[v].dataset.n; $('.note').textContent = asks[v].dataset.note; $('.rest').textContent = 'Of the rest, ' + asks[v].dataset.say; box.hidden = true; mark(-1);
  }
  function mark(i) { if (open >= 0) marks[open].removeAttribute('data-open'); open = i; if (i >= 0) marks[i].setAttribute('data-open', ''); }
  function load() { return window.CHANGE ? Promise.resolve() : new Promise(function (ok, no) { var s = document.createElement('script'); s.src = 'change-data.js'; s.onload = ok; s.onerror = no; document.head.append(s); }); }
  function pick(i) {
    at = i; mark(i); var was = v, letter = asks[v].dataset.marks[i];
    load().then(function () { if (was !== v || open !== i) return;
      $('.which').textContent = 'Reply ' + (i + 1) + ' of ' + marks.length + '. ' + SAYS[letter]; $('.reply code').textContent = window.CHANGE[v][i] || 'This reply is empty.'; box.hidden = false; },
      function () { $('.which').textContent = 'The saved programs didn’t load.'; $('.reply code').textContent = ''; box.hidden = false; });
  }
  asks.forEach(function (a) { a.onchange = show; });
  var row = $('.tries');
  row.onclick = function (e) { var i = marks.indexOf(e.target); if (i >= 0) pick(i); };
  // one stop for the Tab key; the arrows walk through the replies
  row.onkeydown = function (e) { var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (e.key === 'Enter' || e.key === ' ') d = 0; if (d === undefined) return;
    e.preventDefault(); pick(open < 0 ? at : Math.max(0, Math.min(marks.length - 1, open + d))); };
  show();
})();
