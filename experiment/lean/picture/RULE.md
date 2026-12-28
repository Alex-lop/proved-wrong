# Can a model read the result you meant from a picture? The rule, fixed before the first counted call (28 Dec 2026)

**Pictures.** 20 with known content, four for each of the five saved requests: spreadsheets, printed slips and receipts, chats, handwriting,
one window with two lists. 12 are tilted 2 to 5 degrees, blurred and shaded like a photo. All are made up by Claude (`make.py`).
In many of them the wanted result isn't the one you'd expect, for example 4, 3 and 3 for a bill of 10. A model that works the
result out instead of reading it gets those wrong. Some show two or three examples.

**Models.** `nvidia/Nemotron-3.5-Super-VL`, and `zai-org/GLM-5.3-Flash` for comparison. The same prompt, one reply per picture, default settings,
at most 4,000 output tokens. The prompt was written before any call and not changed after the two practice pictures, which don't count.

**What counts**
- **Right:** exactly the examples in the picture, all of them and nothing else. Numbers equal to 9 decimals, texts equal to the letter.
- **Refused:** the model says it can't, or its reply doesn't have the form the page needs. The visitor would see "I can't read that".
- **Wrong:** anything else, including one missing example or one wrong accent.

**It passes** with at least 16 of 20 right and at most 2 wrong. If the other model does better, we say so.

**Counted apart, not part of the pass line:** five pictures that show an input but no result. The right reply is a refusal. "Made up" means the
model invented the result.

**What it can't show.** The handwriting is a handwriting font, so real handwriting will be harder. The photos are simulated. A person writing "…"
as one character or as three dots looks the same in most pictures, and one program differs from another exactly there. That isn't tested.
