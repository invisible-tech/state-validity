# The uniform retrospective protocol and its records

Two scripts here run from this package alone: `reprove_constructor.py` (the 156 constructor proofs) and
`replay_6DNda5T_witness.py` (the Survey Line `6DNda5T` witness and its edit); `collision_anng.py` also runs (see below).
The other scripts are provenance. They take the package root and the hidden-suite bundles from environment
variables: `SSR_PKG` (package root), `SSR_BUNDLES` / `SSR_REFS` (hidden_suites layout: `<task>/{input,output,solution.cpp}`),
`SSR_HS` (this directory). The bundles and references are not included in this package, so these scripts do not run from it.
Compile the constructor first: `g++ -O2 -std=c++17 -o archive_feasible_plan archive_feasible.cpp`
(`archive_feasible` is the same program without plan output).

| Script | What it does | Record |
| --- | --- | --- |
| `reprove_constructor.py` | Re-proves every shared-game disagreement (156) from this package alone: regenerates each instance from its recorded seed, runs the submitted program, constructs a plan and re-scores it with the forward simulator; no reference is read | its own output (`--out FILE`) |
| `replay_6DNda5T_witness.py` | Survey Line `6DNda5T` on the 12-round witness `witness_6DNda5T_n12.in`: the program returns 11,003,014; a constructed plan, re-scored by the forward simulator, scores 12,001,014; the edit `repaired_6DNda5T_beam20000.py` (beam 6,000 -> 20,000, the only change) returns 12,001,014; no reference is read | its own output |
| `brute_oracles_two.json` | Record only: the brute force comparison for Deferred Clearance and Resonant Core (2,000 random small instances each). The script, its oracles and its generators are not included in this package, like those tasks' statements | — |
| `archive_feasible.cpp` | Plan constructor for the shared game (Twin Archive / Survey Line / Paired Belt): beam search over exact two-row configurations, legal moves only; prints the cost of a concrete plan and, with a third argument, the plan | — |
| `verify_plan.py` | Forward simulators written from each of the three statements; replays a constructor plan (Survey Line after converting the reverse plan to a start arrangement and forward operations) and re-scores it | — |
| `feasibility_archive.py`, `feasibility_survey.py`, `feasibility_retry.py` | Regenerate every random-testing disagreement of `rt_archive.json` / `rt_survey.json` (`audits/hidden_suite/results/`), construct a plan for each, verify it, and classify: program proved wrong / reference beaten / inconclusive | `feasibility_archive.json`, `feasibility_survey.json` |
| `tightness_check.py` | Random instances at the stated limits with no program involved: does the constructor meet the reference's value (relaxation tight there)? The record also covers Paired Belt Scoring, whose generator is not included in this package, like that task's statement | `tightness_check.json` |
| `collision_anng.py` | Survey Line `anngWGr` (an omitted history in the paper's terms, not a collision; the script's docstring and comments use the earlier word and cite Eq. 2, which is not violated) instrumented on the 4-round witness: optimal plan's observation sequence, the history the program cannot name, two histories with equal first observation and different residual optima, best total over nameable histories | `collision_anng.json` |
| `opus_big_twin.py` | The two accepted exact Opus Twin Echo programs on the 24 random two-sided instances at N in {1e4, 5e4, 1e5} (120 s limit) | `opus_big_twin.json` |
| `land_timing.py` | Repaired Mysterious Land program vs original vs the task's solution: every hidden case and random instances at m = 22, 23 | `land_timing.json` |
| `repaired_6DNda5T_beam20000.py` | `6DNda5T` with only `beam_size` changed (6,000 -> 20,000); hidden-suite replay recorded, witness replay in `replay_6DNda5T_witness.py` | `repaired_6DNda5T_hidden.json` |
| `archive_feasible_small.cpp`, `archive_exact_small.cpp` | compact-value variant of the constructor (values <= 255; used with M = max gap for the one Survey Line case that needed a 3,000,000-wide beam) and an exact layered search for small values (aborts when a layer exceeds its limit) | — |
| `retry_wide.py`, `zufawr3_check.json` | wide-beam retries of the cases left open at width 40,000; the six ZuFaWR3 disagreements regenerated from the protocol's seed and verified | — |
| `rt_land.json` (and `rt_land_run1_repeated_lengths.json`) | Mysterious Land random testing in the corrected regime (22 pairwise distinct block lengths, so the programs' fallbacks run); the run-1 file is the earlier run with repeated lengths, on which the exact branch ran and neither program disagreed with the reference (the paper reports this outcome) | — |
| `random_large_n.py` | Random-instance generators (the seven tasks of the confirmed programs) and the random-testing runner of this protocol; a later version of `audits/hidden_suite/random_large_n.py` (pairwise distinct Mysterious Land lengths, reference crashes recorded, every disagreement kept) | — |
| `protocol_run.py` | The uniform retrospective protocol on every archived program of the diagnostic tasks (this copy keeps the entries and generators of Twin Echo, Twin Archive and Survey Line only; the protocol also ran on the five other diagnostic tasks, whose statements, generators and oracles are not included in this package, and their outcomes are in the records): hidden suite (30 s/case), seeded domain and witnesses (from `certificates/adjudication`), R random instances at the stated limits (30 s each; shared-game disagreements confirmed by the constructor), automatic coverage flag (size-guarded conditional never executed; computed over the hidden suite, plus the first 40 random instances for Twin Echo and the first 10 for Deferred Clearance, Resonant Core, and Octant; `SSR_COV_RANDOM`). Resume support: `SSR_TASKS`, `SSR_SKIP_PROGS`, `SSR_PREDRAW` | `protocol_results_{twin_echo,A,B,C,D}.json` (one file per process) |

Reduction used by the constructor and the simulators (paper, Appendix "Hidden-suite replay, targeted edits, and random testing", paragraph
"The shared game and the plan constructor"): Paired Belt is the game as written (erase to 0, maximize); Twin Archive is
its penalty complement c -> D - c (erase to D, minimize; penalty = 2nD - score); Survey Line on interval lengths with time
reversed is the same game with the free start as the reversed game's final state.
