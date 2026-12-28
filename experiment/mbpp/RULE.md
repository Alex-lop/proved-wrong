# Does one question get you the program you meant?

Written on 28 December 2026 before any counted call. Four practice tasks (MBPP 602 to 605, another split) ran first and don't count. This is version 2: another Claude session attacked the first one, and its four changes are in (tests that were asked about, the random question, the five models alone, what "the most common program" stands for).

**Question.** You type a short request into "What did you forget to say?" and answer one question. How often is the most common program the one you meant, before that answer and after it?

**Requests.** 100 tasks from MBPP, sanitized version (Google Research, CC BY 4.0): short descriptions, each with its author's solution and three or so tests. `run.py pick` chooses them without a model: from the test split (ids 11 to 510), the first 100 by id where
- every test has the form `assert f(plain values) == plain value`, and all values are the same in JSON and in JavaScript (no tuples, sets or numbers above 2^53),
- there are 1 to 5 parameters, and the request has 3 to 300 characters, as in the app,
- the author's solution passes its own tests in our setup,
- no earlier task has exactly the same request.

"Write a function to" and "Write a python function to" are cut from the start, and "python function" becomes "function". They're in `tasks.json`, ids 11 to 279.

**The tool** is the app at commit 69c4b33: its prompts, five models, up to 20 programs, about 25 test inputs chosen by a model, its time limits, its grouping and the terminal version's choice of question (`tool/`; the page can choose differently in near-ties). One change: the parameters are MBPP's, so that MBPP's tests fit. The models see the parameters' names and kinds (string, number, boolean or json; the kind comes from the tests' inputs). They never see the tests, the solution or MBPP's function name.

**Who answers.** The author's solution, run on the input the tool asks about:
- Its result is among those shown: that one is picked. Programs that gave another result drop out.
- Its result isn't shown: "none of these". Nothing changes, the tool stops, and the request counts as not helped.
- It crashes, takes over 2 seconds or gives something that isn't JSON: "doesn't matter". Nothing changes, and that was the one question.

**The most common program** has the most common behaviour on the tool's inputs among the programs still in; of those we take the first one that came back. A tie goes to the behaviour that came back first. It's right if it passes MBPP's tests for that task. No program at all counts as wrong.

**A question can give away a test.** If the tool asks about an input that's also one of MBPP's tests, that test doesn't count for this task, neither before nor after. Every task has at least three tests with different inputs, so some are always left. The numbers with all tests stand next to it.

**Main result.** Tasks right before the question, and right after one answer, out of all tasks. Tasks that went from wrong to right, and from right to wrong. These four numbers come first, because an honest answer should help and the question is how much. Then the exact McNemar test, two-sided:
- p below 0.05: we say which way it went.
- otherwise: "we couldn't tell whether one answer helps".

**Always next to it, without a test:**
1. **One program from one model.** Without this tool you'd ask one model once. So we report how often a single program is right, for each of the five models and for all together, out of the programs that came back, on the same tests. In the text we compare with the best of the five.
2. **Any other question.** Is it the tool's question that helps, or just any answer? For each task we work out one answer on every input where the programs disagree, with the same rules, and take the average. That's what an input picked at random would give. Both questions are marked on the same tests, without those on either input. Where the programs never disagree, both count as what you had.

**Also reported:** the result after all the tool's questions ("doesn't matter" skips that one input, as in the terminal); how often it asked; how often the most common program was right already when it asked; how often "none of these" and "doesn't matter"; how often the first question was one of MBPP's tests; tasks where at least one program was right.

**Calls.** One run per task, no repeats, whatever comes back. Failed, late or cut-off programs are missing, as in the app. At most $0.40. If the money runs out, only the tasks before the first unfinished one count, and we say how many. All programs run twice, because a good one can run out of time on a busy machine. If it finished more inputs in one of the runs, that run counts, and we say how many programs differed. Nobody reads programs or counts anything until all calls are done. Afterwards nothing about the counting changes. If we find a mistake in it, both versions are published.

**We publish the result whatever it shows.**

**What this can't show**
- The app never hands you one program. It gives you a sentence and tests, and lists the programs that agree with you. "The most common program" is a stand-in, and the sentence isn't tested here at all. So we write "the most common program", not "the tool gives you".
- A stored solution isn't a person. It always knows its answer and never misclicks, so this is closer to the best case.
- MBPP is from 2021. The models may have seen these tasks, which makes "before" look better than for a new request.
- These are small programming exercises, with parameter names given. They aren't everyday requests.
- Passing the few tests isn't being right for every input. The author's solution can also be wrong outside its own tests, and then the tool gets a wrong answer.
- MBPP's solutions are Python and the tool writes JavaScript. Where the languages differ, the Python result counts as meant.

**This was measured before, with other tools.** TiCoder (arXiv 2208.05950) also let the stored solution answer, on MBPP and HumanEval. It reports 22 to 38 points more correct first programs on MBPP after one to five questions. ClarifyGPT (arXiv 2310.10996) asks clarifying questions in words; with ten people answering, GPT-4 went from 71% to 81% on sanitized MBPP. So the question here isn't whether asking helps, but whether this tool does. These figures are from the abstracts; we haven't read the full papers.
