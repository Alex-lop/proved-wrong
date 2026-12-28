/* What the page says. Verdicts are not in this file: they come from data.js, which is what Lean printed.
   Levels 1 and 2 are one real saved conversation (run.json). Lean proves the model's two specs accept exactly the splits
   "spec2" and "spec3" accept, for every bill (lean/Same.lean), so those saved verdicts are the model's verdicts too. */
window.LEVELS = [
  {
    game: 'split', spec: 'spec2',
    title: 'An AI split the bill. You\u00a0pay\u00a0everything.',
    lede: 'We asked DeepSeek V4 Pro to “split an amount of cents into n shares”, with a proof. <b>Nobody said evenly.</b> Two of its four programs make you pay it all. Lean, a proof checker, accepted this one’s proof.',
    head: 'All the proof promises (the spec)',
    adds: ['Everyone gets a share. 0¢ counts as one.', 'The shares add up to the bill.'],
    forgot: 'The program didn’t ask, and the proof didn’t mind.',
    fix: '“No, that’s wrong.”'
  },
  {
    spec: 'spec3',
    title: 'Same cheat. Now it’s\u00a0refused.',
    lede: 'We showed the model its own answer and said “No, that’s wrong.” It wrote a new program, spec and proof, and Lean accepted them.',
    head: 'The spec now',
    adds: ['Every share is 33¢ or 34¢ on this bill.'],
    ask: 'Three splits still pass. Does it matter who pays the extra cent?',
    fix: 'Yes: me first, then Ana', fine: 'No, any is fine',
    fineTitle: 'Three fair answers, and\u00a0any will do.',
    fineLede: 'Lean proves that for every bill, only who pays the extra cents can change.'
  },
  {
    spec: 'spec4',
    title: 'Now there’s nothing left\u00a0to\u00a0steal.',
    lede: 'Lean proves this spec allows nothing except what this program does, for every bill.',
    head: 'The spec now',
    adds: ['Bigger shares come first: you, Ana, Ben.'],
    next: 'One last proof'
  },
  {
    game: 'leap', spec: 'spec',
    title: 'This one has no loopholes. It’s still wrong.',
    lede: 'A leap year checker. Lean proves its spec allows nothing except what this program does. Find the year it gets wrong.',
    head: 'All the proof promises (the spec)',
    adds: ['It says yes exactly when 4 divides the year and 100 does not.'],
    doneTitle: 'Proved. And wrong.',
    doneLede: 'The program keeps its promise, and the promise was wrong. No proof can tell you that you asked for the wrong thing.'
  }
];
