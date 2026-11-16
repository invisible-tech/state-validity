import sys
import time
from itertools import combinations
from math import comb

MAX_CYCLES = 1000
TIME_BUDGET = 12.0          # seconds spent searching before bailing out
EXACT_COMBO_LIMIT = 300000  # enumerate all subsets when there are few enough


def simulate(base, preset):
    """Run the whole evolution and return the final score.

    `base`   : list of (H, D, G) tuples, in input order
    `preset` : iterable of indices of the pre-ignited modules
    """
    mods = [[h, d, g] for (h, d, g) in base]
    total = 0  # total_ignited_so_far

    # ---- pre-ignition pass ("cycle 0"), applied in G ascending order ----
    for i in sorted(set(preset), key=lambda k: (base[k][2], k)):
        h, d, g = mods[i]
        h = h + d + total
        d = d ^ h
        mods[i] = [h, d, g]
        total += 1

    cycle = 1
    while cycle <= MAX_CYCLES:
        mods.sort(key=lambda m: m[2])          # stable sort by G ascending

        ignited = 0
        processed = 0
        for m in mods:
            h = m[0]
            d = m[1]
            md = d + 1
            if md != 0 and h % md == processed:
                h = h + d + total
                d = d ^ h
                m[0] = h
                m[1] = d
                total += 1
                ignited += 1
            processed += 1

        # ---- merge adjacent modules with equal D, repeatedly ----
        changed = True
        while changed:
            changed = False
            i = 0
            while i + 1 < len(mods):
                if mods[i][1] == mods[i + 1][1]:
                    h = mods[i][0] + mods[i + 1][0]
                    d = mods[i][1] + cycle
                    g = (mods[i][2] + mods[i + 1][2]) % 7
                    mods[i:i + 2] = [[h, d, g]]
                    changed = True
                else:
                    i += 1

        if ignited == 0:
            break
        cycle += 1

    return sum(m[0] for m in mods) * len(mods)


def _exact(mods, n, s, deadline):
    best = None
    cnt = 0
    for c in combinations(range(n), s):
        v = simulate(mods, c)
        if best is None or v > best:
            best = v
        cnt += 1
        if (cnt & 2047) == 0 and time.time() > deadline:
            return best, False
    return best, True


def _beam(mods, n, s, deadline, width=12):
    beams = [((), simulate(mods, ()))]
    for _ in range(s):
        cand = {}
        for sub, _ in beams:
            for i in range(n):
                if i in sub:
                    continue
                nxt = tuple(sorted(sub + (i,)))
                if nxt not in cand:
                    cand[nxt] = simulate(mods, nxt)
        if not cand:
            break
        beams = sorted(cand.items(), key=lambda kv: -kv[1])[:width]
        if time.time() > deadline:
            break
    cur, best = max(beams, key=lambda kv: kv[1])

    # local search: swap one selected module for an unselected one
    improved = True
    while improved and time.time() <= deadline:
        improved = False
        for i in list(cur):
            for j in range(n):
                if j in cur or i not in cur:
                    continue
                nxt = tuple(sorted(tuple(x for x in cur if x != i) + (j,)))
                v = simulate(mods, nxt)
                if v > best:
                    cur, best = nxt, v
                    improved = True
            if time.time() > deadline:
                break
    return best


def solve(n, s, mods):
    if n <= 0:
        return 0
    s = max(0, min(s, n))
    if s == 0:
        return simulate(mods, ())
    if s == n:
        return simulate(mods, range(n))

    deadline = time.time() + TIME_BUDGET
    if comb(n, s) <= EXACT_COMBO_LIMIT:
        best, done = _exact(mods, n, s, deadline)
        if done:
            return best
        alt = _beam(mods, n, s, time.time() + TIME_BUDGET)
        return max(best, alt)
    return _beam(mods, n, s, deadline)


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    vals = [int(x) for x in data]
    n = vals[0]
    s = vals[1] if len(vals) > 1 else 0
    rest = vals[2:]
    mods = []
    if n > 0 and len(rest) >= 3 * n:
        # N, S, then all H values, then all D values, then all G values
        H = rest[0:n]
        D = rest[n:2 * n]
        G = rest[2 * n:3 * n]
        mods = list(zip(H, D, G))
    print(solve(n, s, mods))


if __name__ == "__main__":
    main()