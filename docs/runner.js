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
      frame = document.createElement('iframe'); frame.setAttribute('sandbox', 'allow-scripts'); frame.tabIndex = -1; frame.setAttribute('aria-hidden', 'true'); frame.setAttribute('style', 'position:fixed;left:0;top:0;width:1px;height:1px;border:0;opacity:0;pointer-events:none'); /* not hidden: Chrome lets timers in a hidden frame fire only once a second */ frame.title = 'Runs saved programs';
      addEventListener('message', function (e) {
        if (e.source !== frame.contentWindow) return;
        if (e.data.ready) return ok();
        var f = waiting[e.data.id]; delete waiting[e.data.id]; if (f && Array.isArray(e.data.out)) f(e.data.out.map(function (o) { return o.map(checked); }));
      });
      frame.src = 'runner.html?v=33d7c1f4'; document.body.append(frame);
    }));
  }
  // A program can still use up the frame's memory, and then the frame never answers. So: null after 6 seconds, and a new frame next time
  function some(codes, tests) {
    return start().then(function () { return new Promise(function (ok) {
      var me = ++id, mine = frame, late = setTimeout(function () { delete waiting[me]; if (frame === mine) { frame.remove(); ready = null; } ok(null); }, 6000);
      waiting[me] = function (out) { clearTimeout(late); ok(out); }; frame.contentWindow.postMessage({ id: me, codes: codes, tests: tests }, '*');
    }); });
  }
  // Six at a time. If the frame gives up, we run those six one by one, so only the program that did it counts as crashed
  return async function (codes, tests) {
    var out = [];
    for (var i = 0; i < codes.length; i += 6) {
      var six = codes.slice(i, i + 6), got = await some(six, tests);
      if (!got) for (var k = 0, got = []; k < six.length; k++) got.push((await some([six[k]], tests) || [tests.map(function () { return '!'; })])[0]);
      out = out.concat(got);
    }
    return out;
  };
})();
