# Playable puzzles

Three small browser games let anyone try the kind of planning puzzle that the paper *Diagnosing State Validity in Agent-Generated Code* examines (see the [repository README](../README.md)). Each game is one self-contained web page: no installation, no network, no account. Each page explains its rules, lets you play a small instance, checks the rules as you go, keeps your score, and can reveal the best possible answer. A second part of each page shows, at a size you can check by hand, the kind of shortcut the paper found in some of the programs. These pages are illustrations built on instances of our own; they are not the paper's inputs and do not reproduce its results.

## How to open the games

Open any of these files from this folder in a web browser (double-click it, or drag it onto a browser window):

* `twin-echo-relay/index.html`
* `twin-archive-audit/index.html`
* `genetic-research/index.html`

They work offline, on a phone or a laptop, follow the system light or dark setting, and can be played with a keyboard (Tab to move, Enter or Space to press; focus stays on the item you pressed, or moves to the next decision).

## Twin Echo Relay

**The puzzle.** Ten checkpoints arrive in order, each on the left or the right side, each paying a reward. You pick some of them, moving forward in time. Your picks must zigzag between the sides. From your third pick on, the new checkpoint also has to be compatible with the two picks before it: each checkpoint carries a few numeric tags and a few numeric requirements, and the requirements of the new checkpoint are checked against the tags of the two previous picks. Your total is the sum of the rewards you picked.

**How to play.** Green checkpoints are legal next picks. Tap one to pick it, tap your last pick to take it back. The status line explains why a checkpoint is not allowed. "New instance" draws another seeded instance.

**The best possible.** The page computes the true maximum by an exact search that organizes all legal plans by their last two picks, and shows one plan that reaches it.

**The shortcut.** A separate, curated seven-checkpoint instance compares a full search with a "shortlist" program that keeps only the K highest-scoring partial plans after each checkpoint. Slide K: at K of 4 or less the shortlist discards the only partial plan that can reach the valuable last checkpoint and returns 101; the full search returns 102. The page then states, with the paper's own figures, what the paper found on its much larger input.

## Twin Archive Audit

**The puzzle.** Two rows of five numbered blocks. An inspector visits slot 1 in both rows, then slot 2, and so on; each round you pay the two numbers in the inspected slot, and lower is better. Before each inspection you may make one move: swap two neighboring blocks in one row, then wipe one of the two blocks you moved, which sets its number to the maximum, 9, for good. You may also skip the move.

**How to play.** Press a "swap" button between two slots, choose which block to wipe, and the round plays out. "No move" skips to the inspection. Undo takes back a round.

**The best possible.** The page computes the true minimum by trying every sequence of moves, remembering board positions it has already solved.

**The shortcut.** A curated instance compares the full search (15) with a "near-sighted" program of our own that only considers moves touching the slot about to be inspected (19). The best plan starts by moving blocks far ahead of the inspector and leaving one parked for a later round. The page then states what the paper found on its six-slot input.

## Genetic Research

**The puzzle.** Based on the paper's Genetic Research Trait Selection task. A small family tree of research subjects, each with a value and possibly some traits (letters). Choose subjects to study, but never a parent and its direct child together. Your score is the sum of the chosen values plus a bonus for every distinct trait that appears on at least one chosen subject.

**How to play.** Tap a subject to choose or drop it. Blocked subjects explain why. The score line shows values and trait bonus separately.

**The best possible.** The page computes the true maximum by working up the tree and keeping, for every possible set of collected traits, the best achievable value.

**The shortcut.** A curated tree with three branches compares a full search (1,036) with a "shortlist" program that handles the branches one at a time and keeps only the K partial selections with the highest current score. For K of 7 or less it drops the selection that has collected no traits yet, which is exactly the one that wins once the final, trait-rich subject is added. The page then states what the paper found with 13 branches.

## What the pages say about the paper

Each page ends with a short note that repeats, in plain words and with the paper's own figures, what the paper established for the corresponding program: the returned value, the proved or exhaustively checked best value, and, where one was tested, the single change that restored the correct answer on that input (no change was tested for the Twin Archive Audit program). The pages make no claim about how often such errors occur, do not compare models, and do not reproduce the paper's inputs or programs.
