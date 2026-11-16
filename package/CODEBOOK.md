# Codebook

The columns and codes of the tables in `data/` and `records/`, and how the paper's counts are read from them. A column not listed here holds what its name says (a run ID, a task, a route label, a SHA-256, a count).

## Identifiers used in every table

* `run`, or the part of `trial` after `__`: the seven-character label of the agent run that produced a program (the paper's program labels).
* `trial`: `<task>__<run>`, the task part truncated by the original run records; `task`: the task name. Archive tasks the paper does not name appear as `archive_task_NNN` (README.md, "Identifiers in the records").
* `route`: Opus, Gemini, Sol or Fable (`data/routes.csv`). `reward`: the verifier reward of the run, `1.0` accepted, `0.0` rejected.
* `package`, `pkg`, `set`, `source_set`: the set of runs a row belongs to: `C219` (the archive runs), `D7` (the initial grid on the diagnostic tasks), `Octant` (Octant Clockwork, run separately), `F4` (the later Fable reruns on the diagnostic tasks).

## data/runs.csv

One row per program folder: the 15 confirmed programs and the supplementary Ember and Fuse `kTCc33U`.

| Column | Values |
|---|---|
| `status` | `confirmed` or `supplementary` |
| `archived_reward` | the verifier reward in the run's record |
| `hidden_replay_passed`, `hidden_replay_total` | hidden tests passed and run when the pinned program is replayed on its task's hidden suite (`audits/hidden_suite/results/hidden_suite_results.json`; for `ZuFaWR3`, the protocol's hidden-suite step in `audits/protocol/protocol_results_A.json`). Recorded for the 15 confirmed programs; empty for `kTCc33U` |
| `coverage_percent` | statement coverage of `program.py` under the hidden suite, from `data/coverage_counts.csv`. Recorded for 13 programs; empty for `6DNda5T`, `ZuFaWR3` and `kTCc33U` |
| `restriction_executed` | the evidence table's "branch executed?": `yes` or `no` when the program has a size-triggered restriction (does the branch that runs only when the restriction binds execute on some hidden test), `none (no size-triggered restriction)` for the three programs without one (`QbzoN8J`, `anngWGr`, `ZuFaWR3`); empty for `kTCc33U` (see `hidden_replay_*`) |
| `agent_seconds` | the agent's interaction time in seconds (`data/agent_times.csv`) |
| `time_source` | where `agent_seconds` is read from: `run record` (for the nine archive runs, the run's trial result, `C219 archive` in `data/agent_times.csv`; for `QbzoN8J` and `ZuFaWR3`, the reduced run records in `audits/fable/*/provenance/`) or `trial summary` (the trial summary of the run), as in the paper (eleven from run records, four from trial summaries); empty for the supplementary program, since the paper reports agent times for the fifteen confirmed programs |
| `program_sha256` | SHA-256 of the shipped `program.py`, equal to the hash recorded when the program was extracted from its agent run |
| `agent_time_budget_s` | the agent's time budget of the task (3,600 s archive, 2,700 s diagnostic) |

## data/ledger.csv (the evidence table)

| Column | Values |
|---|---|
| `basis` | what fixes the comparison value: `exact proof`, `exhaustive oracle`, `constructed plan verified` (a permitted plan constructed and re-scored by the forward simulator), or, for the supplementary `kTCc33U`, `expert implementation (tie rule)`: the tie rule of a C++ solution of the task, not verified to be the reference solution in the task package |
| `repair`, `repair_edit` | whether a targeted edit was tested, and the edit |
| `counted` | `True` for the fifteen confirmed programs, `False` for the two supplementary rows: Ember and Fuse `kTCc33U`, and School Manager `thWePv5`, which is reported from records only and has no program folder |
| `specificity`, `intervention` | the evidence group of the card: `specific`, `fallback-level`, `fallback-regime`, `unlocalized`; `localizing`, `switch`, `none` (`not-counted` for the supplementary rows) |
| `mechanism_kind` | the failure the diagnosis names: `retention`, `fallback`, `transition`, `collision`, `omitted-history`, or `none` where no mechanism is localized (`not-counted` for the supplementary rows) |

## records/trials.csv and the 378 accepted archive programs

One row per archive run with a verifier outcome (2,559 runs on 217 tasks).

| Column | Values |
|---|---|
| `balanced` | `True` for the runs of the 170 tasks that ran three times on each of the four routes (12 runs per task). Route-level rates computed from these tables are not a model comparison: programs were selected retrospectively and follow-up differed by route |
| `ever_accepted` | `True` for the runs of the balanced tasks on which at least one run was accepted (70 tasks) |
| `filtered` | `True` for the runs of the 67-task archive: the 70 tasks less the three dropped on review (804 runs, 378 accepted) |

The paper's archive counts are the `filtered=True` rows: 804 runs, of which 378 have `reward` 1.0. `records/screen.csv` holds 385 accepted C219 rows, because the lexical screen also ran on the 7 accepted runs of the three dropped tasks; joined to `records/trials.csv` on `trial` and limited to `filtered=True`, it gives the paper's numbers: 378 accepted programs, 102 with a raw pattern hit, 87 dismissed (`N`), 2 left unverified (a code with `U`) and 13 restriction flags. `records/trials_manifest.jsonl` carries the same `filtered` value per run, with `has_source` (whether the program source was reconstructed).

## records/screen.csv (the lexical screen)

One row per program the screen ran on: its `trial`, `task`, `reward` and `set`.

* `pattern_classes`: the pattern classes that matched the program's source, separated by `;` (empty: no hit): `cap_name` (an identifier such as `TOP_K`, `BEAM`, `MAX_STATES`, `CAP`, `LIMIT`, `BUDGET`), `nlargest` (`heapq.nlargest` or `heapq.nsmallest`), `slice_const` (a slice by a constant of two or more digits or by a cap-named variable), `time_calls` (clock, alarm or deadline calls), `random` (use of the `random` module), `prune_word` (words such as prune, truncate, heuristic, approximate, fallback), `budget` (a work or time budget in the source).
* `adjudication_code`: the code of the manual adjudication of the hit, one or more letters separated by commas. `N`: dismissed on inspection (the matched text does not restrict the search, for example a comment, parsing or an exact method switch). `U`: left unverified (the trigger condition or the exactness of the alternative was not settled); a code that contains `U` is not a flag. Otherwise the hit stands as a restriction flag, and the letters name the kind of restriction found: `FC` a fixed cap (on a frontier, beam, state set, candidate list or window), `HF` a heuristic or greedy fallback, `TA` a time or work budget that ends the exact search, `SV` a cap described in the source as a safety valve.
* `adjudicated`: `yes` for every row with a hit (each hit was adjudicated by hand), `no` otherwise.

`records/retention.csv` uses the same codes (`codes`) for the flagged and adjudicated programs, with `falsified` (a witness falsifies the program), `restriction` (a restriction flag stands), `time_adaptive` (the restriction depends on elapsed time) and `filtered` (as in `records/trials.csv`; empty for the diagnostic-task rows).

The values "recorded" and "not verified" in `records/retention.csv` come from the study's run records and are kept as recorded.

## records/heldout_matrix.csv

One row per program and instance of a witness family applied to other programs of the same task.

| Column | Values |
|---|---|
| `instance_family`, `instance_id` | the witness family and the member |
| `source_programs` | the program or programs the family was built from |
| `tested_program`, `verdict` | the program run on the instance, and its verifier verdict (`accepted`, `rejected`) |
| `program_label` | `source` (a program the family was built from), `previously_inspected` (a program inspected before), `held_out` (any other program of the task) |
| `output`, `correct`, `completed` | the program's answer, whether it equals the exact value, and whether it finished |

## certificates/adjudication.csv

One row per program on the eight diagnostic tasks (92). `source` is the set of runs: `panel` (the initial grid `D7` and the Octant runs) or `F4` (the later Fable reruns). `outcome` is the verifier outcome (`accepted`, `wrong_output`, `timeout`, `rejected_no_case_data`, `no_reward`; `rejected_no_case_data`: rejected, with the outcome recorded at run level only); `agree`, `wrong`, `timeouts` and `domain` count the seeded instances of the state certificate; `basis` gives the reason for the `label`:

* `CERT_CONSISTENT_TESTED`: agrees with the reference on every tested instance it finished.
* `COMPUTATIONAL_CLOSURE`, `CLOSURE_CANDIDATE`: the state is supported on the tested domain and the program exceeds, or may exceed, the resource limit (the paper's computational-closure label; a resource failure, not a state defect).
* `AGREES_TESTED_WRONG_HIDDEN`: agrees on the tested domain, and its restriction is not causally localized.
* `MISSING_DISTINCTION`, `UNSAFE_PRUNING`: a state defect exhibited by a witness: merged or omitted histories, or a retention restriction whose lift restores the value.
* `SEMANTIC_DEFECT_UNASSIGNED`: incorrect on tested instances, mechanism not adjudicated.
* `CONTRACT_CONFLICT`: the statement and the tests disagree on the contract.

The labels record the certificate stage, which preceded the random testing of the protocol: `ZuFaWR3`, falsified later by random testing, keeps its certificate label `CERT_CONSISTENT_TESTED`, so the table labels 5 of the 52 accepted programs as state defects while the paper counts 6 falsified.

## Other tables

* `data/constants.json`: the headline counts the paper quotes, one key per count (for example `counted_counterexamples`, `restoring_edits`, `cohort_runs`, `cohort_accepted`; `cohort` is the archive).
* `data/agent_times.csv`: `agent_seconds`, `over_half_budget` (more than half the agent's time budget used), `exception` (the run's recorded exception, if any) and `source` (the record the time is read from: `C219 archive`, the archive run's trial result; a path under `audits/fable/*/provenance/`, a reduced run record; `trial summary`, the run's trial summary).
* `records/item_runs.jsonl`, `records/item_reruns.jsonl`: one line per run on the diagnostic tasks (initial grid and Octant; Fable reruns): `pkg`, `task`, `route`, `trial`, `reward` (`null` when the run has no reward), `has_source`.
* `records/diag_case_results.json`: per diagnostic-task run with case data, the hidden tests run (`n`) and passed, the `failure_types` and the names of the failing tests (`mismatches`).
* `records/rubric_crosscheck.csv`: mean rubric score per program group (`group`, `n` programs) for four rubric items, given by item ID only.
* The reduced run records in `audits/fable/*/provenance/` are the records of `QbzoN8J` and `ZuFaWR3`, the two runs whose agent time is a timeout (`exception_info`: `AgentTimeoutError` at the 2,700 s budget) and whose verifier reward is 1.0. Each gives the reward, the exception type and message, and the agent-execution start and finish in UTC (`Z`); `agent_seconds` is their difference, rounded to the second.
