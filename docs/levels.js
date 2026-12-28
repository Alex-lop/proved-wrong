/* What the page says. Verdicts are not in this file: they come from data.js, which is what Lean printed.
   Levels 1 and 2 are one real saved conversation (run.json). Lean proves the model's two specs accept exactly the splits
   "spec2" and "spec3" accept, for every bill (lean/Same.lean), so those saved verdicts are the model's verdicts too. */
window.LEVELS = [
  {
    game: 'split', spec: 'spec2', saved: 'real',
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
    loose: 'From 5,151 to 3. So is a tighter spec always better?',
    next: 'Try one that allows only 1'
  },
  {
    game: 'tasks', saved: 'r38', start: [511], simp: 'simp [Spec, impl, List.replicate]',
    title: 'This spec accepts exactly one answer. It’s\u00a0wrong.',
    lede: 'We asked gpt-oss-120b 60 times to “split a list of tasks between n workers”, with a proof. Lean accepted 8 of the 60 files. In this one, everybody gets every task. <b>In another, nobody gets a task.</b>',
    head: 'The spec: all this proof promises', adds: ['The answer is whatever the program gives.<br><code>y = impl x</code>'],
    own: 'The AI: everybody does everything.', go: 'Now you try. Give each task to one person.', help: 'One task each',
    why: 'It accepts one answer only: everybody does everything. The spec says “whatever the program gives”. That’s like a test that checks a function against itself.',
    doneTitle: 'Proved. And wrong.',
    doneLede: 'The spec only says “whatever the program gives”. So the proof holds, whatever the program does.',
    strip: 'A saved reply of gpt-oss-120b on Nebius Token Factory. We changed nothing in it. Of the 8 accepted files, five hand the tasks out evenly and three don’t. 5 passed as written; in 3 we removed two lines the model had repeated. Lean judged all 512 ways to hand out three tasks to three people. <a href="fair.json">See all 60</a>.'
  }
];
