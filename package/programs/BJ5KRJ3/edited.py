import sys
import time
from itertools import combinations

_START = time.time()
_TIME_BUDGET = 10**9


def _merge(mods, cycle):
    changed = True
    while changed:
        changed = False
        out = []
        i = 0
        n = len(mods)
        while i < n:
            if i + 1 < n and mods[i][1] == mods[i + 1][1]:
                h = mods[i][0] + mods[i + 1][0]
                d = mods[i][1] + cycle
                g = (mods[i][2] + mods[i + 1][2]) % 7
                out.append([h, d, g])
                i += 2
                changed = True
            else:
                out.append(mods[i])
                i += 1
        mods = out
    return mods


MAX_CYCLES = 100000


def simulate(base, pre_mask):
    """base: list of (H, D, G). pre_mask: set of indices pre-ignited."""
    mods = [[h, d, g] for (h, d, g) in base]
    total = 0  # total ignited so far

    # pre-ignition pass (cycle 0), in G ascending order
    if pre_mask:
        order = sorted(range(len(mods)), key=lambda i: mods[i][2])
        for i in order:
            if i in pre_mask:
                h, d, g = mods[i]
                h = h + d + total
                d = d ^ h
                mods[i] = [h, d, g]
                total += 1

    cycle = 1
    while cycle <= MAX_CYCLES:
        mods.sort(key=lambda x: x[2])
        ignited_any = False
        for processed in range(len(mods)):
            h, d, g = mods[processed]
            div = d + 1
            if div == 0:
                continue
            if h % div == processed:
                h = h + d + total
                d = d ^ h
                mods[processed] = [h, d, g]
                total += 1
                ignited_any = True
        mods = _merge(mods, cycle)
        if not ignited_any:
            break
        cycle += 1

    return sum(m[0] for m in mods) * len(mods)


def _num_combinations(n, s):
    # cheap bounded computation
    if s < 0 or s > n:
        return 0
    s = min(s, n - s)
    res = 1
    for i in range(s):
        res = res * (n - i) // (i + 1)
        if res > 10 ** 7:
            return 10 ** 7 + 1
    return res


def solve(n, s, base):
    if n <= 0:
        return 0
    if s <= 0:
        return simulate(base, frozenset())
    if s >= n:
        return simulate(base, frozenset(range(n)))

    best = None
    if _num_combinations(n, s) <= 10**12:
        exhausted = True
        for comb in combinations(range(n), s):
            v = simulate(base, frozenset(comb))
            if best is None or v > best:
                best = v
            if time.time() - _START > _TIME_BUDGET:
                exhausted = False
                break
        if exhausted:
            return best

    # Heuristic for large search spaces: greedy construction + local search
    chosen = []
    remaining = set(range(n))
    for _ in range(s):
        bi = None
        bv = None
        for i in remaining:
            v = simulate(base, frozenset(chosen + [i]))
            if bv is None or v > bv:
                bv, bi = v, i
        chosen.append(bi)
        remaining.discard(bi)
        if best is None or bv > best:
            best = bv

    cur = simulate(base, frozenset(chosen))
    if best is None or cur > best:
        best = cur

    # local search: swap one chosen with one unchosen while it improves
    improved = True
    while improved and time.time() - _START < _TIME_BUDGET * 2:
        improved = False
        for ci in range(len(chosen)):
            for j in list(remaining):
                cand = chosen[:ci] + chosen[ci + 1:] + [j]
                v = simulate(base, frozenset(cand))
                if v > cur:
                    cur = v
                    if v > best:
                        best = v
                    out = chosen[ci]
                    chosen = cand
                    remaining.discard(j)
                    remaining.add(out)
                    improved = True
                    break
            if improved:
                break
    return best


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    vals = [int(x) for x in data]
    n = vals[0]
    s = vals[1] if len(vals) > 1 else 0
    rest = vals[2:]
    if len(rest) < 3 * n:
        rest = rest + [0] * (3 * n - len(rest))
    H = rest[0:n]
    D = rest[n:2 * n]
    G = rest[2 * n:3 * n]
    base = [(H[i], D[i], G[i]) for i in range(n)]
    if s < 0:
        s = 0
    if s > n:
        s = n
    print(solve(n, s, base))


if __name__ == "__main__":
    main()
