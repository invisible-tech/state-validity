# State Validity

Companion evidence package for the paper **Diagnosing State Validity in Agent-Generated Code**.

For researchers and engineers who build or audit agent coding tasks and want to see, case by case, how a program that passes every test can still be wrong, and how to check it.

An agent's program can pass every hidden test, earn full verifier reward, and still be wrong. The paper asks whether the cause lies in one place: the program's **working state**, the information it represents, updates and retains as it runs. Each task asks for the single best plan among a huge number of possible ones. Keeping every partial plan is often too expensive, so a program must summarize what it has found, merge situations it treats as equivalent, or discard options it believes cannot help. The hard part is deciding which information can safely be removed.

The paper examines fifteen programs written by coding agents for seven exact optimization tasks. Each passed every hidden test, yet each gives an incorrect answer on a valid input that the authors found and checked independently of the task's reference solution. Passing the tests is the starting point. The question is what the program did with its state. In eight of the fifteen the paper identifies a specific state defect, and in six of those eight, changing the implicated decision restores the independently established answer on the input that exposed the error. In the other seven, the program switches to a cruder fallback above a size limit, or the error is shown but not localized; each program's card (`package/programs/<run>/card.md`) gives its evidence group.

A working state can fail in three ways, which the paper calls a collision, a transition defect and a pruning defect (see Terms):

* **Merging situations that are not the same.** Two histories with different futures are recorded as one state (a collision), or the best plan's history has no state at all (an omitted history).
* **Updating the state incorrectly.** An update produces a state that no longer describes the history, for example by admitting a step the task's rules forbid.
* **Discarding information needed later.** The program keeps only the options that look best now, and drops the only route to the best answer.

