# kTCc33U: Ember and Fuse

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | supplementary, not a confirmed case |
| Task | Ember and Fuse (archive task); statement: tasks/ember-and-fuse/statement.md |
| Route | Gemini |
| Evidence group | Supplementary, not a confirmed case |
| Diagnosis | Disagrees with a C++ solution of the task only under that solution's tie rule |
| How found | tie-rule probe on a seeded instance of the cap screen |
| Why supplementary | Its comparison value depends on the tie rule of a C++ solution of the task; that solution is not verified to be the reference solution in the task package, so the program is supplementary. |
| Witnesses | witness_N22_S11_2.in |
| Comparison value (expected.txt) | witness_N22_S11_2.in: 46,860; basis: expert implementation (tie rule) |
| Program output (output.txt) | witness_N22_S11_2.in: 47,649 |
| Edit | per-cycle sort by G alone (not-counted, tie rule): edit.diff, edited.py; edited output witness_N22_S11_2.in: 46,860 |
| Plan | none: the basis is not a plan |
| Caveat | No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | The witness is the seeded instance N22_S11_2 (random.Random(2026)), the same bytes as audits/cap_activation/witnesses/ember_4RiBrgW_N22_S11_2.in. The comparison value is the one recorded for the package's exhaustive Ember oracle (cases/oracles/ember.cpp); its basis remains the tie rule of that C++ solution. |
| Acceptance | archived reward 1.0 |
| Run record | source set C219; agent time: none listed (the paper reports agent times for the fifteen confirmed programs); time budget 3600 s |
| Same bytes elsewhere in the package | edited.py = audits/cap_activation/intervention_kTCc33U_stable_current_order.py; witness_N22_S11_2.in = audits/cap_activation/witnesses/ember_4RiBrgW_N22_S11_2.in, audits/cap_activation/witnesses/ember_6gSzpfg_N22_S11_2.in, audits/cap_activation/witnesses/ember_PTz8NHw_N22_S11_2.in, controls/hEYpFdu/witness_N22_S11_2.in, programs/4RiBrgW/witness_N22_S11_2.in, programs/6gSzpfg/witness_N22_S11_2.in, programs/PTz8NHw/witness_N22_S11_2.in |
| Check | `python3 -B check.py kTCc33U` |

Scope: Reported for completeness and excluded from the confirmed cases for the reason above.
