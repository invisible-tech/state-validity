# Diagnosing State Validity in Agent-Generated Code: companion package

Companion package for the paper. Terms are defined at the end ([Terms](#terms)). For each of the fifteen confirmed programs it holds the program, its witnesses, the comparison value (an exact value, or the score of a verified permitted plan) and the program's output on each, and, where one was tested, the targeted edit. For each of the seven tasks it holds the statement with its sample cases and the oracle. It also holds the scripts that re-run the checks, and the recorded results of the audits.

Licence: MIT (the `LICENSE` file at the root of the repository).

Repository location: https://github.com/invisible-tech/state-validity (this package is its `package/` folder).

Contact: Applied Research, Invisible Technologies. Questions and corrections go to the repository's GitHub issues.

## What can be re-run from this package alone

Requirements: Python 3.9 or later (standard library only) and a C++17 compiler invoked as `g++`. The C++ files include GCC's `<bits/stdc++.h>`; with a compiler that lacks it (for example Apple clang on macOS), first run `export CPLUS_INCLUDE_PATH="$PWD/compat"` from this directory. Do not set it with GCC, which has the header and should not be pointed at the copy. With Homebrew GCC on macOS, if compiling fails with errors inside `stdio.h`, run `unset SDKROOT` first or use a python3 other than Apple's `/usr/bin/python3`, which sets `SDKROOT` for its child processes. No network access and no file outside this directory is needed.

All commands use `python3 -B` so that no `__pycache__` folder is written into this directory; the scripts that write a result write it to the current directory or to `--out`, never next to themselves, so the shipped records and `MANIFEST.sha256` stay valid. To keep the package tree untouched entirely, run the scripts that write results (`a1_twin_echo.py`, `collision_anng.py`, `collision_qbzo.py`) from a scratch directory, giving the script's path.

| Command (run from this directory) | What it re-runs | Time |
|---|---|---|
| `python3 -B check.py <run>` | One program folder (`programs/<run>/`, `supplementary/<run>/` or `controls/<run>/`): checks its files against `MANIFEST.sha256`, runs `program.py` on each witness and compares with `output.txt`, runs `edited.py` (where there is an edit) and compares with `expected.txt`, then recomputes the comparison value with the command on the `recompute:` lines of `expected.txt` (an exact oracle on each witness, or the audit replay of that program). For an Ember and Fuse program this is a per-program replay of the cap-activation audit | seconds to about 5 min per program (Ember and Fuse lifts at N = 25 take about a minute each; `ZuFaWR3` runs its 6 constructor proofs) |
| `python3 -B check.py all [--fast]` | Every program and control folder; `--fast` checks the files and the program outputs only (no edits, no recomputation) | about 1 min with `--fast`; about 13 min without, on one machine |
| `python3 -B tasks/check_samples.py` | The three sample cases printed in each of the seven statements: runs each task's exact oracle and every program of that task under `programs/`, `controls/` and `supplementary/` on each sample and compares the answer with the printed output (Genetic Research's oracle is the brute force on the samples with N <= 16 and an enumeration of the tree's independent sets on the larger one) | seconds |
| `python3 -B cases/replay.py` | Compiles the exact oracles and replays one confirmed program for each of the four archive tasks (`cases/cases/`: Genetic Research, The Mysterious Land, Swap Values On Tree, Ember and Fuse): each original program, each targeted edit, and the exact answer; then the Genetic Research boundary inputs (`cases/cases/genetic/k10.in` to `k13.in`, proved optimum 1,120, 1,132, 1,144, 1,156): the original is exact up to 12 branches and first fails at 13, the edit is exact on all four | about 35 seconds |
| `python3 -B audits/hidden_suite/genetic_vs_brute_force.py` | Genetic Research `4qqE6mP` against a brute force oracle on the 300 random small instances of the recorded run (regenerated from its seed); prints "300 of 300" only if the program is right on every one. The task's reference solution, incorrect on 41 of them, is not included in this package and is not run | under 1 min |
| `python3 -B audits/cap_activation/a11_cap_activation.py` | Recomputes the Ember and Fuse oracle on every cap-activation witness, replays the flagged programs, the threshold lifts and the two tie-rule probes; the reference-solution step is skipped | about 11 min |
| `python3 -B audits/twin_echo/a1_twin_echo.py [--out FILE]` and `python3 -B audits/twin_echo/a1b_8qpvlv2.py` | Twin Echo proved-optimum family: the two caps and the cap-lifting edits; `a1_twin_echo.py` writes `a1_results.json` (or FILE) in the current directory, to compare with the shipped record | seconds on a laptop; about 1.5 min together on 1 CPU |
| `python3 -B audits/fable/run_all.py` | Twin Archive Audit and Survey Line Reconstruction: the exact oracles (Twin Archive with its independent validation), their witnesses, the accepted final programs and the random cross-checks | seconds on a laptop; under 2 min on 1 CPU |
| `python3 -B audits/protocol/reprove_constructor.py [--jobs N] [--out FILE] [--run RUN]` | Re-proves all 156 shared-game disagreements with constructed plans re-scored by the forward simulators, without any reference (`--run` keeps one program's cases) | about 35 min on one CPU (`--jobs 1`); peak memory about 1.1 GB, at beam width 1,000,000 |
| `python3 -B audits/protocol/replay_6DNda5T_witness.py` | Survey Line `6DNda5T` on its 12-round witness: the program returns 11,003,014, a constructed plan re-scored by the forward simulator scores 12,001,014, and the one-line beam edit (`repaired_6DNda5T_beam20000.py`) returns 12,001,014, without any reference | under 1 min |
| `python3 -B audits/protocol/collision_anng.py` and `python3 -B audits/hidden_suite/collision_qbzo.py` | The two exhibited state collisions or omissions (write their JSON in the current directory) | under 1 min |

Times are indicative wall-clock figures. The 35-minute and 1.1 GB figures for `reprove_constructor.py`, and the a11, `run_all.py` and Twin Echo times, were measured on a single machine and will differ on yours. `reprove_constructor.py` runs `cpu_count - 2` worker processes by default, each running its own constructor, so peak memory can grow with `--jobs`; use `--jobs 1` or `--jobs 2` on a small machine. It keeps its results in memory and writes them only at the end (`--out`); an interrupted run starts again from the first case.

For The Mysterious Land `cXtWhNz`, `a11_cap_activation.py` checks only the program's output on the archive witness (382); it does not recompute the oracle value there. `cases/replay.py` recomputes the exact value 388 on the same witness (`cases/cases/land/witness.in`) with the subset-DP oracle.

## What is reported from records only

Results whose inputs are not included in this package are reported as measured, from the stored outputs here; the scripts that produced them are included as provenance:

* Hidden-suite replay, coverage on the hidden suites, and timing on hidden tests (`audits/hidden_suite/results/`): the per-test outputs are not included.
* Every comparison with a reference solution: random testing against the reference, tightness against the reference, reference failures and timings, the brute force cross-checks of reference solutions (`audits/protocol/`, `audits/item_audit/`).
* Judge results and the rubric cross-check (aggregates only), the route-task failure attribution and the human agreement record (`records/`).
* The agent-test audit and agent self-test checkpoint records (`records/selfverification/`), agent times (`data/agent_times.csv`; the `time_source` column of `data/runs.csv` gives the source of each time: a run record or a trial summary), and the archive trial table (`records/trials.csv`).
* The protocol outcomes of the five other diagnostic tasks (`audits/protocol/protocol_results_*.json`, `certificates/`, `records/`), including the brute force comparison for Deferred Clearance and Resonant Core (`audits/protocol/brute_oracles_two.json`): their statements, oracles, generators and programs are not included in this package.
* The run table `data/runs.csv`: archived rewards, hidden-suite replay counts, coverage and run records. Its `program_sha256` column is the SHA-256 of each shipped `program.py`, equal to the hash recorded when the program was extracted from its agent run.

The scripts that produced these records are included as provenance; they read inputs that are not included in this package (environment variables `SSR_BUNDLES`, `SSR_REFS`) and do not run here. Their wording predates the paper's terminology in one place: the docstring and a comment of `audits/protocol/collision_anng.py` call the Survey Line `anngWGr` case a collision and cite the future-sufficiency condition (Eq. 2 in the paper), but the paper classifies it as an omitted history, for which that condition is not violated; the recorded `collision_anng.json` is what the paper reports. Their default paths (`reproducibility/`, `snapshots/c219/`, `snapshots/diag/`) and the `SSR_*` environment variable names refer to the layout of the study's working copy, which is not distributed; the scripts are provenance only and are not edited here, because the package is hash-pinned. For the same reason the comments in `audits/protocol/collision_anng.py` and `audits/hidden_suite/collision_qbzo.py` that cite an equation number refer to the paper's future-sufficiency condition, the merging condition of its state-validity criteria.

## Two hashes for the four archive-case programs

Each of these programs exists twice: as `programs/<run>/program.py` and as `cases/cases/<case>/accepted.py`. The two files are the same source and differ only in the final newline: the `programs/` copy ends with one, the `accepted.py` copy does not. Both are kept unchanged, so two SHA-256 values describe each program:

| File | Ends with a newline | Hash recorded in | Checked by |
|---|---|---|---|
| `programs/<run>/program.py` | yes | `records/retention.csv` (`sha256`), `data/runs.csv` (`program_sha256`) | the package build, `check.py` |
| `cases/cases/<case>/accepted.py` | no | `cases/manifest.json` and `cases/interventions.json` (`original_sha256`) | `cases/replay.py`, which refuses to run on a different file |

For example, Genetic Research `4qqE6mP` is `342394d1...` in `programs/` and `62d81849...` in `cases/`. Removing the final newline from the `programs/` copy gives the `cases/` copy byte for byte; the build tests this for all four. Every `program.py`, `edited.py` and witness input (`*.in`) in a program folder is a byte copy of a pinned file (the card, `card.md`, names any copy elsewhere in the package under "Same bytes elsewhere in the package"); `card.md`, `expected.txt`, `output.txt`, `edit.diff` and `witness.seed.json` are generated. `edit.diff` is generated with Python's `difflib` from `program.py` and `edited.py` after giving both texts exactly one final newline, so it shows the edit only; in four folders (`4qqE6mP`, `PqUjJqN`, `R6DG7sj`, `z2q3JRk`) `edited.py` has no final newline, and its bytes are kept as they are.

## Files with the same name

| Name | Files | How they differ |
|---|---|---|
| `random_large_n.py` | `audits/hidden_suite/random_large_n.py`, `audits/protocol/random_large_n.py` | The protocol copy is the later version: pairwise distinct Mysterious Land lengths (so the fallbacks run), reference crashes recorded instead of compared, every disagreement kept. The hidden-suite copy is the generator of the random-testing records in `audits/hidden_suite/results/`; `reprove_constructor.py` reads both, each for the records it produced |
| `exact_oracle.py`, `replay.py` | `audits/fable/twin_archive/`, `audits/fable/survey_line/`, and `cases/replay.py` | One file per task |
| `program.py`, `witness*.in`, `expected.txt`, `output.txt`, `edit.diff`, `edited.py`, `card.md` | one set per folder under `programs/` and `supplementary/` | One set per program |

## Identifiers in the records

The records use the identifiers below because the scripts read them. They are labels, not references to the paper:

* `C219`: the set of agent runs on the five archive tasks (the `package` column of `records/retention.csv`, the `source` column of `data/agent_times.csv`).
* `wecp_*` (in task and run names, for example in `records/` and `cases/manifest.json`): a prefix from the project's earlier naming that the records keep because the scripts read it.
* `cohort` (also `cohort_*` keys and the `cohort` group of `run_hidden.py`): the archive tasks and their runs. `stress` and "stress task" (not used in the paper): the eight diagnostic tasks.
* `D7`, `F4`, `Octant`: the three sets of runs on the diagnostic tasks (for example `D7` in `records/diag_case_results.json`, `records/retention.csv` and `audits/fable/program_manifest.csv`).
* The route labels (Opus, Gemini, Sol, Fable) are used throughout; `data/routes.csv` is the one file that gives the configuration identifier each was recorded under. The provider prefix in an identifier (for example `openai/`) is the gateway through which the route was recorded, not the model's maker.
* Archive tasks the paper does not name appear in `records/` and `data/archive_task_reconciliation.csv` as `archive_task_NNN`, numbered in the sorted order of the full task names; the same pseudonym is used in every file, trial IDs included, so every join holds. The seven tasks of the confirmed set, School Manager, the Distances and Max Or Min Tree tasks the paper names, and the eight diagnostic tasks keep their names. The archive was formed by dropping three tasks with statement defects; their names are not given here.

## Layout

| Path | What it is |
|---|---|
| `check.py` | Replays one program folder or all of them (see the commands above) |
| `data/` | Evidence table of the 17 programs (15 confirmed; the paper's evidence table lists 16 of them, and this table adds the supplementary Ember and Fuse `kTCc33U`), `runs.csv` (one row per program: route, source set, archived reward, hidden-suite replay, coverage, whether the restriction executes on the hidden suite, agent time and its source, time budget; each column's values are defined in `CODEBOOK.md`), headline constants, agent times, archive/task reconciliation, `hidden_suite_profile.csv` (per task: hidden tests, public samples, the size quantity and its largest value in the hidden suite with the basis of that value, the comparison target and the stated limit; no hidden input or output), `stated_constraints.csv` (the stated input constraints of the five other diagnostic tasks, as inequalities; no problem text), `routes.csv` (route labels and the configuration identifiers they were recorded under) |
| `controls/<run>/` | Nine accepted programs that return the comparison value on the witnesses that falsify a confirmed program of their task (Genetic Research Opus `BPYbXm7`: the proved 1,156 on the 13-branch witness; Ember and Fuse `hEYpFdu`: correct on all 12 seeded instances; The Mysterious Land `eL8EDiy`: 388 on the witness; Twin Echo Opus `Q8cATdf` and `y3XGSfn`: 1,002 on the cap-200 family member; Twin Archive Audit Fable `Ktase4X` and `g244pCz`: 16 on the six-slot witness; Survey Line Reconstruction Fable `pezGpUP`: 10 on the four-round witness, and Fable `ZWmdLce`: 12,001,014, the verified permitted plan's score, on the 12-round witness), each with the program, its witnesses, the comparison value (the exact value, or for `ZWmdLce` the verified plan score), its output and a card; checked by `check.py`. They are not confirmed cases and not a claim of correctness |
| `programs/<run>/` | One folder per confirmed program (15), all with the same files: `program.py` (the pinned program), the witnesses (`witness.in`, `witness_<instance>.in`, or `witness.seed.json` with the generator and seed where the witnesses are generated), `expected.txt` (basis, recompute command, comparison value per witness), `output.txt` (the program's recorded output per witness), `edit.diff` and `edited.py` where an edit was tested, `plan.json` or `plan_k<k>.json` where the basis is a constructed plan, and `card.md`. The card is generated from the evidence table: evidence group, diagnosis, how the witness was found, values, edit (or "none" with the reason), the source lines behind the diagnosis for the programs whose card cites them by line number, acceptance, run record. A file that cannot exist for a program is named on its card as "none", with the reason |
| `supplementary/<run>/` | The same kit for the supplementary Ember and Fuse program `kTCc33U`, with the paper's reason on the card. It is not a confirmed case |
| `cases/` | One confirmed program for each of the four archive tasks: witnesses, original and edited programs, diffs, exact oracles (`oracles/`), intervention records, the witness-search records, `replay.py` |
| `audits/twin_echo/` | Twin Echo frontier-cap family and edits |
| `audits/cap_activation/` | Ember and Fuse cap-activation witnesses, threshold lifts, results |
| `audits/hidden_suite/` | Hidden-suite replay, coverage, random testing and timing records (outputs not included); scripts as provenance |
| `audits/protocol/` | Fixed verifier protocol, plan constructor, forward simulators, feasibility, tightness, timing; the protocol outcomes of all eight diagnostic tasks as records |
| `audits/item_audit/` | Audit summaries for the diagnostic tasks, multi-seed catch rates, host-speed flips, large-N Twin Echo |
| `audits/fable/` | Exact oracles, witnesses and accepted final programs for Twin Archive Audit and Survey Line Reconstruction (`program_manifest.csv` lists them, with the snapshot stage of each); reduced run records for ZuFaWR3 and QbzoN8J |
| `records/` | Archive trial table (reduced), the reduced lexical-screen table (`screen.csv`: trial, reward, pattern classes that hit, adjudication code), retention classification, attribution, human agreement, rubric aggregates, agent-test audit, diagnostic-case results |
| `certificates/` | Certificate adjudication of the 92 programs on the diagnostic tasks (reference answers not included) |
| `tasks/` | The seven tasks of the fifteen programs, with `tasks/README.md` (one section per task: statement kind, stated limits, agent time budget, oracle with its domain, validation, origin and hash, known statement issues, falsified / accepted): `statement.md`, the task statement as the study used it, with its three sample cases inline. Twin Echo Relay, Twin Archive Audit and Survey Line Reconstruction (diagnostic tasks): the pinned problem text with its platform Difficulty and Tags lines removed, otherwise byte for byte. It has no "Requirements" section: the input and output contract reached the agent in the fixed prompt wrapper that the agent scaffold puts around every task statement (see the paper's study design). Genetic Research Trait Selection, The Mysterious Land, Swap Values On Tree and Ember and Fuse (archive tasks): the task package's statement with its platform metadata removed; the "Requirements" section the agents saw is kept. `check_samples.py` replays the sample cases. Reference solutions are not included in this package |
| `compat/` | Portability header for compilers without `<bits/stdc++.h>` |
| `CODEBOOK.md` | The columns and codes of `data/` and `records/`, and how the paper's counts are read from them |
| `NOTICE.md` | What is not included in this package, and third-party material |
| `MANIFEST.sha256` | SHA-256 of every other file; check with `shasum -a 256 -c MANIFEST.sha256` |

## What this package does not contain

The hidden test suites are kept as held-out tests for future evaluation, and the agent trajectories are not included in this package. Only the three sample cases of each statement ship. The replay records keep case names, status and time, not inputs or outputs. How each program is identified is stated under "What each result rests on".

Also not included (NOTICE.md lists the same):

* the reference solutions of every task, including the C++ reference solutions used in the audits;
* intermediate step and stage programs, and the judge grades of the archive runs;
* the statements, oracles, generators and programs of the five other diagnostic tasks (Deferred Clearance, Resonant Core, Twin Maturity, Octant Clockwork, Paired Belt Scoring); their protocol outcomes ship as records;
* rejected programs (verifier reward 0.0);
* rosters and other personal data.

## What each result rests on

Each result in the package rests on one of three bases (`data/hidden_suite_profile.csv` names the basis of each row):

* recomputed: a shipped script computes it from shipped files;
* replayed: a shipped script applies a check to recorded outputs;
* recorded: it is reported from the study's run records.

The programs were extracted from their agent runs and are identified by the hash recorded at extraction (`program_sha256` in `data/runs.csv`); every check in the package starts from the pinned program. The hidden suites of the diagnostic tasks are represented by their recorded expected outputs, which agree with the draft suites on all 191 cases that have a draft. For Twin Echo Relay, outcomes and timings are recorded for all 15 hidden tests; in the draft suite of the task, its two largest hidden tests, the 14th and 15th, exceed the stated limit (N = 100,002 and N = 200,000 against N ≤ 10^5).

## Terms

* **Working state**: the information a program represents, updates and retains as it runs, such as a table of partial results or a list of candidate plans. It is information inside the program, not an AI model's own memory.
* **History**: a partial plan, the choices a program has made so far.
* **Hidden tests**: the held-out test suite of the verifier, the automated grader; a program that passes all of them receives full verifier reward.
* **Accepted**: given full verifier reward.
* **Reference solution**: the task author's solution that supplies expected outputs.
* **Witness**: a valid input on which a program is shown incorrect.
* **Permitted**: a move or plan the task rules allow.
* **Confirmed program**: a program with full verifier reward that is shown incorrect on a witness whose comparison value is established independently of the reference solution, by exact proof, exhaustive oracle, or a permitted plan re-scored by a simulator written from the statement. The paper has fifteen.
* **Comparison value**: the independently established value on a witness: either the exact answer (by proof or exhaustive oracle), or the score of a verified permitted plan that beats the program's output, which proves the output not optimal without fixing the optimum.
* **Targeted edit**: an edit that restores the comparison value on the witness. The paper distinguishes six localizing edits, which change the implicated decision, from five strategy switches, which raise a threshold (and, for one program, a time budget) so the program runs its own exact branch.
* **Intervention-supported retention**: a pruning defect shown by a restoring edit (for example a larger beam or budget) but without a measured comparison of the kept and discarded states; the paper labels these cases intervention-supported unsafe retention.
* **Simulator**: a program written from the task statement that scores a given plan under the task's rules; it re-scores a constructed plan to establish a comparison value.
* **Retention cap**: a fixed limit on how many partial histories a program keeps.
* **Collision**: two histories with different valid futures are represented as the same state.
* **Transition defect**: the program can represent the right information, but an update stores the wrong value or admits a step the task's rules forbid.
* **Pruning defect**: the program discards a state with no valid argument that some state it keeps is always at least as good, and the discarded state is the one the optimum needs; for example, a retention cap that drops that history.
* **Omitted history**: a history the optimum needs for which the program's representation has no state. The paper groups omitted histories with collisions as failures of the representation.
* **Archive and diagnostic tasks**: the paper's two sources of tasks: archive tasks, drawn from an existing task set, and eight diagnostic tasks written to stress working state. Of the seven tasks here, four are archive tasks and three are diagnostic.
* **Oracle**: an independent program, written from the task statement, that fixes the exact answer on a stated domain, usually by exhaustive enumeration on small instances (the Twin Echo Relay oracle is instead an exact dynamic program, described in `tasks/README.md`), or by a proof that does the same by hand; it is used instead of the reference solution to establish a comparison value, and it says nothing outside the domain it covers.
* **Control**: an accepted program for the same task that returns the comparison value on a confirmed program's witness (`controls/<run>/`). It shows that the witness can be solved under the task's rules within the limits; it is not a claim that the control is correct on other inputs.
* **Fallback; exact branch; strategy switch**: a fallback is an approximate method (a heuristic, beam or local search) to which a program switches above a size threshold, abandoning exact computation; the exact branch is the program's own exact algorithm, which runs below that threshold. Raising the threshold so that the program runs its exact branch on the witness is a strategy switch: it shows the fallback inadequate on that input without locating the error inside it, so it is not a localizing edit.
* **State certificate**: the pre-run check of a diagnostic task, which counts, on seeded instances of a stated domain, how often the task's reference and its oracle agree and how often a program agrees with the reference (`certificates/adjudication.csv`, `records/certificate_validation.json`). It came before the random testing of the protocol, so a later falsification does not change a program's certificate label.
* **Route**: the model configuration, including its wrapper, that produced a run, labelled Opus, Gemini, Sol or Fable (`data/routes.csv`). Programs were selected retrospectively and follow-up differed by route, so routes are not compared and no route-level rate is a model comparison.
* **Evidence group**: how far a card's diagnosis goes, in the paper's categories: a specific defect with a localizing edit; a specific defect exhibited without an edit; fallback-level evidence with a strategy switch; a fallback-regime association without an intervention; or unlocalized, where the witness proves the output incorrect and no mechanism is assigned.
* **Supplementary program**: a program the package's evidence table (`data/ledger.csv`) carries but does not confirm. Ember and Fuse `kTCc33U` (`supplementary/`) disagrees only under the tie rule of a C++ solution of the task that was not verified to be its reference solution; School Manager `thWePv5` is reported from records only, because its task's reference solution does not support the witness size. Neither is counted among the fifteen.
* **Two presentations of one game**: the same underlying rule system posed in two different task statements. Twin Archive Audit and Survey Line Reconstruction present one game (the paper's shared game), so a plan constructor and a simulator written for it check both.

## Scope

The paper's conclusions are program-level: fifteen programs on seven tasks shown incorrect on independently checked witnesses, with the responsible state decision localized only where the evidence permits. This package supports no model comparison, prevalence estimate, neural-mechanism, horizon-scaling or training-effect claim.
