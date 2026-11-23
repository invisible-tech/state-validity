# Playable puzzles

Four small browser games let anyone try the kind of planning puzzle that the paper *Diagnosing State Validity in Agent-Generated Code* examines (see the [repository README](../README.md)). Each game is one self-contained web page: no installation, no network, no account. Each page opens with a small experiment, at a size you can check by hand, that shows the kind of failure the paper found in some of the programs: a program that discards an option it needed, treats two different situations as the same, or updates its records in a way the task forbids. A playable puzzle follows, with the rules checked as you go and the best possible answer on request. These pages are illustrations built on instances of our own; they are not the paper's inputs and do not reproduce its results.

## How to open the games

Open `index.html` from this folder in a web browser (double-click it, or drag it onto a browser window). It links to the four games, which you can also open directly:

* `twin-echo-relay/index.html`
* `genetic-research/index.html`
* `twin-archive-audit/index.html`
* `ember-and-fuse/index.html`

They work offline, on a phone or a laptop, follow the system light or dark setting, and can be played with a keyboard (Tab to move, Enter or Space to press; focus stays on the item you pressed, or moves to the next decision).

## Twin Echo Relay

**The experiment.** A seven-checkpoint instance of our own has five partial routes competing for a shortlist. Four have earned more points so far, and only the lowest-scoring one can reach the valuable last checkpoint. A "shortlist" program keeps only the K highest-scoring partial routes. Slide K from 4 to 5: at 4 or less the shortlist discards the only route that can reach that checkpoint and returns 101, and the full search returns 102. The page then states, with the paper's own figures, what the paper found on its much larger input.

**The puzzle.** Ten checkpoints arrive in order, each on the left or the right side, each paying a reward. You pick some of them, moving forward in time. Your picks must zigzag between the sides. From your third pick on, the new checkpoint also has to be compatible with the two picks before it: each checkpoint carries a few numeric tags and a few numeric requirements, and the requirements of the new checkpoint are checked against the tags of the two previous picks. Your total is the sum of the rewards you picked. Green checkpoints are legal next picks, and the numeric conditions can be shown or hidden. "New puzzle" draws another seeded instance.

**The best possible.** The page computes the true maximum by an exact search that organizes all legal plans by their last two picks, and shows one plan that reaches it.

## Genetic Research

**The experiment.** A tiny family tree has three branches. In each, one subject carries a trait worth a bonus and the other has a higher value and no trait; a final subject carries all three traits. Eight sets of collected traits compete for K places, and the set with no traits ranks last, yet wins once the final subject supplies every trait. Raise K from 7 to 8 to keep it: at 7 or less the shortlist returns less than the full search (1,035 at 7, against 1,036); from 8 it returns 1,036. The page then states what the paper found with 13 branches.

**The puzzle.** Based on the paper's Genetic Research Trait Selection task. A small family tree of research subjects, each with a value and possibly some traits (letters). Choose subjects to study, but never a parent and its direct child together. Your score is the sum of the chosen values plus a bonus for every distinct trait that appears on at least one chosen subject. Blocked subjects explain why.

**The best possible.** The page computes the true maximum by working up the tree and keeping, for every possible set of collected traits, the best achievable value.

## Twin Archive Audit

**The experiment.** On a five-slot board of our own, two legal first moves leave the same two values (3 and 5) in the slot the inspector checks next, and both cost the same in round one. In one you do nothing; in the other you swap two blocks far ahead and wipe one, parking a block for later. With those first moves fixed, the best possible totals are 19 and 15. A program that records only the next slot cannot tell the two situations apart, and keeping more plans would not help. The page then states what the paper found on its six-slot input.

**The puzzle.** Two rows of five numbered blocks. An inspector visits slot 1 in both rows, then slot 2, and so on; each round you pay the two numbers in the inspected slot, and lower is better. Before each inspection you may make one move: swap two neighboring blocks in one row, then wipe one of the two blocks you moved, which sets its number to the maximum, 9, for good. You may also skip the move. Press a "swap" button between two slots and choose which block to wipe; "No move" skips to the inspection, and Undo takes back a round.

**The best possible.** The page computes the true minimum by trying every sequence of moves, remembering board positions it has already solved.

## Ember and Fuse

**The experiment.** From six modules, a program must choose exactly three. The best legal choice is D, E and F. A faulty update then adds A and B, leaving five selected, and the simulation scores that set higher than any legal choice (492 against 432, with all twenty legal choices checked). A rule check on the update rejects it. The faulty update is invented for the page; it illustrates a state that breaks the task's rules, not the paper's program. The page then states what the paper found: a program whose update grew a required ten-module set to fifteen, a result above the proved maximum, and a guard on that update that restored the maximum.

**The puzzle.** A fixed six-module instance. Pick exactly three modules to pre-ignite, run the task's simulation, in which modules ignite in cycles and neighboring modules with matching drifts merge, and see your score. The simulation follows the task's rules; the page can load the winning selection, show the best legal score, and display the cycle-by-cycle trace.

**The best possible.** The page checks all twenty legal choices and reports the highest score.

## What the pages say about the paper

Each page keeps a short, collapsed note that repeats, in plain words and with the paper's own figures, what the paper established for the corresponding program: the returned value, the proved or exhaustively checked best value, and, where one was tested, the single change that restored the correct answer on that input (no change was tested for the Twin Archive Audit program). For Ember and Fuse the paper identifies an invalid state transition; it does not say whether the program scored the invalid selection or miscalculated a value, and the page says so. The pages make no claim about how often such errors occur, do not compare models, and do not reproduce the paper's inputs or programs.

## Checking the pages

`node games/test_logic.mjs`, run from the repository root with Node and no other dependency, checks that each page is self-contained, that the curated values stated on the pages and above hold, that each page's exact solver agrees with a brute force on small random instances, and that the landing page links to all four games. It also runs the Twin Archive Audit solver on the paper's own `QbzoN8J` witness. The continuous-integration workflow runs it.
