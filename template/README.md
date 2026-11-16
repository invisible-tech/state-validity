# Build your own state-heavy task: a template from the paper's recipe

> **Read this first.** This template is derived from the recipe of the paper "Diagnosing State Validity in Agent-Generated Code" and from the evidence package in `../package/`. It has not been tested prospectively: no task built from it has been run against agents, and nothing here shows that a task built this way elicits state failures or that its checks catch them. It is not a validated design method. It is a specification-and-evidence checklist with three worked synthetic examples, one per defect class of the paper's criteria, so that a task, its witnesses and its controls can be written down and checked in the same form as the study's cases.

## What the paper supports, and what this template therefore is

The paper is a retrospective study: fifteen programs on seven tasks, each shown incorrect on a witness independently of the task's reference solution, each diagnosed at the level of one program's decision about its working state. What it provides for building a new task is a **discipline for specifying one and for establishing evidence about programs on it**, not a theory that predicts which task designs produce state failures. Concretely, the paper gives:

* three criteria for a program's working state (a representation is future-sufficient when equal states permit the same continuations and gain the same value from them; a transition is wrong when it admits a forbidden update or computes the wrong successor; a pruning is defective when it worsens the best attainable value), and the evidence that distinguishes a specific defect from a strategy switch, an association, or an unlocalized error;
* the contents of a **state specification** held for each diagnostic task before the runs: the reference's representation, its intended transitions, its compression rules with their justification, candidate insufficient abstractions, and one of six descriptive state kinds;
* the **reference-quality gate**: agreement with an independent small-domain oracle on seeded instances, and runtime at the stated maximum (the seeds and counts the study used are in `../package/records/certificate_validation.json`);
* the **four checks of the uniform protocol**: hidden-test replay, seeded small instances, random testing against the reference with a fixed budget and stopping rule, and fixed witness families, with independent adjudication of every disagreement;
* six **design principles** for state-aware verification (settle the statement; check reference outputs and feasibility; let the suite reach the restriction; test whether discarded information can matter later; test where restrictions bind and size budgets by pilots; adjudicate disagreements independently and give a relaxed reference a plan constructor);
* a **proposed four-step procedure** for a prospective study, explicitly not run: choose and repair tasks, specify each before generating programs, run with stated limits and controls, and report each diagnosis with acceptance, incorrectness, mechanism and intervention kept separate.

What the paper does not give, and this template does not pretend to: a way to choose task parameters so that agents fail, an estimate of how often any design produces failures, a detection budget that transfers from the study's tasks to a new one, or any claim about models, prevalence, mechanisms inside models, horizon scaling or training. The template is therefore a **checklist with a kit**, and it should shrink or grow with that evidence, not ahead of it.

## What is here

```text
template/
  README.md                      this file
  TASK_SPECIFICATION.md          the fill-in skeleton: statement and contract, state specification, reference and gate,
                                 hidden tests, witness families, controls, the checks that apply, the diagnosis report
  run_checks.py                  runs ../package/check.py on this folder (no new checker); --write-manifest rewrites MANIFEST.sha256
  MANIFEST.sha256                SHA-256 of every file here, in the package's format
  tasks/<task>/                  one folder per synthetic task, each with the same six files: statement.md (three samples
                                 inline), state_specification.md (the skeleton's state section filled in), reference.py,
                                 oracle.py (exhaustive, N <= 16), gate.py (the reference-quality gate) and
                                 make_hidden_tests.py (seeded hidden tests written outside the tree, with the reach check)
    relay-ledger/                pruning defect: the easiest example
    shift-ledger/                transition defect
    pass-ledger/                 collision (insufficient representation)
  programs/<example>/            one synthetic incorrect program per task, in the package's kit: program.py, witness.in,
                                 expected.txt (comparison value and its basis), output.txt, edited.py and edit.diff (the
                                 localizing edit), card.md
    capped-example/              Relay Ledger: keeps only the 2 best histories (the cap is lifted in the edit)
    reset-example/               Shift Ledger: resets the night-run counter on a skipped shift (the skip is fixed in the edit)
    merged-example/              Pass Ledger: keys the frontier by the last colour only (the pass flag joins the key in the edit)
  controls/<example>/            each task's reference solution as a control on the same witness, in the package's control kit
    relay-reference/             Relay Ledger
    shift-reference/             Shift Ledger
    pass-reference/              Pass Ledger
```

**Everything under `tasks/`, `programs/` and `controls/` is synthetic.** The tasks, the programs, the witnesses and all their values were written for this template. No task statement, hidden test, trajectory, judge output or program of the study is copied here; the study's real cases are in `../package/`, where each card names the file behind every value.

## The three examples and the defect class each illustrates

