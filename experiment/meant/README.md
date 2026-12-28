# Where "best of the N sentences we tried" comes from
For each group of programs that agree, a model wrote sentences that say what the request left out. We gave each sentence to models again and ran their new programs on the same inputs. The page shows the best sentence and how many we tried.
`runs.json` has the first programs. `say.runs.json`, `say2.runs.json` and `say3.runs.json` have every sentence with its new programs. For "shorten a text to fit" the first sentence we kept was false, so there are six more: `resay*.json` and two in `sayeval.json` (`say-fix.json` has the one we kept). `duration.json` has the ones for the duration. Two of the new programs for the bill never came, because our own spending limit stopped them.
`python3 count.py` counts the sentences again and compares them with the page.

## The recording in the main README
`recording/` is the run it shows: "capitalize a name", at 06:26 on 28 December with version 82e14b0. `calls/` has all 29 replies, together $0.0028. The clip is in real time and has no cuts.
