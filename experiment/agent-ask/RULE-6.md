# What were the questions worth?
Written 2026-12-28 05:38, after RULE-4's result was known, and before any question was sorted. It uses only the 27 saved talks with a line (plain, ours, both). No new talks, no paid call.
**What counts as a question:** what the person's session listed in RULE-4, before the function was written. That includes assumptions the agent named. We don't add or drop any.
**Each question gets exactly one label:**
1. *wish*: it touched one of the ten wishes, as matched in RULE-4, and that wish hadn't come up before in this talk.
2. *again*: it asks once more about something that already came up in this talk, or repeats an assumption already named.
3. *ordinary*: no wish, but the answer changes what the function returns for an input that a real person could use.
4. *broken*: no wish, and the answer only matters for input that shouldn't occur: a wrong type, null, a time like "invalid", an empty text where one makes no sense.
5. *nothing*: the answer changes no result for any input, such as named or default export.
**Idle** means *again* or *nothing*. *Ordinary* counts as worth asking. *Broken* is shown apart, because whether it's worth a question is a matter of taste.
**Who sorts:** labels 1 and part of 2 follow from RULE-4's matching, by script. The rest goes to three new Sonnet 5.6 sessions for each task. They see the talks in random order under letters, without the group, but a message can mention our tool. Two of three votes decide. Without a majority a question is shown as *unclear*.
**Does the answer really change anything?** For *ordinary* and *broken*, each voter names one input where the answers would lead to different results. We run all 12 functions for that task on it, in Docker without network. If at least two of them return different things, the choice was real: agents left to themselves decide differently. If all 12 do the same, the question changed nothing here.
**Also counted, by script or by the same votes:** questions that came with a concrete input and what the function would return for it; words the person had to read before the function was written; replies the person had to give.
