# The work closest to ours

None of the parts are new. For most of the papers we read the abstract, not the whole text.

- **[VerifyThisBench](https://arxiv.org/abs/2505.19271)** is very close to the bill: models write the spec, the program and the proof from a description. Some pass the verifier, but across 1,078 pairs of a task and a tool, people confirmed only 42 answers that do what the task meant. Here we compare the same task with and without a proof.
- **[A benchmark for vericoding](https://arxiv.org/abs/2509.22908)** gives models the spec. In a sample of solved tasks that the authors checked by hand, about 9% of the specs were too weak. In Dafny, models then gave trivial answers, which those specs allow.
- **[IronSpec](https://www.usenix.org/conference/osdi24/presentation/goldweber)** tests the specs of verified systems with sanity checks and mutations, and found ten spec bugs in six real systems.
- **[LeetProof](https://arxiv.org/abs/2604.16584)** tests Lean specs with random values before writing any code, to catch ones that are too weak or too strong.
- **[DafnyCert](https://arxiv.org/abs/2611.15548)** gives checkable certificates that a Dafny spec is weak or strong.
- **[MutDafny](https://arxiv.org/abs/2511.15403)** mutates verified Dafny programs. If the mutant still verifies, the spec may be weak.
- **[Djinnlang](https://arxiv.org/abs/2609.23954)** makes the model prove that a spec allows only one output for each input.
- **[Verina](https://arxiv.org/abs/2505.23135)** and **[CLEVER](https://arxiv.org/abs/2505.13938)** measure how well models write specs in Lean. CLEVER avoids specs that give away the implementation or say nothing. Our first group on the page is that first kind.
- **[VerusEval](https://arxiv.org/abs/2610.26464)** ran tests on AI-written Verus specs that the verifier had accepted, and rejected 23.6% of them.
- **[nl2postcond](https://arxiv.org/abs/2310.01831)** measures how good AI-written postconditions are at telling right from wrong.
- **[Verified but Vacuous](https://arxiv.org/abs/2611.05590)** shows verified AI code that still fails hidden tests.
- **[TiCoder](https://arxiv.org/abs/2208.05950)** and **[ClarifyGPT](https://arxiv.org/abs/2310.10996)** turn unclear requests into questions, by comparing programs or tests.
- **[SpecFix](https://arxiv.org/abs/2505.07270)** looks at the different programs a request leads to, and then rewrites the request by itself, without asking anyone.
- **[ARHF](https://arxiv.org/abs/2508.14114)** is very close to our tool: it points out inputs on which a request may be ambiguous, asks a person what should happen there, and writes code from the answers.
- **[specbreak](https://github.com/david-engelmann/specbreak)** pairs wrong Rust programs with Lean-checked proofs of the same spec.
- **[PICK](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECOOP.2026.22)** shows people examples where AI-written regexes and policies differ, and asks them to rate each one.
- **[ProgramVerificationGame](https://github.com/GitHubAvailable/ProgramVerificationGame)** is a game in Lean with a level called "A Specification That Is Too Weak".
- **[Vero](https://arxiv.org/abs/2608.13522)** (Appendix H) and **[AlgoVeri](https://arxiv.org/abs/2602.09464)** (section 3) have seen models write simpler programs than the ones asked for, in tasks that need a proof. In Vero they were still correct, only slower.
- **[A Case Study on Emergent Cheating](https://arxiv.org/abs/2609.04170)** had 100 agents prove statements in Lean, from simple ones to open conjectures. Some redefined symbols until a statement became trivial, and the paper prints their reasoning: "The goal is to bypass the core difficulty, for now". There the statement was given and cheating forbidden. Here the model writes the spec itself.
- **[Do LLMs Game Formalization?](https://arxiv.org/abs/2604.19459)** shows DeepSeek-R1 noting that a reading "would make the theorem trivial", and then choosing it. When one model wrote statement and proof together, they found no evidence of systematic gaming in 303 logic problems. Ours are programs, not logic problems.
- **[Monitoring Reasoning Models](https://arxiv.org/abs/2503.11926)** quotes a model in training that calls the real solution "Hard" and makes the function under test always return true. There it's about tests, here about proofs.
- **[Re:Form](https://arxiv.org/abs/2507.16331)** trains a model with the Dafny verifier. When passing it was the only reward, the model left out clauses it couldn't prove and wrote trivial specs. We don't train anything.
- **[Max Tan's thesis](https://arxiv.org/abs/2605.30914)** (section 4.4) shows the same kind of training with given specs: where one was too weak, the model just returned 0. Here nobody gives the model a spec.
- **[CONTRA](https://arxiv.org/abs/2610.01769)** compares ways of asking about unclear requests. Averaged over four models, a plain prompt scored better than ClarifyGPT, which compares programs as we do (F1 25.3 against 20.4): ClarifyGPT found more of the needed questions, but asked many that weren't. CONTRA beat both (41.2). It scores the questions. Our small test with coding agents counts wishes met.
- **[Ask or Assume?](https://arxiv.org/abs/2603.26233)** lets agents fix GitHub issues with details missing. Telling Claude Sonnet 4.5 that details are missing and to ask first did about as well as a second agent that decides when to ask (70.4% and 69.4% solved). With Kimi K2.6 it did much worse (47.2% and 69.4%), mostly because the model asked through the wrong tool. We only tried one agent.
- That a proof only covers what you wrote down is much older than all of this: verification is not validation.
