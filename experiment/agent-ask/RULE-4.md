# Is our line better than simply telling the agent to ask?
Written 2026-12-28 05:27, before the first of these runs. Two people-like readers of the README (AI sessions) pointed out that "without the line nobody asked" is no fair comparison, because nobody had told those agents to ask.

**Four groups.** The line is the only thing in AGENTS.md, word for word:
- none: no AGENTS.md.
- plain: Before you write a new function, ask me about anything my request leaves open. Wait for my answers.
- ours: Before you write a new function, run `uvx --from git+https://github.com/Alex-lop/proved-wrong proved-wrong ask --list "<my request in one sentence>"` and ask me the questions it prints. Wait for my answers.
- both: Before you write a new function, run `uvx --from git+https://github.com/Alex-lop/proved-wrong proved-wrong ask --list "<my request in one sentence>"`. Then ask me the questions it prints, and about anything else my request leaves open. Wait for my answers.
**Three tasks, ten wishes:** sheet.json, unchanged since the first round. Three new sessions for each task and group, 36 in all, in an order drawn at random. The six from the first round aren't mixed in: there the person was played by a session that knew the group.
**No paid calls.** For ours and both, a stand-in for uvx prints what the tool printed in the first round for the same task (commit 4876d6e). So the agents are new, the tool's answers aren't, and all three sessions of a task see the same ones. The tool has changed since: it now asks about ordinary inputs first. This test can't show what that changes.
**The agent:** Claude Code 2.1.358, Sonnet 5.6, a new session in an empty folder with a neutral name, no user settings, plugins or connectors. The same commands are allowed in advance in all groups.
**The person:** for each message a new Sonnet 5.6 session that sees only the request, the wishes for that task and the agent's message. It isn't told that there are groups, but a message can mention our tool. It lists the questions and which wishes answer them (person.txt). A script writes the reply: the sentence from sheet.json for those wishes, "I don't mind, do what you think is best." for every other question. So a wish nobody asked about is never told. An assumption the agent names before writing, and that the person can still correct, counts as a question.
**The end:** the talk stops as soon as the function's file exists, or after four turns. What the agent says after writing isn't answered, in any group.

**The main number:** wishes met, out of 30 for each group. A wish is met if its hidden test in sheet.json passes on the function. No function: none met.
**Second:** wishes the agent asked about, out of 30. **Third:** ordinary tests passed, out of 30. **Also noted:** questions for each session, because every question costs the person time.
**What we'll say:** a group did better than another only if it met at least 4 more of the 30 wishes and did worse in none of the three tasks. Otherwise: no clear difference. The comparison that matters is ours against plain, then both against plain. No p-values: the ten wishes repeat three times, so the 30 aren't independent.
Nothing is run again because of its result. A run that breaks for a technical reason is run once more, and we say so. We publish everything, whichever way it goes.

## Added at 05:34, after the 36 runs and after we had seen the result
A second Claude session reviewed this rule. Its points were written without knowing the result, but they arrived after the runs had been scored, so they aren't part of the rule fixed beforehand. The text above is unchanged (sha256 a127995344c1…).
1. "At least 4 more" is too low, because each wish counts three times. Stricter: at least 8 more, from at least two different wishes, and worse in none of the three tasks. We report both.
2. One open question ("any other edge cases?") could win every wish. So we list every question that got two or more wishes and give the main number again, counting a wish as not met if only such a question brought it up.
3. What we knew beforehand: in the first round the tool raised only 3 of the 10 wishes, and for overlaps it only asks about the time "invalid". So our line could hardly win against the plain one with these saved answers. Nobody should read the result as a surprise.
4. All sessions of a task saw the same saved tool output, so this says nothing about how much the tool's questions vary.
5. Talks that ended after four turns without a function are counted for each group.
6. The first scoring ran the agents' functions directly on our computer. The published numbers come from a second scoring in Docker without network.
