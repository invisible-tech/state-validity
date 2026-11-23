# State Validity

Companion evidence package for the paper **Diagnosing State Validity in Agent-Generated Code**.

For researchers and engineers who build or audit agent coding tasks and want to see, case by case, how a program that passes every test can still be wrong, and how to check it.

## Choose a path

* **Explore four small examples.** Play the interactive puzzles at [PLACEHOLDER: games website URL], or open `games/index.html` from a clone in a browser. Nothing to install, no technical background needed ([`games/`](games/README.md)).
* **Reproduce one published case.** Replay a single program with `python3 -B check.py gb5QFNc` from `package/` (see Quick start). It takes a second.
* **Build a synthetic task.** Start from the fill-in skeleton and three worked examples in [`template/`](template/README.md).

An agent's program can pass every hidden test, earn full verifier reward, and still be wrong. The paper asks whether the cause lies in one place: the program's **working state**, the information it represents, updates and retains as it runs. Each task asks for the single best plan among a huge number of possible ones. Keeping every partial plan is often too expensive, so a program must summarize what it has found, merge situations it treats as equivalent, or discard options it believes cannot help. The hard part is deciding which information can safely be removed.

The paper examines fifteen programs written by coding agents for seven exact optimization tasks. Each passed every hidden test, yet each gives an incorrect answer on a valid input that the authors found, and checked independently of the task's reference solution. Passing the tests is the starting point. The question is what the program did with its state. The evidence differs by program (key terms are under Terms below; the full glossary is in `package/README.md`):

* In eight, the paper identifies a specific state defect. In six of those eight, changing the implicated decision restores the independently established answer on the input that exposed the error; in the other two the defect is exhibited without an edit.
* In five of the other seven, the program switches to a cruder *fallback* above a size limit, and raising the limit restores the answer. One is a fallback-regime association without an intervention, and one is shown incorrect but not localized.

Each program's card (`package/programs/<run>/card.md`) gives its evidence group, the paper's label for how far the diagnosis goes.

A working state can fail in three ways, which the paper calls a collision, a transition defect and a pruning defect (see the three bullets below):

* **Merging situations that are not the same.** Two histories with different futures are recorded as one state (a collision), or the best plan's history has no state at all (an omitted history).
* **Updating the state incorrectly.** An update produces a state that no longer describes the history, for example by admitting a step the task's rules forbid.
* **Discarding information needed later.** The program keeps only the options that look best now, and drops the only route to the best answer.

