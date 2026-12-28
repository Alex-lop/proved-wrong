/* What the page says. Verdicts are not in this file: they come from data.js, which is what Lean printed.
   Level 1 is a real saved run (run.json). Lean proves its spec accepts exactly the splits "spec2" accepts, for every bill
   (lean/Same.lean), so the saved verdicts for spec2 are its verdicts too. */
window.LEVELS = [
  {
    game: 'split', spec: 'spec2',
    title: 'An AI split the bill. You\u00a0pay\u00a0everything.',
    lede: 'We asked DeepSeek V4 Pro to “split an amount of cents into n shares”, with a proof. Lean, a proof checker, accepted the proof.',
    head: 'The spec: all the proof promises',
    adds: ['One share each. 0¢ counts.', 'The shares add up to the bill.'],
    forgot: 'You never said evenly. The program didn’t ask, and the proof didn’t mind.',
    fix: 'Say “evenly”'
  },
  {
    spec: 'spec3',
    title: 'Same cheat. Now it’s\u00a0refused.',
    lede: 'We said evenly. That’s one more promise, and new code that keeps it.',
    head: 'The spec now',
    adds: ['Shares differ by a cent at most.'],
    ask: 'Three splits still pass. Does it matter who pays the extra cent?',
    fix: 'Yes, say who pays', fine: 'No, any is fine',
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
    head: 'The spec: all the proof promises',
    adds: ['It says yes exactly when 4 divides the year and 100 does not.'],
    doneTitle: 'Proved. And wrong.',
    doneLede: 'The program keeps every promise. The promise was wrong. No proof can tell you that you asked for the wrong thing.'
  }
];
