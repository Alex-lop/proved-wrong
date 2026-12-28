# What didn't go by the rule
1. **Nemotron-3.5-Super-VL was started by mistake.** RULE.md says it doesn't qualify, but run.py still had it in its list of models: I wrote the list before the check that
   ruled it out, didn't update it, and froze both files. I saw its name in the log at 02:27:50 and stopped the run at 02:27:59, before looking at any reply.
   13 calls had been made (7 program-only, 6 with a proof) and all are saved: $0.1116, out of the $0.80. RULE.md says every model that starts is reported, so its complete pairs are reported as they are,
   marked "started by mistake, stopped at 6 pairs". It can't show much at that size.
2. DeepSeek-V4.1-Flash is run by ask_flash.py, which uses the frozen run.py and only replaces the list of models. The count uses the frozen run.py unchanged.
