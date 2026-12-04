# 4qqE6mP: Genetic Research

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Genetic Research (archive task); statement: tasks/genetic-research-trait-selection/statement.md |
| Route | Opus |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Pruning: frontier capped at 4,096 trait masks |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 1,156; basis: exact proof |
| Program output (output.txt) | witness.in: 1,149 |
| Edit | cap 4096 -> 16384 (localizing, to the witness): edit.diff, edited.py; edited output witness.in: 1,156 |
| Plan | none: the basis is not a plan |
| Caveat | No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | The boundary controls cases/cases/genetic/k10.in to k13.in (proved optimum 1,120, 1,132, 1,144, 1,156) are replayed by the same command; k13.in is this witness. |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: no; statement coverage: 82.4% |
| Run record | source set C219; agent time 701 s (run record); time budget 3600 s |
| Same bytes elsewhere in the package | edited.py = cases/cases/genetic/intervention.py; witness.in = cases/cases/genetic/k13.in, cases/cases/genetic/witness.in, controls/BPYbXm7/witness.in |
| Check | `python3 -B check.py 4qqE6mP` |

Scope: The edit changes only the identified restriction and restores the independently established value on the witness. No edit establishes global correctness.
