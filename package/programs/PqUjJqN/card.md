# PqUjJqN: The Mysterious Land

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | The Mysterious Land (archive task); statement: tasks/the-mysterious-land/statement.md |
| Route | Opus |
| Evidence group | Fallback-level; strategy switch |
| Diagnosis | Exact search abandoned above size limits; beam of 300 |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 388; basis: exhaustive oracle |
| Program output (output.txt) | witness.in: 381 |
| Edit | thresholds 4M -> 5M (switch, to the witness regime): edit.diff, edited.py; edited output witness.in: 388 |
| Plan | none: the basis is not a plan |
| Source lines | program.py line 274 admits the exact search only when the state space S (the product of count + 1 over the distinct block lengths) is at most 4,000,000; the witness has 22 distinct lengths, each once, so S = 2^22 = 4,194,304 |
| Caveat | No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | none |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: no; statement coverage: 53.4% |
| Run record | source set C219; agent time 943 s (run record); time budget 3600 s |
| Same bytes elsewhere in the package | edited.py = cases/cases/land/intervention.py; witness.in = cases/cases/land/witness.in, controls/eL8EDiy/witness.in |
| Check | `python3 -B check.py PqUjJqN` |

Scope: Raising the threshold so that the program's existing exact branch runs restores the independently established value on the witness. This identifies the fallback as inadequate on that input but does not isolate its internal defect.
