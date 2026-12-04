# z2q3JRk: Swap Values On Tree

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Swap Values On Tree (archive task); statement: tasks/swap-values-on-tree/statement.md |
| Route | Opus |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Intervention-supported retention: only 166 of 1,800 starts |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 31,383; basis: exhaustive oracle |
| Program output (output.txt) | witness.in: 31,339 |
| Edit | budget 300K -> 4M (localizing, to the witness): edit.diff, edited.py; edited output witness.in: 31,383 |
| Plan | none: the basis is not a plan |
| Source lines | program.py line 307 sets budget = 300000 and line 308 sets max_roots = max(2, budget // max(1, n)); on the witness n = 1,800, so max_roots = 300000 // 1800 = 166 of the 1,800 starts are searched |
| Caveat | The judgment depends on a declared interpretation of an ambiguous task statement. No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | none |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: yes; statement coverage: 94.5% |
| Run record | source set C219; agent time 1637 s (run record); time budget 3600 s |
| Same bytes elsewhere in the package | edited.py = cases/cases/swap/intervention.py; witness.in = cases/cases/swap/witness.in |
| Check | `python3 -B check.py z2q3JRk` |

Scope: The edit changes only the identified restriction and restores the independently established value on the witness. No edit establishes global correctness.
