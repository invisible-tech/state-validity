# Cap activation on the open accepted flags (the paper's cap-activation results)

Eight accepted programs carried lexically flagged restrictions that no witness had activated. For the five Ember and Fuse
programs, seeded instances with C(N,S) above each program's fallback threshold (N=22,S=11 and N=25,S=12), scored by the
exhaustive oracle of the archive cases (cases/oracles/ember.cpp), falsify four (4RiBrgW, PTz8NHw, BJ5KRJ3, 6gSzpfg) and
leave hEYpFdu correct on all 12 instances. For the two Mysterious Land programs, the existing witness (expected 388)
falsifies cXtWhNz (382) and not eL8EDiy (388). The eighth flagged program is on archive_task_206, a task outside the
confirmed set. witnesses/ holds every failing instance with its expected value; results.json records program outputs
and error sides (4RiBrgW has one answer above the permitted optimum). hEYpFdu and eL8EDiy, the two programs these checks do
not falsify, ship as controls (controls/).

threshold_lift_results.json and lifted_<program>.py record the within-program threshold lift: each falsified Ember program
with only its own fallback threshold raised returns the oracle value on all 14 wrong program-instance pairs (BJ5KRJ3 with
its 8 s budget removed), so these four falsifications do not depend on the tie rule. kTCc33U (accepted, unflagged) returns 47,649 above the oracle's 46,860 on N22_S11_2 and is
recorded as supplementary; not a confirmed case.

intervention_kTCc33U_stable_current_order.py changes only kTCc33U's per-cycle sort key from (G, original index) to G alone
(stable current order); it returns the oracle's 46,860 on N22_S11_2 and leaves other outputs unchanged.

kTCc33U is supplementary; not a confirmed case: it disagrees only under the tie rule of a C++ solution of the task, not verified
to be the reference solution in the task package. That solution is not included in this package; its replay step of a11_cap_activation.py is skipped, and its results
are reported from records.

Run from this directory: python3 a11_cap_activation.py recomputes the oracle on every witness, asserts each recorded
program output, replays all 14 threshold lifts and the two tie-rule probes (--quick replays the N=22 lifts only).
