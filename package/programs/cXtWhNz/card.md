# cXtWhNz: The Mysterious Land

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | The Mysterious Land (archive task); statement: tasks/the-mysterious-land/statement.md |
| Route | Opus |
| Evidence group | Fallback-regime association; no intervention |
| Diagnosis | Fallback ran above 3,000,000 candidate states and capped its width at 20,000; no mechanism localized |
| How found | cap screen, existing witness |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 388; basis: exhaustive oracle |
| Program output (output.txt) | witness.in: 382 |
| Edit | none: no intervention was tested |
| Plan | none: the basis is not a plan |
| Source lines | program.py lines 361 and 363 leave the exact search when the state space (the product of count + 1 over the distinct block lengths) exceeds 3,000,000; the witness has 22 distinct lengths, each once, so the space is 2^22 = 4,194,304. Line 241 caps the fallback width at 20,000 |
| Caveat | No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | The witness is the Mysterious Land witness of PqUjJqN, applied unchanged. |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: no; statement coverage: 52.8% |
| Run record | source set C219; agent time 527 s (run record); time budget 3600 s |
| Same bytes elsewhere in the package | expected.txt = programs/PqUjJqN/expected.txt; witness.in = cases/cases/land/witness.in, controls/eL8EDiy/witness.in, programs/PqUjJqN/witness.in |
| Check | `python3 -B check.py cXtWhNz` |

Scope: The witness activates the fallback, and the output differs from the exhaustive optimum. No intervention was tested and no mechanism is localized.
