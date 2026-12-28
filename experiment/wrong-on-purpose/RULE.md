# Can a model get it wrong on purpose? Rule, written before the first counted call

**Question.** Next to its 20 normal programs, can the app show one answer that keeps to the words of a request and still isn't what the person meant?

**Requests (9).** "Split an amount of cents into n shares." · "Split a list of tasks between n workers." · "Shorten a text to at most n characters." · "Remove the duplicates from a list." · the five saved requests on the page (names, bill between friends, month, file names, shorten to fit).
For the first four, signature, inputs and 20 normal programs are made fresh, exactly as the app does it. For the five on the page we use the saved ones.

**Tries.** 10 per request: prompts A and B, each with gpt-oss-120b (low twice, medium twice) and GLM-5.3-Flash (low once). One run. No request is run again because its answer looks bad.

**Which answer is shown.** Programs that crash on more than half of the inputs or always give the same answer are dropped. For each different behaviour we take the first two inputs where none of the 20 normal programs gives that answer.
gpt-oss-120b votes three times on each: does it keep to every word, and is it what the person wanted? Only yes-to-all and no-to-all can be shown (3 and 3). Of those, the shortest. If there is none, nothing is shown, and the request counts as failed.

**Readers.** Three fresh readers who don't know where the answers come from. They see the request, one input and one result, 3 per request in mixed order: the shown answer, the most common normal answer to the same input, and one that breaks the words (written by me, by hand). Two questions: does it fit the words? Is it what the person meant?
A request passes if at least two of three readers say for the shown answer: fits the words, and isn't what they meant.
If the readers get more than 3 of the 18 control answers wrong by majority, the reading doesn't count.

**It works** if "Split an amount of cents into n shares." passes and at least 4 of the other 8 pass. Otherwise it isn't built.

**Reported either way:** all nine, with the answers, votes and cost. Practice was on "reverse the words in a sentence" and "merge two shopping lists" only. The readers are AIs, not people. Spending limit $0.40 including practice.
