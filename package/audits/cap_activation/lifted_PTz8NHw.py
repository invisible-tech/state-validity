import sys
from itertools import combinations


def simulate(base_mods, pre_idx):
    mods = [list(m) for m in base_mods]
    total = 0  # total ignited so far across cycles

    # Pre-ignition pass: chosen modules, in G ascending order (stable)
    for i in sorted(pre_idx, key=lambda j: (mods[j][2], j)):
        m = mods[i]
        m[0] += m[1] + total
        m[1] ^= m[0]
        total += 1

    cycle = 1
    while True:
        mods.sort(key=lambda m: m[2])  # stable sort by G ascending
        processed = 0
        ignitions = 0
        for m in mods:
            d1 = m[1] + 1
            if d1 != 0 and (m[0] % d1) == processed:
                m[0] += m[1] + total
                m[1] ^= m[0]
                total += 1
                ignitions += 1
            processed += 1

        # Merge adjacent modules with equal D, repeatedly
        changed = True
        while changed:
            changed = False
            i = 0
            while i < len(mods) - 1:
                if mods[i][1] == mods[i + 1][1]:
                    H = mods[i][0] + mods[i + 1][0]
                    D = mods[i][1] + cycle
                    G = (mods[i][2] + mods[i + 1][2]) % 7
                    mods[i:i + 2] = [[H, D, G]]
                    changed = True
                    break
                i += 1

        if ignitions == 0:
            break
        cycle += 1
        if cycle > 100000:  # safety cap
            break

    return sum(m[0] for m in mods) * len(mods)


def main() -> None:
    data = sys.stdin.read().split()
    it = iter(data)
    N = int(next(it))
    S = int(next(it))
    rest = [int(next(it)) for _ in range(3 * N)]
    Hs = rest[0:N]
    Ds = rest[N:2 * N]
    Gs = rest[2 * N:3 * N]
    mods = [(Hs[i], Ds[i], Gs[i]) for i in range(N)]

    S = max(0, min(S, N))

    # Estimate number of subsets
    def ncr(n, k):
        k = min(k, n - k)
        r = 1
        for i in range(k):
            r = r * (n - i) // (i + 1)
        return r

    best = None
    if ncr(N, S) <= 10**12:
        for combo in combinations(range(N), S):
            sc = simulate(mods, combo)
            if best is None or sc > best:
                best = sc
    else:
        # Greedy construction + local search fallback for large inputs
        chosen = set()
        remaining = set(range(N))
        cur = simulate(mods, ())
        for _ in range(S):
            best_add, best_sc = None, None
            for j in remaining:
                sc = simulate(mods, tuple(chosen | {j}))
                if best_sc is None or sc > best_sc:
                    best_sc, best_add = sc, j
            chosen.add(best_add)
            remaining.discard(best_add)
            cur = best_sc
        # local swap improvement
        improved = True
        rounds = 0
        while improved and rounds < 5:
            improved = False
            rounds += 1
            for a in list(chosen):
                for b in list(remaining):
                    cand = (chosen - {a}) | {b}
                    sc = simulate(mods, tuple(cand))
                    if sc > cur:
                        cur = sc
                        chosen = cand
                        remaining = (set(range(N)) - chosen)
                        improved = True
                        break
                if improved:
                    break
        best = cur

    print(best)


if __name__ == "__main__":
    main()
