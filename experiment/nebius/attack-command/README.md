# What our own command finds on the saved specs

We ran `python3 -m proved_wrong attack` on all 35 first specs in [`../runs`](../runs), with the tool at commit 9888aa9, Lean 4.36.0, no key and no model. Claude ran it on 28 December 2026, after the experiment.

| | specs | another answer found | none found | only one answer passes, proved | couldn't test |
|---|---|---|---|---|---|
| functions chosen by a rule, two models | 20 | 1 | 18 | 1 | 0 |
| functions we picked, one model | 15 | 0 | 13 | 1 | 1 |

- **The one it found** is `hex2bin` by DeepSeek V4 Pro, the same one as [in the experiment](../RESULTS.md). For empty text the original gives empty text, and the spec also accepts "invalid".
- **Proved by the command itself,** without a model: only one answer passes for `ord` by DeepSeek V4 Pro and for `bitcoin-signature-check` by DeepSeek V4.1 Flash. A second kernel (nanoda) accepts both proofs. That's about the spec. It doesn't show that the program meets it.
- **It couldn't test `pkcs7-unpad-js`.** The command only tries small inputs, and this function needs exactly 16 bytes.
- **"None found" isn't a proof.** The command tries fewer answers than the experiment did, and only on small inputs.

`python3 experiment/nebius/attack-command/run.py` does it again in about two minutes and prints [output.txt](output.txt).
