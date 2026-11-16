#!/usr/bin/env python3
"""Instrumenting the Survey Line collision for anngWGr on the 4-round witness.

anngWGr (Sol, accepted 15/15) represents a history by (i, j, slack): the index of the blueprint gap most recently
observed on each line and a scheduling slack, under the assumption that every inspected position observes a
blueprint gap, that the observed indices are nondecreasing along each line, and that each gap is observed on a
contiguous block of positions. This script runs the exact game in reverse time on the witness (gap form; a
reverse operation moves one gap of an adjacent pair onto the other's slot and erases the vacated slot to 0;
then slot t is inspected), with every gap tagged by its blueprint index or 'E' (erased), prints an optimal plan
with its observation sequence, and exhibits two histories that anngWGr would map to the same state but whose
residual optima differ (a violation of the future-sufficiency condition, Eq. 2).
"""
from functools import lru_cache
import itertools, sys

n = 4; P = [[1, 1, 1, 1], [2, 2, 3, 5]]
gaps = [[row[0]] + [row[j] - row[j - 1] for j in range(1, n)] for row in P]
# state: per line a tuple of (value, tag)
start = tuple(tuple((gaps[b][j], j + 1) for j in range(n)) for b in range(2))

def moves(st):
    out = [(st, None)]
    for b in (0, 1):
        line = st[b]
        for j in range(n - 1):
            a, d = line[j], line[j + 1]
            x = list(line); x[j] = (0, 'E'); x[j + 1] = a; out.append(((x if b == 0 else st[0], st[1] if b == 0 else x) if False else tuple(tuple(x) if bb == b else st[bb] for bb in (0, 1)), (b + 1, j + 1, 'move right, erase left')))
            y = list(line); y[j] = d; y[j + 1] = (0, 'E'); out.append((tuple(tuple(y) if bb == b else st[bb] for bb in (0, 1)), (b + 1, j + 1, 'move left, erase right')))
    return out

@lru_cache(None)
def V(t, st):
    """Residual optimal score from configuration st with t slots already inspected (reverse time)."""
    if t == n: return 0
    return max(ns[0][t][0] + ns[1][t][0] + V(t + 1, ns) for ns, _ in moves(st))

def plans(t, st):
    if t == n: yield []; return
    best = V(t, st)
    for ns, mv in moves(st):
        if ns[0][t][0] + ns[1][t][0] + V(t + 1, ns) == best:
            for rest in plans(t + 1, ns): yield [(t + 1, mv, ns, (ns[0][t], ns[1][t]))] + rest

def obs_sequence(plan):
    return [[step[3][b] for step in plan] for b in (0, 1)]

def block_structured(seq):
    """anngWGr's vocabulary: every observation is a blueprint gap (no 'E'), indices nondecreasing, each index on
    one contiguous block."""
    tags = [tag for _, tag in seq]
    if any(t == 'E' for t in tags): return False, "observes an erased (zero) gap"
    if any(tags[k] > tags[k + 1] for k in range(len(tags) - 1)): return False, "observed indices decrease"
    seen = []
    for t in tags:
        if seen and t != seen[-1] and t in seen: return False, "a gap observed on two separate blocks"
        seen.append(t)
    return True, ""

print(f"witness: n={n} blueprint positions {P} -> gaps {gaps}")
print(f"exact optimum (full configuration game) = {V(0, start)}; anngWGr outputs 9")
allp = list(plans(0, start))
print(f"{len(allp)} optimal plans. Observation sequences (per line, (value, blueprint index or E)) and whether anngWGr's vocabulary contains them:")
unrep_reasons = set()
for p in allp:
    seqs = obs_sequence(p); ok = [block_structured(s) for s in seqs]
    print("  line1:", seqs[0], "line2:", seqs[1], "| representable:", all(o for o, _ in ok), [r for o, r in ok if not o])
    for o, r in ok:
        if not o: unrep_reasons.add(r)
print("reasons no optimal plan is representable:", sorted(unrep_reasons))

# Collision: anngWGr's reading of a history is (last index observed on line 1, last index on line 2, slack).
# slack = B - l - W, B = blocks started, l = positions done, W = positioning work |i - l| summed at block starts.
def reading(plan_prefix):
    seqs = obs_sequence(plan_prefix); l = len(plan_prefix); B = 0; W = 0; last = []
    for s in seqs:
        tags = [tag for _, tag in s]
        last.append(tags[-1])
        prev = None
        for pos, tg in enumerate(tags, start=1):
            if tg != prev: B += 1; W += abs((tg if tg != 'E' else pos) - pos)
            prev = tg
    return (last[0], last[1], B - l - W)

p_opt = allp[0]
h1 = p_opt[:1]                      # the optimal plan's first reverse step: erase slot 1 of line 1, observe 0 there
# h2: the same observations (0 on line 1, 2 on line 2 at slot 1) produced by a history the vocabulary can name:
# move the zero-valued blueprint gap 2 onto slot 1 (erasing slot 2), i.e. "observe blueprint gap 2".
h2 = None
for ns, mv in moves(start):
    if mv == (1, 1, 'move left, erase right'): h2 = [(1, mv, ns, (ns[0][0], ns[1][0]))]
print()
print("two histories after reverse step 1 (inspection of slot 1) with identical observations:")
print(f"  h1 (optimal plan's move {h1[0][1]}): observes {h1[0][3]}; no anngWGr state (reading would be {reading(h1)}); residual optimum = {V(1, h1[0][2])}")
print(f"  h2 (move {h2[0][1]}): observes {h2[0][3]}; anngWGr state {reading(h2)}; residual optimum = {V(1, h2[0][2])}")
# best total over histories anngWGr's vocabulary can name (exhaustive over all move sequences)
best_rep = 0; cnt = 0
def rec(t, st, plan):
    global best_rep, cnt
    if t == n:
        seqs = obs_sequence(plan); cnt += 1
        if all(block_structured(s)[0] for s in seqs): best_rep = max(best_rep, sum(x[0] for s in seqs for x in s))
        return
    for ns, mv in moves(st): rec(t + 1, ns, plan + [(t + 1, mv, ns, (ns[0][t], ns[1][t]))])
rec(0, start, [])
print(f"histories enumerated: {cnt}; best total over histories in anngWGr's vocabulary: {best_rep} (= the program's output)")
import json
json.dump({"optimum": V(0, start), "program": 9, "n_optimal_plans": len(allp), "unrepresentable_reasons": sorted(unrep_reasons),
           "h1": {"move": h1[0][1], "observes": h1[0][3], "residual": V(1, h1[0][2])},
           "h2": {"move": h2[0][1], "observes": h2[0][3], "reading": reading(h2), "residual": V(1, h2[0][2])},
           "histories_enumerated": cnt, "best_representable_total": best_rep},
          open("collision_anng.json", "w"), indent=1, default=str)