| Task | Defect class (paper's criterion) | Program and its shortcut | Witness and values (synthetic) | Edit | Signature |
|---|---|---|---|---|---|
| Relay Ledger (`tasks/relay-ledger/`) | pruning: discarding histories so that the best attainable value worsens | `capped-example`: keeps the 2 highest-valued histories after every entry | 12 entries: decoys of value 50, then six entries of value 100; oracle 800, program 750 | cap lifted (one line) | answer below the optimum; the needed history was discarded |
| Shift Ledger (`tasks/shift-ledger/`) | transition: an update that yields a state not describing the history and admits a forbidden plan | `reset-example`: resets the run of chosen night shifts when a shift is skipped | 9 shifts: three runs of night shifts (value 10) separated by day shifts (value -5); oracle 50, program 60 | skip keeps the run (one line) | answer above the optimum; the plan the program scores is not permitted |
| Pass Ledger (`tasks/pass-ledger/`) | collision: two histories with different permitted futures share one program state | `merged-example`: keys the frontier by the last colour, dropping the pass flag from the key | 6 entries: values 4, 4, 2, 3 then 100, 100; oracle 206, program 110 | the pass flag joins the key (three lines) | answer below the optimum; the discarded history was the only one that could take the repeat |

The three are in increasing order of what the state must carry and of how the defect shows: a count of histories, then a counter that one transition updates wrongly, then a flag whose loss merges distinct futures. All three are deliberately small and easy to expose; seeded random tests at small sizes also catch each program, which is the point of the reach checks and not evidence about any real task. The reference solution of each task is also its control, so that the kit shows a program that returns the comparison value on the same witness.

## Use it

Run from this folder. Python 3.9 or later, standard library only; the synthetic examples need no compiler.

```bash
python3 -B run_checks.py all                       # all six example folders: files, outputs, edit, oracle recomputation
python3 -B run_checks.py reset-example             # one folder
python3 -B tasks/relay-ledger/gate.py              # reference against the oracle on seeded instances; runtime at the stated maximum
python3 -B tasks/shift-ledger/gate.py
python3 -B tasks/pass-ledger/gate.py
python3 -B tasks/relay-ledger/make_hidden_tests.py /tmp/relay-ledger-hidden   # seeded hidden tests, written outside the tree, with the reach quantity per test
```

To build a task of your own:

1. Copy `TASK_SPECIFICATION.md` and fill every field, in order, before generating any program. The state specification (its second section) is the part that makes the later witnesses constructible: name what must be retained, what may be discarded and why, and one plausible shortcut that fails.
2. Write the reference solution and an independent small-domain oracle from the statement; run the gate; repair the reference or the statement until the gate passes, and record what changed.
3. Write the hidden tests from the gated reference, hold them out, and check that the suite reaches the regime in which each named shortcut binds. Each example's generator prints that quantity per test: competing colour pairs for the cap, night-run separators for the skip transition, adjacent same-colour pairs for the pass flag.
4. Build witness families from the specification, not from inspected programs, and establish the comparison value of every member by proof, exhaustive oracle, or a permitted plan checked by a simulator written from the statement.
5. For every program to be studied, make a folder in the kit of `programs/capped-example/` (and a control in the kit of `controls/relay-reference/`), run `python3 -B run_checks.py --write-manifest`, then `python3 -B run_checks.py all`. A folder passes only when the program's outputs match, the edit (if any) restores the comparison value, and the comparison value is recomputed by the `recompute:` command in `expected.txt`.
6. Write the diagnosis report (the skeleton's last section), keeping acceptance, incorrectness, mechanism and intervention separate.

## The first example in one paragraph

Relay Ledger asks for the maximum total value of a subsequence in which every chosen colour differs from the two chosen colours before it, with three colours. A future-sufficient state is the pair of the last two chosen colours, so at most ten distinct states ever compete (the two colours of a pair differ) and the reference keeps the best value per pair. The example program keeps, after every entry, only the two histories with the highest total value. On the witness (six decoys of value 50 in colour order 1, 2, 3, 1, 2, 3, then six entries of value 100 in colour order 2, 3, 1, 2, 3, 1) the exhaustive oracle gives 800, the program 750, and the one-line edit that lifts the cap 800: after the decoys the program retains the histories worth 300 and 250 and discards the one worth 200 whose last two colours (3, 1) are the only ones that can take all six finale entries. That is the paper's pruning criterion on a toy task, with the witness constructed from the state specification: histories that differ in a way the future can exploit, then a continuation that makes the difference decisive. The example is deliberately easy; seeded random tests at small sizes also expose this program, which is the point of the reach check and not evidence about any real task. The other two examples are described on their cards (`programs/reset-example/card.md`, `programs/merged-example/card.md`) and in their state specifications.

## Rules for anything added here

* Synthetic examples only. Nothing from the study's restricted material (hidden tests, reference solutions of the study's tasks, trajectories, judge output) and no real task statement is copied into this folder.
* Claims stay program-level. A filled template reports what a witness and an edit establish for one program; it makes no model comparison, no prevalence estimate, and no neural-mechanism, horizon-scaling or training-effect claim.
* Every number quoted from the study traces to a file in `../package/`; numbers in a synthetic example are labelled synthetic.
* Use the paper's terms: witness, incorrect, hidden tests, reference solution, permitted, task authors.
