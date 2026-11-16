import sys
import random
from itertools import combinations


def simulate(mods, pre_set):
    # mods: list of (H, D, G)
    mods = [list(m) for m in mods]
    total_ignited = 0
    # pre-ignition pass: chosen modules processed in G ascending order (stable)
    pre = sorted(pre_set, key=lambda i: mods[i][2])
    for i in pre:
        m = mods[i]
        m[0] += m[1] + total_ignited
        m[1] ^= m[0]
        total_ignited += 1

    cycle = 1
    MAX_CYCLES = 5000
    while cycle <= MAX_CYCLES:
        mods.sort(key=lambda m: m[2])  # stable sort, G ascending
        processed = 0
        any_ignited = False
        for m in mods:
            d1 = m[1] + 1
            if d1 != 0 and m[0] % d1 == processed:
                m[0] += m[1] + total_ignited
                m[1] ^= m[0]
                total_ignited += 1
                any_ignited = True
            processed += 1
        # merge adjacent modules sharing the same D (repeat until none)
        merged = True
        while merged:
            merged = False
            i = 0
            while i < len(mods) - 1:
                if mods[i][1] == mods[i + 1][1]:
                    a, b = mods[i], mods[i + 1]
                    mods[i:i + 2] = [[a[0] + b[0], a[1] + cycle,
                                      (a[2] + b[2]) % 7]]
                    merged = True
                else:
                    i += 1
        if not any_ignited:
            break
        cycle += 1
    return sum(m[0] for m in mods) * len(mods)


def ncr(n, r):
    from math import comb
    return comb(n, r)


def main() -> None:
    data = sys.stdin.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    s = int(data[idx]); idx += 1
    H = [int(data[idx + i]) for i in range(n)]; idx += n
    D = [int(data[idx + i]) for i in range(n)]; idx += n
    G = [int(data[idx + i]) for i in range(n)]; idx += n
    mods = list(zip(H, D, G))
    s = max(0, min(s, n))

    best = None
    if ncr(n, s) <= 10**12:
        for combo in combinations(range(n), s):
            sc = simulate(mods, combo)
            if best is None or sc > best:
                best = sc
    else:
        # heuristic fallback for very large search spaces:
        # greedy construction + random sampling + local search
        rng = random.Random(12345)
        cur = set()
        # greedy: add the module that gives the best score, S times
        for _ in range(s):
            best_add, best_sc = None, None
            for j in range(n):
                if j in cur:
                    continue
                sc = simulate(mods, cur | {j})
                if best_sc is None or sc > best_sc:
                    best_sc, best_add = sc, j
            cur.add(best_add)
        best = simulate(mods, cur)
        # random restarts
        for _ in range(2000):
            combo = rng.sample(range(n), s)
            sc = simulate(mods, combo)
            if sc > best:
                best = sc
        # local search around greedy set
        improved = True
        while improved:
            improved = False
            for out in list(cur):
                for inn in range(n):
                    if inn in cur:
                        continue
                    cand = (cur - {out}) | {inn}
                    sc = simulate(mods, cand)
                    if sc > best:
                        best = sc
                        cur = cand
                        improved = True
                        break
                if improved:
                    break
    print(best)


if __name__ == "__main__":
    main()
