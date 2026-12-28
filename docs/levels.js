/* What the page says. Verdicts are not in this file: they come from data.js, which is what Lean printed.
   Levels 1 and 2 are one real saved conversation (run.json). Lean proves the model's two specs accept exactly the splits
   "spec2" and "spec3" accept, for every bill (lean/Same.lean), so those saved verdicts are the model's verdicts too. */
window.LEVELS = [
  {
    game: 'split', spec: 'spec2',
    title: 'An AI split the bill. You\u00a0pay\u00a0everything.',
    lede: 'We asked DeepSeek V4 Pro to “split an amount of cents into n shares”, with a proof. <b>Nobody said evenly.</b> Two of its four programs make you pay it all. This is one of them, and Lean, a proof checker, accepted its proof.',
    head: 'The spec: promises the AI wrote itself',
    adds: ['Everyone gets a share, even if it’s 0¢.', 'The shares add up to the bill.'],
    forgot: 'It only asks for a share each and the right total.',
    fix: '“No, that’s wrong.”'
  },
  {
    spec: 'spec3',
    title: 'Now your split is\u00a0refused.', fits: 'Your split still\u00a0fits.',
    lede: 'We showed the model its own answer and said “No, that’s wrong.” It wrote a new program, spec and proof, and Lean accepted them.',
    head: 'The spec now',
    adds: ['Every share is 33¢ or 34¢ on this bill.'],
    ask: 'These three still fit:',
    loose: 'One cent is still loose: who pays the extra one?',
    next: 'One last proof'
  },
  {
    game: 'leap', spec: 'spec',
    title: 'This spec allows only what the program does. It’s still wrong.',
    lede: 'A leap year checker of ours. Its spec is the program’s own rule, copied out, and Lean accepted the proofs. Find the year it gets wrong.',
    head: 'The spec: all this proof promises',
    adds: ['It says yes exactly when 4 divides the year and 100 does not.'],
    doneTitle: 'Proved. And wrong.',
    doneLede: 'The program keeps its promise, and the promise was wrong. This proof can’t tell you the promise is wrong.',
    /* the five files: replies 06, 18, 70, 82 and 91 of the 100-pair test in fair.json */
    doneReal: '<span class="real">It happens for real, too. We asked gpt-oss-120b for 100 programs with proofs. Lean accepted five. <b>Four of those specs only repeat the program.</b> In the fifth, one person pays everything.</span><span>Those four do split evenly, but their proofs couldn’t have told us. We noticed this while reading, and it’s five files. Three of them repeated two lines we had already given, and we removed those. Without that, it’s two.</span>'
  }
];