For example, one program on the Twin Echo Relay task kept only the 200 highest-scoring partial plans. On an input where 201 plans compete, the lowest-scoring one is the only one that can reach a very valuable final checkpoint (a checkpoint is one item of the task's input sequence; a plan picks some of them in order), and it is the one discarded. The program returns 1,001, the proved best is 1,002, and removing the limit alone restores 1,002. [`games/`](games/README.md) lets you play a small version of this.

This repository holds the evidence behind those results, program by program, together with the scripts that re-run the checks. The paper concerns the working state of programs only, and makes no claim about what the AI models compute internally.

This is not a benchmark and not a leaderboard. It is the reproducible evidence package of a methodology paper: fifteen concrete, program-level cases and the means to check each one.

* Paper (arXiv): coming soon
* Blog post: coming soon

## Terms

* **Working state**: the information a program represents, updates and retains as it runs, such as a table of partial results or a list of candidate plans. It is information inside the program, not an AI model's own memory.
* **History**: a partial plan, the choices a program has made so far.
* **Hidden tests**: the held-out test suite of the verifier, the automated grader; a program that passes all of them receives full verifier reward.
* **Accepted**: given full verifier reward.
* **Reference solution**: the task author's solution that supplies expected outputs.
* **Witness**: a valid input on which a program is shown incorrect.
* **Permitted**: a move or plan the task rules allow.
* **Confirmed program**: a program with full verifier reward that is shown incorrect on a witness whose comparison value is established independently of the reference solution, by exact proof, exhaustive oracle, or a permitted plan re-scored by a simulator written from the statement. The paper has fifteen.
* **Comparison value**: the independently established answer on a witness.
* **Targeted edit**: an edit that restores the comparison value on the witness. The paper distinguishes six localizing edits, which change the implicated decision, from five strategy switches, which raise a threshold (and, for one program, a time budget) so the program runs its own exact branch.
* **Retention cap**: a fixed limit on how many partial histories a program keeps.
* **Collision**: two histories with different valid futures are represented as the same state.
* **Transition defect**: the program can represent the right information, but an update stores the wrong value or admits a step the task's rules forbid.
* **Pruning defect**: the program discards a state with no valid argument that some state it keeps is always at least as good, and the discarded state is the one the optimum needs; for example, a retention cap that drops that history.
* **Omitted history**: a history the optimum needs for which the program's representation has no state. The paper groups omitted histories with collisions as failures of the representation.
* **Archive and diagnostic tasks**: the paper's two sources of tasks: archive tasks, drawn from an existing task set, and eight diagnostic tasks written to stress working state. Of the seven tasks here, four are archive tasks and three are diagnostic.
* **Oracle**: an independent program, written from the task statement, that fixes the exact answer on a stated finite domain by exhaustive enumeration (or a proof that does the same by hand); it is used instead of the reference solution to establish a comparison value, and it says nothing outside the domain it enumerates.
* **Control**: an accepted program for the same task that returns the comparison value on a confirmed program's witness (`package/controls/<run>/`). It shows that the witness can be solved under the task's rules within the limits; it is not a claim that the control is correct on other inputs.
* **Fallback; exact branch; strategy switch**: a fallback is an approximate method (a heuristic, beam or local search) to which a program switches above a size threshold, abandoning exact computation; the exact branch is the program's own exact algorithm, which runs below that threshold. Raising the threshold so that the program runs its exact branch on the witness is a strategy switch: it shows the fallback inadequate on that input without locating the error inside it, so it is not a localizing edit.
* **Route**: the agent configuration (model and serving gateway) that produced a run, labelled Opus, Gemini, Sol or Fable (`package/data/routes.csv`). Programs were selected retrospectively and follow-up differed by route, so routes are not compared and no route-level rate is a model comparison.
* **Evidence group**: how far a card's diagnosis goes, in the paper's categories: a specific defect with a localizing edit; a specific defect exhibited without an edit; fallback-level evidence with a strategy switch; a fallback-regime association without an intervention; or unlocalized, where the witness proves the output incorrect and no mechanism is assigned.
* **Supplementary program**: a program the evidence table carries but does not confirm. Ember and Fuse `kTCc33U` (`package/supplementary/`) disagrees only under the tie rule of a C++ solution of the task that was not verified to be its reference solution; School Manager `thWePv5` is reported from records only, because its task's reference solution does not support the witness size. Neither is counted among the fifteen.
* **Two presentations of one game**: the same underlying rule system posed in two different task statements. Twin Archive Audit and Survey Line Reconstruction present one game (the paper's shared game), so a plan constructor and a simulator written for it check both.

## What is here

For each of the fifteen confirmed programs the package holds the pinned program, the witness input that exposes the error, the independently established comparison value, the program's output on that witness and, where one was tested, the targeted edit that restores the comparison value. For each of the seven tasks it holds the task statement as the paper used it, with its sample cases, and the exact oracle. The seven tasks are Twin Echo Relay, Twin Archive Audit, Survey Line Reconstruction, Genetic Research Trait Selection (Genetic Research below, as in the paper's tables), The Mysterious Land, Swap Values On Tree and Ember and Fuse. It also holds the audit scripts, the recorded results of the audits, and the records behind the paper's tables. Everything is listed, with its SHA-256, in `package/MANIFEST.sha256`.

The detailed guide is [`package/README.md`](package/README.md): every command, what it re-runs, how long it takes, and which results are reported from records because their inputs are not included. [`package/NOTICE.md`](package/NOTICE.md) lists what the package does not contain.

## Quick start

Requirements: Python 3.9 or later (standard library only) and a C++17 compiler invoked as `g++`. The C++ oracles include GCC's `<bits/stdc++.h>`; Apple clang on macOS lacks it, so the second line below points the compiler at the package's copy only when the header is missing (with GCC it does nothing). The `git clone` line needs network access to GitHub; every command after it runs offline.

```bash
git clone https://github.com/invisible-tech/state-validity.git
cd state-validity/package
echo '#include <bits/stdc++.h>' | g++ -x c++ -std=c++17 -fsyntax-only - 2>/dev/null || export CPLUS_INCLUDE_PATH="$PWD/compat"

shasum -a 256 -c MANIFEST.sha256          # every file is unchanged
python3 -B check.py --list                # the program folders
python3 -B check.py gb5QFNc               # replay the Twin Echo example above: witness, output 1,001, edit, comparison value 1,002
python3 -B check.py all --fast            # every program, files and outputs only (about a minute)
python3 -B check.py all                   # every program, with recomputation (about 13 minutes)
python3 -B tasks/check_samples.py         # each task's oracle and programs on the statements' sample cases
python3 -B cases/replay.py                # the four archive cases and the Genetic Research boundary controls (about 35 seconds)
```

What success looks like: `shasum` prints `OK` after every file name; `check.py` and `tasks/check_samples.py` each end with a line that begins `RESULT: REPRODUCED`; `cases/replay.py` ends with the line `Genetic Research boundary controls reproduced: original exact for 10 to 12 branches, first wrong at 13.` A final line that begins `RESULT: MISMATCH`, a Python traceback, or a non-zero exit status is a failure worth a GitHub issue, with the command, your platform and compiler, and the output.

The witness reruns reported in the paper's appendix can be repeated with these commands (paper: link coming soon). The per-program replay checks the folder's files against the manifest, runs the program on each witness and compares the answer with the recorded output, runs the edited program where there is one, and recomputes the comparison value with an exact oracle or the audit script that replays that program. The longer audit replays (for example the Twin Echo audit of the programs' retention caps; the audit of the Ember and Fuse programs' size limits; the re-proof of every disagreement on Twin Archive Audit and Survey Line Reconstruction, two presentations of one game; and the Survey Line Reconstruction witness replay) are listed with their commands in `package/README.md`.

## Repository structure

```text
package/
  README.md         the package guide: commands, what re-runs, what is reported from records
  NOTICE.md         what is not included, and third-party material
  CODEBOOK.md       columns and codes of data/ and records/
  MANIFEST.sha256   SHA-256 of every other file
  check.py          replays one program folder or all of them
  programs/<run>/   one folder per confirmed program: program, witnesses, values, output, edit, card
  supplementary/    the same kit for the supplementary program, which is not a confirmed case
  controls/<run>/   accepted programs that return the comparison value on a confirmed program's witness
  cases/            the four confirmed archive cases: witnesses, edits, exact oracles, replay
  tasks/            the seven task statements with their sample cases, and the sample replay
  audits/           the audit scripts and their recorded results
  records/          the reduced run, retention, attribution, agreement and audit records
  certificates/     certificate adjudication of the programs on the diagnostic tasks
  data/             the evidence table, run table, headline constants and profiles
  compat/           portability header for compilers without <bits/stdc++.h>
games/              three playable browser puzzles that illustrate the kind of shortcut the paper examines
  test_logic.mjs    checks the pages' curated values and that each page is self-contained (node, no dependencies)
template/           build your own task: the fill-in specification skeleton and three synthetic worked examples in the same folder layout as the package's program folders
LICENSE             MIT
CITATION.cff        citation metadata
catalog-info.yaml   service-catalog metadata for Invisible's internal developer portal
.github/            CODEOWNERS, and the workflow that runs the package, template and games checks on every push and pull request
```

## What the package does and does not support

The paper's conclusions are program-level: fifteen programs on seven tasks shown incorrect on independently checked witnesses, with the responsible state decision localized only where the evidence permits. The package supports exactly that: each case can be inspected and its checks re-run. It supports no model comparison, no prevalence estimate, and no neural-mechanism, horizon-scaling or training-effect claim.

Some results are reported from records only, because their inputs are not included: the hidden test suites (held out for future evaluation), the reference solutions, the agent trajectories and the grades of the language-model judges. The scripts that produced those records are included as provenance. `package/README.md` says which results are recomputed, replayed or recorded.

## Try the puzzles

[`games/`](games/README.md) holds three small browser games, based on three of the paper's tasks (Twin Echo Relay, Twin Archive Audit and Genetic Research). Each is a single offline web page: open `games/twin-echo-relay/index.html`, `games/twin-archive-audit/index.html` or `games/genetic-research/index.html` in a browser. You play a small instance of the planning puzzle, check your score against the exact best answer, and step through a hand-sized version of the shortcut the paper found in some programs. They are illustrations built on instances of our own: they are not the paper's inputs, do not reproduce its results, and support no claim beyond the paper's.

## Build your own task

[`template/`](template/README.md) turns the paper's recipe into a fill-in skeleton: the task statement and contract, the state specification (what a correct solution must retain, what it may discard and why, and a plausible shortcut that fails), the reference solution with its quality gate, the hidden tests and their reach, the witness families, the controls, the checks that apply, and the diagnosis report. Three synthetic worked examples sit in the same folder layout as the package's program folders, one for each of three defect classes (pruning defect, transition defect, collision; see Terms), and `template/run_checks.py` checks them with the package's own checker:

* `relay-ledger`: a pruning defect, where a retention cap on the number of histories discards the one the optimum needs;
* `shift-ledger`: a transition defect, where a skipped shift resets a run counter, so the program admits a plan the rules forbid and its answer exceeds the optimum;
* `pass-ledger`: a collision, where two histories with different permitted futures share one program state and the one the optimum needs is discarded.

The template is derived from the paper's procedure and is untested prospectively: no task built from it has been run against agents, and it is not a validated design method. Its README says what the paper supports and what it does not.

## About

This package was produced by Applied Research at Invisible Technologies. Invisible Technologies powers AI from frontier model-building research to intelligent enterprise deployment. [invisibletech.ai](https://invisibletech.ai)

## Contributing and issues

The package is a frozen record of the evidence behind one paper, so its files are not edited in place, and pull requests that change files under `package/` are not accepted. If a check fails on your machine, a value does not match the paper, or something in a card or record looks wrong, please open a GitHub issue with the command you ran, your platform and compiler, and the output. Corrections are made by the maintainers and listed in the repository's release notes.

The scripts write results only to the current directory or to `--out`, never next to themselves: run every Python command as `python3 -B`, run the scripts that write results from a scratch directory as `package/README.md` says, and check afterwards, from `package/`, that `shasum -a 256 -c MANIFEST.sha256` still passes.

## Citation

```bibtex
@article{kaushik2026statevalidity,
  title   = {Diagnosing State Validity in Agent-Generated Code},
  author  = {Kaushik, Abhishek and Feldstein, Jordan and P{\^i}rvu, Dalila and Ray, Krishnendu and Tsourides, Leo},
  year    = {2026},
  journal = {arXiv preprint},
  note    = {arXiv identifier: coming soon},
  url     = {https://github.com/invisible-tech/state-validity}
}
```

The same metadata is in [`CITATION.cff`](CITATION.cff).

## Licence

MIT, see [`LICENSE`](LICENSE) (copyright Invisible Technologies Inc.). The programs under `package/programs/`, `package/supplementary/`, `package/controls/`, `package/audits/fable/*/programs/` and the `accepted.py` files under `package/cases/` were written by language-model agents and are included so the paper's results can be checked; `package/NOTICE.md` lists this third-party material and what the package does not contain.

Maintained by Applied Research, Invisible Technologies. Questions and corrections go to the repository's GitHub issues.