For example, one program on the Twin Echo Relay task kept only the 200 highest-scoring partial plans. On an input where 201 plans compete, the lowest-scoring one is the only one that can reach a very valuable final checkpoint (a checkpoint is one item of the task's input sequence; a plan picks some of them in order), and it is the one discarded. The program returns 1,001, the proved best is 1,002, and removing the limit alone restores 1,002. [`games/`](games/README.md) lets you play a small version of this.

This repository holds the evidence behind those results, program by program, together with the scripts that re-run the checks. The paper concerns the working state of programs only.

This is not a benchmark and not a leaderboard. It is the reproducible evidence package of a methodology paper: fifteen concrete, program-level cases and the means to check each one.

* Paper (arXiv): [PLACEHOLDER: arXiv link]
* Blog post: coming soon

## Terms

The full glossary is in [`package/README.md`](package/README.md#terms). The few terms this page needs:

* **Working state**: the information a program represents, updates and retains as it runs, such as a table of partial results or a list of candidate plans. It is information inside the program, not an AI model's own memory.
* **Witness**: a valid input on which a program is shown incorrect.
* **Comparison value**: the independently established value on a witness: either the exact answer (by proof or exhaustive oracle), or the score of a verified permitted plan that beats the program's output, which proves the output not optimal without fixing the optimum.
* **Targeted edit**: an edit that restores the comparison value on the witness. The paper distinguishes six localizing edits, which change the implicated decision, from five strategy switches, which raise a threshold (and, for one program, a time budget) so the program runs its own exact branch instead of a cruder fallback.
* **Fallback**: an approximate method (a heuristic, beam or local search) that a program switches to above a size threshold; its *exact branch* is the exact algorithm it runs below that threshold.
* **Oracle**: an independent solver written from the task statement that fixes the exact answer on a stated domain, usually by exhaustive enumeration on small instances.
* **Collision, transition defect, pruning defect, omitted history**: the ways a working state can fail, in the three bullets above; precise definitions are in [`package/README.md`](package/README.md#terms).

## What is here

For each of the fifteen confirmed programs the package holds the pinned program, the witness that exposes the error, the comparison value, the program's output on that witness and, where one was tested, the targeted edit. For each of the seven tasks it holds the task statement with its sample cases, and the exact oracle. The seven tasks are Twin Echo Relay, Twin Archive Audit, Survey Line Reconstruction, Genetic Research Trait Selection (Genetic Research below, as in the paper's tables), The Mysterious Land, Swap Values On Tree and Ember and Fuse. Everything is listed, with its SHA-256, in `package/MANIFEST.sha256`. The guide is [`package/README.md`](package/README.md); [`package/NOTICE.md`](package/NOTICE.md) lists what the package does not contain.

## Quick start

Requirements: Python 3.9 or later (standard library only) and a C++17 compiler invoked as `g++`. The C++ oracles include GCC's `<bits/stdc++.h>`; Apple clang on macOS lacks it, so the `echo ... || export` line below points the compiler at the package's copy only when the header is missing (with GCC it does nothing). With Homebrew GCC on macOS, if compiling fails with errors inside `stdio.h`, run `unset SDKROOT` first or use a python3 other than Apple's `/usr/bin/python3`, which sets `SDKROOT` for its child processes. No network access is needed after cloning. The checks below run archived programs written by coding agents, and some compile them: review them first, or use a disposable environment, if you do not normally run downloaded code. The commands need no credentials or secrets.

```bash
git clone https://github.com/invisible-tech/state-validity.git
cd state-validity/package
echo '#include <bits/stdc++.h>' | g++ -x c++ -std=c++17 -fsyntax-only - 2>/dev/null || export CPLUS_INCLUDE_PATH="$PWD/compat"

shasum -a 256 -c MANIFEST.sha256          # file integrity only: every file is unchanged, nothing is run
python3 -B check.py --list                # the program folders
python3 -B check.py gb5QFNc               # replay the Twin Echo example above: witness, output 1,001, edit, comparison value 1,002
python3 -B check.py all --fast            # every program, files and outputs only, no edits or recomputation (about a minute on a laptop; a slower machine can take several)
python3 -B check.py all                   # every program, with recomputation (about 13 minutes; run it in the background)
python3 -B tasks/check_samples.py         # each task's oracle and programs on the statements' sample cases
python3 -B cases/replay.py                # one confirmed program for each of the four archive tasks, then the Genetic Research program on inputs of 10 to 13 branches (exact up to 12, first wrong at 13) (about 35 seconds)
```

What success looks like: `shasum` prints `OK` after every file name; `check.py` and `tasks/check_samples.py` each end with a line that begins `RESULT: REPRODUCED`; `cases/replay.py` ends with the line `Genetic Research boundary controls reproduced: original exact for 10 to 12 branches, first wrong at 13.` A final line that begins `RESULT: MISMATCH`, a Python traceback, or a non-zero exit status is a failure worth a GitHub issue, with the command, your platform and compiler, and the output.

The longer audit replays, and what each command re-runs, are listed in [`package/README.md`](package/README.md).

## Repository structure

```text
package/    the evidence: one folder per program, the task statements, the audit scripts and records, and check.py to replay them (guide: package/README.md)
games/      four playable browser puzzles that illustrate the kind of failure the paper examines
template/   build your own task: a fill-in specification skeleton and three synthetic worked examples
```

The repository also holds `LICENSE`, `CITATION.cff`, and `.github/` (the continuous-integration workflow that runs the package, template and games checks).

## What the package supports

The paper's conclusions are program-level: fifteen programs on seven tasks shown incorrect on independently checked witnesses. The package supports exactly that, and supports no model comparison, prevalence estimate, or neural-mechanism, horizon-scaling or training-effect claim. Some results are reported from records only, because their inputs (the hidden test suites, reference solutions, agent trajectories and judge grades) are not included; `package/README.md` says which results are recomputed, replayed or recorded.

## Try the puzzles

[`games/`](games/README.md) holds four small browser games, based on four of the paper's tasks (Twin Echo Relay, Genetic Research, Twin Archive Audit and Ember and Fuse). Each is a single offline web page: open `games/index.html` in a browser to reach all four, or open one directly, for example `games/twin-echo-relay/index.html`. Each starts with a hand-sized experiment that shows a failure of the kind the paper found in some programs, then lets you play a small instance of the planning puzzle and check your score against the exact best answer. They are illustrations built on instances of our own: they are not the paper's inputs, do not reproduce its results, and support no claim beyond the paper's.

## Build your own task

[`template/`](template/README.md) turns the paper's recipe into a fill-in skeleton: the task statement and contract, the state specification (what a correct solution must retain, what it may discard and why, and a plausible shortcut that fails), the reference solution with its quality gate, the hidden tests and their reach, the witness families, the controls, the checks that apply, and the diagnosis report. Three synthetic worked examples sit in the same folder layout as the package's program folders, one for each of three defect classes (pruning defect, transition defect, collision; defined in `package/README.md`), and `template/run_checks.py` checks them with the package's own checker:

* `relay-ledger`: a pruning defect, where a retention cap on the number of histories discards the one the optimum needs;
* `shift-ledger`: a transition defect, where a skipped shift resets a run counter, so the program admits a plan the rules forbid and its answer exceeds the optimum;
* `pass-ledger`: a collision, where two histories with different permitted futures share one program state and the one the optimum needs is discarded.

The template is derived from the paper's procedure and is untested prospectively: no task built from it has been run against agents, and it is not a validated design method. Its README says what the paper supports and what it does not.

## About

This package was produced by Applied Research at Invisible Technologies.

## Contributing and issues

The package is a frozen record of the evidence behind one paper, so its files are not edited in place, and pull requests that change files under `package/` are not accepted. If a check fails on your machine, a value does not match the paper, or something in a card or record looks wrong, please open a GitHub issue with the command you ran, your platform and compiler, and the output. Corrections are made by the maintainers and listed in the repository's release notes.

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
