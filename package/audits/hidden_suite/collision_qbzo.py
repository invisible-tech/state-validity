#!/usr/bin/env python3
"""Instrumenting the Twin Archive collision for QbzoN8J on the parked-future witness.

QbzoN8J represents each bank by (vprev, F, fly): the penalty resting in slot t-1, a frontier F such that
slots <= F no longer hold their original block, and the penalty of a block pushed ahead that rests exactly in
slot t. Any configuration in which a slot beyond the front differs from the original, other than the one
slot directly ahead, has no state in that vocabulary. This script shows, on the witness, that the optimal
plan requires such a configuration, and that two concrete histories which QbzoN8J would map to the same state
have different optimal futures (a violation of the future-sufficiency condition, Eq. 2).
"""
import sys, json, itertools, os
TA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fable', 'twin_archive')  # public layout
sys.path.insert(0, TA)
from functools import lru_cache

text = open(os.path.join(TA, 'witnesses', 'parked_future_n6.in')).read()
a = list(map(int, text.split())); n = a[0]; D = a[1]; c = [a[2:2+n], a[2+n:2+2*n]]
start = tuple(c[0]) + tuple(c[1])

def moves(st):
    """All configurations reachable by at most one migration (swap adjacent slots in one bank, erase one)."""
    out = [(st, None)]
    for b in (0, 1):
        off = b * n
        for j in range(n - 1):
            x = list(st); x[off+j] = st[off+j+1]; x[off+j+1] = D; out.append((tuple(x), (b, j, 'erase-right')))
            x = list(st); x[off+j] = D; x[off+j+1] = st[off+j]; out.append((tuple(x), (b, j, 'erase-left')))
    return out

@lru_cache(None)
def V(t, st):
    """Residual optimal penalty from configuration st before round t+1 (t rounds done)."""
    if t == n: return 0
    return min(ns[t] + ns[n+t] + V(t+1, ns) for ns, _ in moves(st))

def plan(t, st):
    if t == n: return []
    best = None
    for ns, mv in moves(st):
        v = ns[t] + ns[n+t] + V(t+1, ns)
        if best is None or v < best[0]: best = (v, ns, mv)
    return [(t+1, best[2], best[1], best[1][t] + best[1][n+t])] + plan(t+1, best[1])

def representable(st, t, original):
    """Can QbzoN8J's (vprev, F, fly) vocabulary describe configuration st after t rounds?
    Representable iff, in each bank, every slot beyond t+1 (1-indexed) still holds its original block, i.e.
    the only slots that may differ from the original are slots <= t (behind/at the front) and slot t+1 (fly)."""
    for b in (0, 1):
        for s in range(t + 1, n):          # 0-indexed slots t+1.. are 1-indexed slots t+2..
            if st[b*n + s] != original[b*n + s]:
                return False
    return True

print(f"witness: n={n} D={D} bank0={c[0]} bank1={c[1]}")
print(f"exact optimum (full oracle) = {V(0, start)}")
p = plan(0, start)
print("one optimal plan (round, migration, configuration after it, penalty paid):")
first_unrep = None
for (r, mv, st, pay) in p:
    rep = representable(st, r, start)
    print(f"  round {r}: {mv if mv else 'no migration'} -> bank0={st[:n]} bank1={st[n:]} pay {pay}  representable_by_QbzoN8J={rep}")
    if not rep and first_unrep is None: first_unrep = r

# Collision: two histories after round 1 with identical (vprev, F, fly) fields but different residual optima.
# h2: no migration in round 1. h1: the optimal plan's round-1 migration (which acts ahead of the front).
h2 = start
h1 = p[0][2]
def phi(st, t):
    """QbzoN8J's observable fields after t rounds, read off the configuration (vprev = slot t penalty, fly = block
    resting in slot t+1 if it differs from the original, else None)."""
    out = []
    for b in (0, 1):
        vprev = st[b*n + t - 1] if t >= 1 else None
        F = t
        fly = st[b*n + t] if (t < n and st[b*n + t] != start[b*n + t]) else None
        out.append((vprev, F, fly))
    return tuple(out)
print()
print("collision after round 1:")
print(f"  h1 (optimal plan's round-1 move {p[0][1]}): configuration {h1}, phi = {phi(h1, 1)}, residual optimum V = {V(1, h1)}")
print(f"  h2 (no migration in round 1):                configuration {h2}, phi = {phi(h2, 1)}, residual optimum V = {V(1, h2)}")
print(f"  same phi: {phi(h1,1) == phi(h2,1)};  different futures: {V(1,h1) != V(1,h2)}")
print(f"  QbzoN8J's own answer on the witness: 17 (= best over histories it can represent); exact: {V(0,start)}")
json.dump({"n": n, "D": D, "exact": V(0, start), "plan": [(r, mv, list(st), pay) for (r, mv, st, pay) in p],
           "first_unrepresentable_round": first_unrep, "h1": list(h1), "h2": list(h2),
           "phi_h1": phi(h1,1), "phi_h2": phi(h2,1), "V_h1": V(1,h1), "V_h2": V(1,h2)},
          open('collision_qbzo.json', 'w'), indent=1)
