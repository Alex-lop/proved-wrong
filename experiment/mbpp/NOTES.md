# What didn't go by the rule

Written at 04:12:39 on 28 December 2026. My first count stopped before it printed or saved any number, and I haven't opened the other session's count.

**One program took the count down.** In task 265, program 10 (Qwen3-30B) runs out of memory on the tool's inputs. The app's terminal version runs all programs of a request in one container, so the other 19 were lost with it. The rule says nothing about this.

**Decision, before seeing any number:** that program counts as crashed on every input, and the other 19 count normally. The page behaves the same way: every program has its own worker there. `count2.py` does this and changes nothing else in `run.py`: if a request's container dies, each program runs in a container of its own.

**The other reading** is that the tool failed on this request, so it's wrong before and after. We publish that number too.

**Added after the count.** Two programs of task 265 do this, 6 (Nemotron Lightning) and 10 (Qwen3-30B): both loop forever when the step is 0. Whether time or memory runs out first changes from run to run. Both count as crashed either way, so the numbers don't depend on it. Counting task 265 as failed gives 87 and 88 too.

Another Claude session counted with its own code, and all 100 tasks agree in all 11 values we compared.
