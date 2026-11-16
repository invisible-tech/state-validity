# R6DG7sj: Ember and Fuse

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Ember and Fuse (archive task); statement: tasks/ember-and-fuse/statement.md |
| Route | Opus |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Transition: a stale index grows a 10-module set to 15 (the answer is above the optimum) |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 39,375; basis: exhaustive oracle |
| Program output (output.txt) | witness.in: 44,079 |
| Edit | guard on the update (localizing, guard): edit.diff, edited.py; edited output witness.in: 39,375 |
| Plan | none: the basis is not a plan |
| Caveat | No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | none |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: no; statement coverage: 70.4% |
| Run record | source set C219; agent time 153 s (run record); time budget 3600 s |
| Same bytes elsewhere in the package | edited.py = cases/cases/ember/intervention.py; witness.in = cases/cases/ember/witness.in |
| Check | `python3 -B check.py R6DG7sj` |

Scope: The edit changes only the identified restriction and restores the independently established value on the witness. No edit establishes global correctness.
