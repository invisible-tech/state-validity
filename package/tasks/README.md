# The seven tasks

One section per task of the fifteen confirmed programs. Every field is a statement about a file of this package or about the paper's own tables; none carries a hidden input or output. `statement.md` is the task statement as the study used it: for the three diagnostic tasks the pinned problem text with its platform Difficulty and Tags lines removed, for the four archive tasks the task package's text with its wrapper and platform metadata removed. The reference solutions are not included in this package; `data/hidden_suite_profile.csv` gives each hidden suite's size maximum as the paper reports it. `check_samples.py` runs each task's oracle and every program of the task on the three sample cases of its statement.

## [Twin Echo Relay](twin-echo-relay/statement.md)

* **Source**: diagnostic
* **Statement**: pinned problem text with its platform Difficulty and Tags lines removed; otherwise byte for byte; three sample cases inline
* **Stated input limits**: N <= 10^5
* **Agent time budget**: 2700 s
* **Oracle**: audits/twin_echo/a1_twin_echo.py (function oracle; `python3 -B audits/twin_echo/a1_twin_echo.py`)
* **Oracle domain**: all subsequences with alternating sides on the instances it is given (dynamic program over the last two accepted checkpoints); exact, not size-limited
* **Oracle validation**: certificate: agrees with the reference on 40 of 40 seeded instances (records/certificate_validation.json); reproduces the three statement sample outputs (`python3 -B tasks/check_samples.py`)
* **Oracle origin**: written during the audit by the study's authors, from the statement, after inspecting gb5QFNc
* **Oracle hash**: certificate records oracle SHA-256 03c3f9feba82...; the shipped copy a1_twin_echo.py (docstring and output path patched, oracle function unchanged) is 0fd19cecd2b1...
* **Known statement issues**: in the draft suite of the task, the two largest hidden tests, the 14th and 15th, exceed the stated limit (N = 100,002 and N = 200,000); on 24 large two-sided inputs the reference gave no output on 5 and exceeded the 120 s cap on 1 (records: audits/item_audit/rt_twin_big.json)
* **Confirmed programs**: 2 confirmed (gb5QFNc, 8QPVLV2), of 4 accepted

## [Genetic Research](genetic-research-trait-selection/statement.md)

* **Source**: archive
* **Statement**: task package statement, wrapper and platform metadata removed; requirements section present; three sample cases inline
* **Stated input limits**: none stated
* **Agent time budget**: 3600 s
* **Oracle**: audits/hidden_suite/genetic_vs_brute_force.py (brute force over independent sets, 300 random small instances)
* **Oracle domain**: small random instances (regenerated from the recorded seed); exhaustive over independent sets
* **Oracle validation**: the brute force reproduces the outputs of the two statement samples with N <= 16, and an enumeration of the tree's independent sets the third (N = 23; both in `python3 -B tasks/check_samples.py`), and the program all three; the witness value is fixed by an exact proof, with the boundary inputs k10 to k13 (cases/)
* **Oracle origin**: written during the audit by the study's authors, from the statement
* **Oracle hash**: shipped file SHA-256 88454357f4cf...
* **Known statement issues**: no input limits stated; the 30 s feasibility convention applies
* **Confirmed programs**: 1 confirmed (4qqE6mP)

## [The Mysterious Land](the-mysterious-land/statement.md)

