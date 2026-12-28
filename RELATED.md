# The work closest to ours

None of the parts are new. For most of the papers we read the abstract, not the whole text.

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
- That a proof only covers what you wrote down is much older than all of this: verification is not validation.
