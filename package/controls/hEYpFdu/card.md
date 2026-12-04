# hEYpFdu: Ember and Fuse (control)

Generated from the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | control: an accepted program that the checks named below did not falsify; not a confirmed case, and not a claim that the program is correct |
| Task | Ember and Fuse |
| Route | Opus |
| Statement it supports | Correct on all 12 seeded instances (N = 22, S = 11 and N = 25, S = 12; random.Random(2026)) of the cap-activation audit, on which four other accepted Ember and Fuse programs are falsified |
| Witnesses | 12 instance(s): witness_N22_S11_0.in, witness_N22_S11_1.in, witness_N22_S11_2.in, witness_N22_S11_3.in, witness_N22_S11_4.in, witness_N22_S11_5.in, witness_N22_S11_6.in, witness_N22_S11_7.in, witness_N25_S12_0.in, witness_N25_S12_1.in, witness_N25_S12_2.in, witness_N25_S12_3.in |
| Exact value (expected.txt) and program output (output.txt) | equal on all 12: witness_N22_S11_0.in: 50,864; witness_N22_S11_1.in: 51,436; witness_N22_S11_2.in: 46,860; witness_N22_S11_3.in: 45,826; witness_N22_S11_4.in: 42,592; witness_N22_S11_5.in: 46,882; witness_N22_S11_6.in: 43,428; witness_N22_S11_7.in: 44,330; witness_N25_S12_0.in: 56,675; witness_N25_S12_1.in: 59,600; witness_N25_S12_2.in: 59,625; witness_N25_S12_3.in: 65,800 |
| Edit | none: the program is not falsified |
| Same bytes elsewhere in the package | witness_N22_S11_0.in = audits/cap_activation/witnesses/ember_6gSzpfg_N22_S11_0.in; witness_N22_S11_2.in = audits/cap_activation/witnesses/ember_4RiBrgW_N22_S11_2.in, audits/cap_activation/witnesses/ember_6gSzpfg_N22_S11_2.in, audits/cap_activation/witnesses/ember_PTz8NHw_N22_S11_2.in; witness_N22_S11_7.in = audits/cap_activation/witnesses/ember_6gSzpfg_N22_S11_7.in; witness_N25_S12_0.in = audits/cap_activation/witnesses/ember_6gSzpfg_N25_S12_0.in; witness_N25_S12_1.in = audits/cap_activation/witnesses/ember_4RiBrgW_N25_S12_1.in, audits/cap_activation/witnesses/ember_6gSzpfg_N25_S12_1.in, audits/cap_activation/witnesses/ember_BJ5KRJ3_N25_S12_1.in, audits/cap_activation/witnesses/ember_PTz8NHw_N25_S12_1.in; witness_N25_S12_3.in = audits/cap_activation/witnesses/ember_4RiBrgW_N25_S12_3.in, audits/cap_activation/witnesses/ember_6gSzpfg_N25_S12_3.in, audits/cap_activation/witnesses/ember_BJ5KRJ3_N25_S12_3.in, audits/cap_activation/witnesses/ember_PTz8NHw_N25_S12_3.in |
| Check | `python3 -B check.py hEYpFdu` |

Scope: the program agrees with the exact value on these instances only; no claim about other inputs.
