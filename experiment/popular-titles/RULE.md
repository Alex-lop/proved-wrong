# Does the tool have something to ask about popular Stack Overflow titles?

**Fixed before the first call.** `frozen.sha256` has the hashes of this file, the scripts, the requests and the tool. Whatever comes out, we publish it.

## The 50 titles

1. **The list:** the 500 most-voted questions tagged `javascript` on Stack Overflow, fetched on 28 December 2026 at 04:20 from Stack Exchange's public interface.
2. **The request is the question's title.** Fixed patterns come off by code (`request()` in `pick.py`): "How do I", "How do you", "How can I", "How can you", "How to" at the start, "in/using/with JavaScript", and the question mark.
3. **Two fresh AI agents (Claude Sonnet) marked all 500 titles,** separately and by a written rule ([MARK.md](MARK.md)): one function, plain values in, one plain value out, nothing else needed, and the title alone says what to do. They didn't see the tool or this rule.
4. **We take the first 50 by votes where both said yes.** Nothing is swapped out afterwards. Both readers corrected their lists in their last message, and we use the last list of each. Their whole messages are in `marks-a.raw.txt` and `marks-b.raw.txt`. The corrections change none of the 50.
5. **Some titles ask for nearly the same thing.** We leave them in, because taking them out would be our choice, and name them now: remove a property (208105, 3455405), does a key exist (1098040, 455338, 135448), is it an array (4775722, 767486), unique values (1960473, 9229645), length of an object (5223, 126100), sort objects (1129216, 979256), is it a number (18082, 175739). So these are 42 different requests, and we give the main number for them too, with the first title of each group.

## The run

- The tool at the commit named in `frozen.sha256`, unchanged: up to 20 programs from five models on Nebius Token Factory, one call that puts the inputs in order, then its search for an answer that keeps to the words and is wrong on purpose.
- **That order is new.** Our MBPP test showed that the tool often asked about odd inputs. So now one of the five models (gpt-oss-120b) sorts the inputs by how likely a person would use them, and the tool asks about the likely ones first. This was built before this test, and whoever built it hasn't seen the titles. If the call fails or finds every input unusual, the tool's old rule decides, and we count how often.
- One run for each request. No second tries, except the ones the tool makes itself. If something fails, the request stays in and counts as failed.
- All programs run in Docker without network, twice. Of each program we take the run with fewer crashes.
- At most $0.60. Requests that didn't run because the money ran out are counted on their own, never as "failed" or "nothing found".

## Counting

**What counts as different:** two results as JSON, no matter in which order an object's keys come. A crash is never a result.

**Two other fresh agents** (Claude Sonnet) get every input where two programs gave different results, in mixed order, with the request ([READ.md](READ.md)). They don't see the results, and nobody tells them that the programs disagreed. Each says whether someone with this request would really use this input. An input is ordinary if both say yes.

**Control lines:** 20 lines written by hand before the first call are mixed in, 10 clearly ordinary and 10 clearly odd (`controls.json`). A reader who gets more than 3 of them wrong doesn't count. Then one new reader takes over, once. If that one fails too, there's no main number, and we say why.

**Main number:** for how many of the 50 titles is the tool's first question about an ordinary input, with at least two models behind each of two answers to it? The first question is what a visitor sees.

**Next to it, always:**
- the same without the condition about two models
- on how many titles the programs disagreed on any ordinary input, with and without that condition
- how often the first question was only about a crash or the order of keys
- how often the tool had nothing to ask, failed, or didn't run
- how often it found an answer that's wrong on purpose, of those where it looked
- how often the two readers agree, and how many control lines each got wrong

## What we'll write

"For X of 50 popular Stack Overflow titles, the tool's first question was about an input people would really use, with at least two models behind each of two answers." Whoever has room adds: "Two AI agents judged the inputs, without seeing the answers."

We write this for any X, and we never say that the question helps. It's always "50 popular question titles", never "50 real questions".

## What this can't show

- What the people on Stack Overflow left open. We use only the title, and the text below it often says what was meant.
- Whether the question helps anyone. A disagreement isn't proof that the request was unclear: some of the programs may simply be wrong. Our MBPP test is about that.
- Anything about all of Stack Overflow: these are popular titles that fit the tool.
- What people think. The readers are AI agents. The tool now sorts its inputs by the same thing the readers judge. So the main number partly shows that one AI model agrees with two others about what's ordinary, not that people do.
- How the numbers move from run to run. There's only one.
