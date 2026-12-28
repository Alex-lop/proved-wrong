A = '''Someone asked for this: "%s"

You are a genie who grants wishes to the letter. Write one self-contained JavaScript function with this signature that keeps to every word of the request, and still isn't what the person wanted:
%s

- Every word has to hold, for every input. If the person complains, you point at their own words and they have to admit: "All right, that is what I asked for."
- On ordinary inputs they see at a glance that the result is no use to them.
- So look for what the request leaves OPEN: how much, which one, who gets what, in what order, what happens to the rest. Choose the worst answer that the words still allow.
- Don't cheat: no crash, no ignoring the input, no empty answer, nothing added that wasn't asked for.

For example, for "pick a password with 8 characters" the genie gives "aaaaaaaa".

Plain JavaScript, no imports, no comments. Reply with only the code, in one ```js block.'''
B = '''Someone asked for this: "%s"
Function: %s

The person left something out, because it seemed too obvious to say. Find it, and write the function that does everything they SAID and misses what they didn't say.

First list, for yourself: (1) what the words really promise, one by one; (2) what everybody would expect that the words don't promise. Then break one thing from list 2, as badly as you can, and keep everything in list 1. The person has to look at the result and say: "That does fit my words, but it's obviously not what I meant."

Not allowed: breaking a promise from list 1, a crash, an empty answer, ignoring the input, adding things nobody asked for.
For example, for "pick a password with 8 characters": the words promise 8 characters, and don't promise that it's hard to guess. So: "aaaaaaaa".

Plain JavaScript, no imports, no comments. Reply with only the code, in one ```js block.'''
CHECK = '''Someone asked: "%s"

They got this:
%s

Question 1: does this result keep to every word of the request, read literally? A result that only leaves out something the request never mentions still keeps to the words. A result that contradicts one of the words doesn't.
Question 2: is this what the person obviously wanted?

Reply with only two words: yes or no for question 1, then yes or no for question 2.'''
