"""Ember and Fuse.

Simulate the ember-module evolution and choose the S pre-ignited modules
that maximise the final score = (sum of H) * (number of modules left).

Input format (whitespace separated):
    N
    S
    H_1 .. H_N
    D_1 .. D_N
    G_1 .. G_N
"""

import sys
import random
import time
from itertools import combinations

TIME_BUDGET = 3.0  # seconds spent searching subsets (heuristic fallback)


def _merge(mods, cycle):
    """Merge adjacent modules that share the same D (repeated passes)."""
    merged_any = False
    while True:
        changed = False
        new = []
        i = 0
        n = len(mods)
        while i < n:
            if i + 1 < n and mods[i][1] == mods[i + 1][1]:
                h = mods[i][0] + mods[i + 1][0]
                d = mods[i][1] + cycle
                g = (mods[i][2] + mods[i + 1][2]) % 7
                new.append([h, d, g])
                i += 2
                changed = True
            else:
                new.append(mods[i])
                i += 1
        mods = new
        if not changed:
            break
        merged_any = True
    return mods, merged_any


def simulate(base, pre, max_cycles=200000):
    """Run the full evolution.

    base : list of (H, D, G) tuples (original line order)
    pre  : iterable/set with the indices of the pre-ignited modules
    """
    mods = [list(x) for x in base]
    total = 0  # total_ignited_so_far

    # ---- pre-ignition pass (cycle 0), applied in G ascending order ----
    if pre:
        for i in sorted(range(len(mods)), key=lambda j: mods[j][2]):
            if i in pre:
                m = mods[i]
                m[0] = m[0] + m[1] + total
                m[1] = m[1] ^ m[0]
                total += 1

    seen = set()
    cycle = 1
    while cycle <= max_cycles:
        # processing order: G ascending (stable)
        idx = sorted(range(len(mods)), key=lambda j: mods[j][2])
        ignited = 0
        for processed, i in enumerate(idx):
            m = mods[i]
            d1 = m[1] + 1
            if d1 != 0 and m[0] % d1 == processed:
                m[0] = m[0] + m[1] + total
                m[1] = m[1] ^ m[0]
                total += 1
                ignited += 1
        # the modules keep this (sorted) order from now on
        mods = [mods[i] for i in idx]
        # merge adjacent modules with equal D
        mods, merged = _merge(mods, cycle)

        if ignited == 0:
            break
        cycle += 1

        # safety net against (theoretical) endless loops: once no more merges
        # happen the dynamics no longer depend on the cycle number, so a
        # repeated state means the system will never calm down.
        if merged:
            seen.clear()
        else:
            state = (total, tuple(map(tuple, mods)))
            if state in seen:
                break
            seen.add(state)

    return sum(m[0] for m in mods) * len(mods)


def _nCr(a, b):
    if b < 0 or b > a:
        return 0
    b = min(b, a - b)
    r = 1
    for k in range(b):
        r = r * (a - k) // (k + 1)
    return r


def solve(n, s, base):
    if s <= 0:
        return simulate(base, frozenset())
    if s >= n:
        return simulate(base, frozenset(range(n)))

    start = time.time()

    # ---------- greedy construction (fast, gives a good baseline) ----------
    chosen = []
    remaining = set(range(n))
    for _ in range(s):
        bestv = None
        bestj = None
        for j in remaining:
            val = simulate(base, frozenset(chosen + [j]))
            if bestv is None or val > bestv:
                bestv, bestj = val, j
        chosen.append(bestj)
        remaining.discard(bestj)
    # only sets of exactly S pre-ignited modules are valid candidates
    best = simulate(base, frozenset(chosen))

    total_subsets = _nCr(n, s)

    # ---------- exact enumeration when affordable ----------
    if total_subsets <= 250000:
        for comb in combinations(range(n), s):
            val = simulate(base, frozenset(comb))
            if val > best:
                best = val
        return best

    # ---------- heuristic: multi-start steepest-ascent local search ----------
    rng = random.Random(987654321)
    all_idx = list(range(n))
    starts = [list(chosen)]
    while True:
        for cur in starts:
            cur = list(cur)
            cur_val = simulate(base, frozenset(cur))
            if cur_val > best:
                best = cur_val
            while True:
                if time.time() - start >= TIME_BUDGET:
                    return best
                out_set = [x for x in all_idx if x not in cur]
                best_move = None
                best_move_val = cur_val
                for a in cur:
                    rest = [x for x in cur if x != a]
                    for b in out_set:
                        val = simulate(base, frozenset(rest + [b]))
                        if val > best_move_val:
                            best_move_val = val
                            best_move = (a, b)
                    if time.time() - start >= TIME_BUDGET:
                        break
                if best_move is None:
                    break
                a, b = best_move
                cur = [x for x in cur if x != a] + [b]
                cur_val = best_move_val
                if cur_val > best:
                    best = cur_val
            if time.time() - start >= TIME_BUDGET:
                return best
        # further random restarts
        starts = [rng.sample(all_idx, s) for _ in range(4)]
    return best


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    vals = [int(x) for x in data]
    n = vals[0]
    s = vals[1] if len(vals) > 1 else 0
    if n <= 0:
        print(0)
        return
    rest = vals[2:2 + 3 * n]
    while len(rest) < 3 * n:
        rest.append(0)
    H = rest[0:n]
    D = rest[n:2 * n]
    G = rest[2 * n:3 * n]
    base = [(H[i], D[i], G[i]) for i in range(n)]
    print(solve(n, max(0, min(s, n)), base))


if __name__ == "__main__":
    main()
