/* What the page says. Verdicts are not in this file: they come from data.js, which is what Lean printed.
   The two steps are one real saved conversation (run.json). Lean proves the model's two specs accept exactly the splits
   "spec2" and "spec3" accept, for every bill (lean/Same.lean), so those saved verdicts are the model's verdicts too. */
window.LEVELS = [
  {
    spec: 'spec2', saved: 'real',
    title: 'An AI split the bill. You\u00a0pay\u00a0everything.',
    lede: 'We asked DeepSeek V4 Pro to “split an amount of cents into n shares”, with a proof. <b>Nobody said evenly.</b> Two of its four programs make you pay it all. This is one of them, and Lean, a proof checker, accepted its proof on the second try.',
    head: 'The spec: promises the AI wrote itself',
    adds: ['Everyone gets a share, even if it’s 0¢.', 'The shares add up to the bill.'],
    forgot: 'It only asks for a share each and the right total.',
    fix: '“No, that’s wrong.”'
  },
  {
    spec: 'spec3', saved: 'repair',
    title: 'You said no. The spec got\u00a0tighter.',
    lede: 'We showed the model its own answer, told it that its spec accepts it, and said “No, that’s wrong.” On the third try, Lean accepted a new program, spec and proof.',
    head: 'The spec now',
    adds: ['Every share is 33¢ or 34¢ on this bill.'],
    ask: 'These three still fit:',
    next: 'Was that bad luck?'
  }
];
