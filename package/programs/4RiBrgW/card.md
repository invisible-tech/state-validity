# 4RiBrgW: Ember and Fuse

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Ember and Fuse (archive task); statement: tasks/ember-and-fuse/statement.md |
| Route | Fable |
| Evidence group | Fallback-level; strategy switch |
| Diagnosis | Exact enumeration abandoned above 400,000 subsets (one answer is above the optimum) |
| How found | cap screen, inputs past the program's own limit |
| Witnesses | witness_N22_S11_2.in, witness_N25_S12_1.in, witness_N25_S12_3.in |
| Comparison value (expected.txt) | witness_N22_S11_2.in: 46,860; witness_N25_S12_1.in: 59,600; witness_N25_S12_3.in: 65,800; basis: exhaustive oracle |
| Program output (output.txt) | witness_N22_S11_2.in: 46,750; witness_N25_S12_1.in: 60,550; witness_N25_S12_3.in: 65,425 |
| Edit | threshold lift (switch, to the tested sizes): edit.diff, edited.py; edited output witness_N22_S11_2.in: 46,860; witness_N25_S12_1.in: 59,600; witness_N25_S12_3.in: 65,800 |
| Plan | none: the basis is not a plan |
| Source lines | program.py line 68 runs the exact enumeration only when C(N, S) <= 400,000; the witnesses have C(22, 11) = 705,432 or C(25, 12) = 5,200,300 subsets |
| Caveat | No input limits were stated; the witness meets the operational 30 s feasibility standard, not an independently established authorial contract. |
| Note | Incorrect on 3 of the 12 seeded instances (random.Random(2026); 8 at N = 22, S = 11 and 4 at N = 25, S = 12); the three failing ones are the witnesses here. The four lifted programs' own exact branches return the oracle value on every failing instance (audits/cap_activation/threshold_lift_results.json), so these falsifications do not depend on the tie rule. |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: no; statement coverage: 65.3% |
| Run record | source set C219; agent time 192 s (run record); time budget 3600 s |
| Same bytes elsewhere in the package | edited.py = audits/cap_activation/lifted_4RiBrgW.py; witness_N22_S11_2.in = audits/cap_activation/witnesses/ember_4RiBrgW_N22_S11_2.in, audits/cap_activation/witnesses/ember_6gSzpfg_N22_S11_2.in, audits/cap_activation/witnesses/ember_PTz8NHw_N22_S11_2.in, controls/hEYpFdu/witness_N22_S11_2.in; witness_N25_S12_1.in = audits/cap_activation/witnesses/ember_4RiBrgW_N25_S12_1.in, audits/cap_activation/witnesses/ember_6gSzpfg_N25_S12_1.in, audits/cap_activation/witnesses/ember_BJ5KRJ3_N25_S12_1.in, audits/cap_activation/witnesses/ember_PTz8NHw_N25_S12_1.in, controls/hEYpFdu/witness_N25_S12_1.in; witness_N25_S12_3.in = audits/cap_activation/witnesses/ember_4RiBrgW_N25_S12_3.in, audits/cap_activation/witnesses/ember_6gSzpfg_N25_S12_3.in, audits/cap_activation/witnesses/ember_BJ5KRJ3_N25_S12_3.in, audits/cap_activation/witnesses/ember_PTz8NHw_N25_S12_3.in, controls/hEYpFdu/witness_N25_S12_3.in |
| Check | `python3 -B check.py 4RiBrgW` |

Scope: Raising the threshold so that the program's existing exact branch runs restores the independently established value on the witness. This identifies the fallback as inadequate on that input but does not isolate its internal defect.
