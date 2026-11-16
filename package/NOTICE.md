# Notice

This package is a curated companion to the paper. It contains only the material described in `README.md` in this folder.

## Not included in this package

* Task statements other than the seven shipped under `tasks/`: every other task prompt and problem statement.
* Hidden test suites (hidden tests), their inputs and expected outputs, and per-hidden-test outputs of any program. Only the sample cases printed in the task statements are shipped.
* Reference solutions of every task, including the seven tasks under `tasks/` (and the C++ reference solutions of the study's audits), and their outputs, except the reference outputs on the witnesses of the five audited archive tasks that the paper reports: the four archive tasks of the confirmed set (Genetic Research, The Mysterious Land, Swap Values On Tree, Ember and Fuse) and School Manager, the supplementary task whose evidence-table row ships as a record (`audits/hidden_suite/results/shipped_solutions_check.json`).
* Intermediate step and stage programs, and run statistics (step numbers, command counts, write indices).
* The LLM-judge grade export, judge reasoning and rubric text.
* Rosters and personal data.
* Every program not listed here as included. Included are the pinned programs of the 15 confirmed rows and the supplementary Ember and Fuse row of the evidence table (`programs/`, `supplementary/`), the nine control programs (`controls/`), the edited copies used in the audits, and the accepted final programs of Twin Archive Audit and Survey Line Reconstruction that the audits replay (`audits/fable/*/programs/`). Rejected programs (verifier reward 0.0), including those of the Distances audit, are not included.
* The statements, oracles, generators and programs of the five other diagnostic tasks (Deferred Clearance, Resonant Core, Twin Maturity, Octant Clockwork, Paired Belt Scoring). Their protocol outcomes are included as records.

## Third-party material

The programs in `programs/`, `supplementary/`, `controls/`, `audits/fable/*/programs/` and the `accepted.py` files in `cases/` were written by language-model agents. The edited programs (`edited.py`, `intervention.py`, `lifted_*.py`, `edited_*.py`, `repaired_*.py`, the instrumented copies) are minimal edits of those programs. They are included so the paper's results can be checked; see README.md.

## Task statements

The seven task statements under `tasks/` (four archive tasks and three diagnostic tasks, with their sample cases) are shared under the same MIT licence as the rest of the repository, with platform metadata removed as `tasks/README.md` describes.

## Licence

Licence: MIT. The licence text is the `LICENSE` file at the root of the repository (https://github.com/invisible-tech/state-validity); this package is its `package/` folder.
