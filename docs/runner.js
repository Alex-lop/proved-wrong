/* runPrograms(codes, tests) -> out[program][test], each the answer as JSON text, or '!' if it crashed or ran too long.
   The programs run in runner.html, in a sandboxed frame: never in this page. */
// The same answer is the same text, whatever order a program writes its fields in.
window.sameJson = function (v) { return JSON.stringify(v, function (_, x) { if (!x || typeof x !== 'object' || Array.isArray(x)) return x; var o = {}; Object.keys(x).sort().forEach(function (k) { o[k] = x[k]; }); return o; }); };
window.runPrograms = (function () {
  'use strict';
  // A program can replace JSON.stringify and answer with any text, which would end up as code in the tests we let you copy. So: JSON, undefined, or it counts as a crash.
  function checked(x) { try { return x === 'undefined' ? x : sameJson(JSON.parse(x)); } catch (e) { return '!'; } }
  var frame, ready, id = 0, waiting = {};
  function start() {
    return ready || (ready = new Promise(function (ok) {
      frame = document.createElement('iframe'); frame.setAttribute('sandbox', 'allow-scripts'); frame.hidden = true; frame.title = 'Runs saved programs';
      addEventListener('message', function (e) {
        if (e.source !== frame.contentWindow) return;
        if (e.data.ready) return ok();
        var f = waiting[e.data.id]; delete waiting[e.data.id]; if (f && Array.isArray(e.data.out)) f(e.data.out.map(function (o) { return o.map(checked); }));
      });
      frame.src = 'runner.html?v=8600a422'; document.body.append(frame);
    }));
  }
  return function (codes, tests) { return start().then(function () { return new Promise(function (ok) { waiting[++id] = ok; frame.contentWindow.postMessage({ id: id, codes: codes, tests: tests }, '*'); }); }); };
})();