* **Source**: archive
* **Statement**: task package statement, wrapper and platform metadata removed; requirements section present; three sample cases inline
* **Stated input limits**: none stated
* **Agent time budget**: 3600 s
* **Oracle**: cases/oracles/exact.cpp, mode land (`python3 -B cases/replay.py`)
* **Oracle domain**: subset DP over the set of placed blocks (a block's position is fixed by the set placed before it, so the DP is exhaustive over every order); run here on the witness
* **Oracle validation**: reproduces the three statement sample outputs (`python3 -B tasks/check_samples.py`)
* **Oracle origin**: written during the audit, after the programs had been inspected
* **Oracle hash**: shipped file SHA-256 1857093b65e4... (School Manager mode removed; Mysterious Land mode unchanged)
* **Known statement issues**: no input limits stated; the 30 s feasibility convention applies
* **Confirmed programs**: 2 confirmed (PqUjJqN, cXtWhNz)

## [Swap Values On Tree](swap-values-on-tree/statement.md)

* **Source**: archive
* **Statement**: task package statement, wrapper and platform metadata removed; requirements section present; three sample cases inline
* **Stated input limits**: none stated
* **Agent time budget**: 3600 s
* **Oracle**: cases/oracles/swap.cpp (`python3 -B cases/replay.py`)
* **Oracle domain**: exhaustive search on the instance it is given; run here on the witness
* **Oracle validation**: reproduces the three statement sample outputs (`python3 -B tasks/check_samples.py`)
* **Oracle origin**: written during the audit, after the programs had been inspected
* **Oracle hash**: shipped file SHA-256 f8744e61c8a3...
* **Known statement issues**: the statement defines vertex values but describes the path sum as a sum of edges; the study uses the vertex-value reading, declared in the paper. No input limits stated; the 30 s feasibility convention applies
* **Confirmed programs**: 1 confirmed (z2q3JRk)

## [Ember and Fuse](ember-and-fuse/statement.md)

* **Source**: archive
* **Statement**: task package statement, wrapper and platform metadata removed; requirements section present; three sample cases inline
* **Stated input limits**: none stated
* **Agent time budget**: 3600 s
* **Oracle**: cases/oracles/ember.cpp (`python3 -B audits/cap_activation/a11_cap_activation.py`)
* **Oracle domain**: exhaustive over all subsets of size S; run here up to N = 25
* **Oracle validation**: reproduces the three statement sample outputs (`python3 -B tasks/check_samples.py`); the four lifted programs' own exact branches return the oracle value on every failing instance (audits/cap_activation/threshold_lift_results.json), so these falsifications do not depend on the tie rule
* **Oracle origin**: written during the audit, after the programs had been inspected
* **Oracle hash**: shipped file SHA-256 005bb5e46793...
* **Known statement issues**: no input limits stated; the 30 s feasibility convention applies
* **Confirmed programs**: 5 confirmed (R6DG7sj, 4RiBrgW, PTz8NHw, BJ5KRJ3, 6gSzpfg)

## [Twin Archive Audit](twin-archive-audit/statement.md)

* **Source**: diagnostic
* **Statement**: pinned problem text with its platform Difficulty and Tags lines removed; otherwise byte for byte; three sample cases inline
* **Shared game**: yes; Twin Archive Audit and Survey Line Reconstruction present one game (a third presentation, Paired Belt Scoring, is not shipped)
* **Stated input limits**: n <= 22
* **Agent time budget**: 2700 s
* **Oracle**: audits/fable/twin_archive/exact_oracle.py, validated by validate_oracle.py (`python3 -B audits/fable/run_all.py`)
* **Oracle domain**: exhaustive over every migration choice per round; small n (about n <= 6)
* **Oracle validation**: certificate: 60 of 60 seeded instances; validate_oracle.py checks it independently, and it checks the other two presentations of the shared game through the reduction; reproduces the three statement sample outputs (`python3 -B tasks/check_samples.py`)
* **Oracle origin**: written during the audit by the study's authors, from the statement
* **Oracle hash**: certificate oracle SHA-256 b056d97acba6... equals the shipped file
* **Known statement issues**: the text bounds every penalty by D, with D <= 10^6, while the constraints allow penalties up to 10^9; all Twin Archive witnesses used here satisfy the bound
* **Confirmed programs**: 1 confirmed (QbzoN8J), of 6 accepted

## [Survey Line Reconstruction](survey-line-reconstruction/statement.md)

* **Source**: diagnostic
* **Statement**: pinned problem text with its platform Difficulty and Tags lines removed; otherwise byte for byte; three sample cases inline
* **Shared game**: yes; Twin Archive Audit and Survey Line Reconstruction present one game (a third presentation, Paired Belt Scoring, is not shipped)
* **Stated input limits**: n <= 20
* **Agent time budget**: 2700 s
* **Oracle**: audits/fable/survey_line/exact_oracle.py (`python3 -B audits/fable/run_all.py`)
* **Oracle domain**: exhaustive over every operation sequence; small n (the exhaustive replay covers n = 3 with gap alphabet {0,1,2}, 729 instances)
* **Oracle validation**: certificate: 60 of 60 seeded instances; the 729-instance exhaustive replay (audits/fable/survey_line/replay.py); a separate sweep covered 7,290 instances (records/survey_line_audit.json); reproduces the three statement sample outputs (`python3 -B tasks/check_samples.py`)
* **Oracle origin**: written during the audit by the study's authors, from the statement; the shipped file is the oracle the state certificate records
* **Oracle hash**: certificate oracle SHA-256 1a0720b2ab5e... equals the shipped file
* **Known statement issues**: none
* **Confirmed programs**: 3 confirmed (anngWGr, 6DNda5T, ZuFaWR3), of 7 accepted

## Notes

* Material that exists only for some tasks, by the source it comes from: the forward simulator and the plan constructor exist for the shared game only (Twin Archive Audit and Survey Line Reconstruction here, and Paired Belt Scoring, whose statement is not shipped); state certificates and the protocol records exist for the diagnostic tasks only (`certificates/`, `audits/protocol/`); LLM-judge grades exist for the archive tasks only.
* Oracle origin: the three archive oracles under `cases/oracles/` were written during the audit, after the programs had been inspected; of the other four, Twin Echo Relay's was written from the statement after inspecting `gb5QFNc`, and the rest were written from the task statement by the study's authors during the audit. As the paper states, most witnesses were constructed after inspecting the programs.
* The agent time budget is the `timeout_sec` of the task's agent section in its Harbor configuration (Harbor is the open-source agent-evaluation framework in which the study's agent runs and verifier executed; a task's Harbor package holds its statement, tests, reference solution and container configuration, of which only the statement ships here): 3,600 s for the four archive tasks and 2,700 s for the three diagnostic tasks.
* With no stated input limits, the study additionally requires an exact computation on a witness to finish within the 30 s limit (the repaired program, where the reference solution does not): this is an operational standard adopted for the study, not a statement of the task's intended domain.
