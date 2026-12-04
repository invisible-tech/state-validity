import sys

INF = float('inf')


def _make_options(n, D, row, anybig):
    """Builds a cached generator of the legal per-column actions of one bank.

    A state is (vprev, F, fly) where
      vprev : penalty of the block currently resting in slot t-1 (None for t == 1)
      F     : frontier such that slots <= F no longer hold their original block
      fly   : penalty of a block that has been pushed ahead of the audit front
              and is now resting exactly in slot t (None if there is none)

    An action is returned as (cost, forced, jobs_t, jobs_tm1, newstate):
      cost     penalty paid for slot t of this bank
      forced   1 if the migration of round t itself is needed by this bank
      jobs_t   number of flexible migrations with deadline t
      jobs_tm1 number of flexible migrations with deadline t-1
    """
    cache = {}

    def opts(t, st):
        key = (t, st)
        res = cache.get(key)
        if res is not None:
            return res
        vprev, F, fly = st
        occ = fly if fly is not None else (row[t - 1] if t > F else D)
        NF = F if F > t else t
        out = []
        # 1. inspect whatever occupies slot t
        out.append((occ, 0, 0, 0, (occ, NF, None)))
        # 2. push the occupant of slot t out to the left (erasing it) during round t
        if t >= 2 and occ > D:
            out.append((D, 1, 0, 0, (D, NF, None)))
        # 3. move the block of slot t-1 into slot t during round t
        if vprev is not None and vprev < occ:
            out.append((vprev, 1, 0, 0, (vprev, NF, None)))
        # 4. drag a block from a slot j > t down to slot t (j-t migrations, deadline t)
        best = occ
        for j in range(t + 1 if t + 1 > F + 1 else F + 1, n + 1):
            v = row[j - 1]
            if v < best:
                best = v
                out.append((v, 0, j - t, 0, (v, NF if NF > j else j, None)))
        # 5. push the occupant of slot t ahead (it lands in slot t+1, erasing that block)
        if t + 1 <= n and (occ != D or anybig[t + 1]):
            nf = NF if NF > t + 1 else t + 1
            out.append((D, 0, 1, 0, (D, nf, occ)))
            if vprev is not None and vprev < D:
                out.append((vprev, 1, 1, 0, (vprev, nf, occ)))
        # 6. auxiliary drag used only to erase expensive blocks ahead; the dragged
        #    block is itself overwritten in slot t, so it must arrive by slot t-1
        if fly is None and anybig[t + 1]:
            for j in range(t + 1 if t + 1 > F + 1 else F + 1, n + 1):
                if row[j - 1] <= D:
                    continue
                nf = NF if NF > j else j
                if vprev is not None and vprev < D:
                    out.append((vprev, 1, 0, j - t, (vprev, nf, None)))
                if t >= 2:
                    out.append((D, 1, 0, j - t, (D, nf, None)))
        cache[key] = out
        return out

    return opts


def solve(n: int, D: int, c: list) -> int:
    if n <= 0:
        return 0
    rowA = list(c[0])
    rowB = list(c[1])

    anybig = [False] * (n + 3)
    for x in range(n, 0, -1):
        anybig[x] = anybig[x + 1] or rowA[x - 1] > D or rowB[x - 1] > D

    optA = _make_options(n, D, rowA, anybig)
    optB = _make_options(n, D, rowB, anybig)

    start = ((None, 0, None), (None, 0, None))
    cur = {start: {0: 0}}

    for t in range(1, n + 1):
        nxt = {}
        lim1 = t - 1
        for (stA, stB), um in cur.items():
            oA = optA(t, stA)
            oB = optB(t, stB)
            items = sorted(um.items())
            for ca, fa, ja, pa, nA in oA:
                da = fa + ja + pa
                for cb, fb, jb, pb, nB in oB:
                    if fa and fb:
                        continue           # only one migration per round
                    p = pa + pb
                    if p > lim1:
                        continue
                    tot = da + fb + jb + pb
                    m = lim1 - p
                    if t - tot < m:
                        m = t - tot
                    if m < 0:
                        continue
                    k = (nA, nB)
                    dc = ca + cb
                    d = nxt.get(k)
                    if d is None:
                        d = nxt[k] = {}
                    for used, cost in items:
                        if used > m:
                            break
                        u = used + tot
                        nc = cost + dc
                        if d.get(u, INF) > nc:
                            d[u] = nc
        cur = {}
        for k, d in nxt.items():
            if not d:
                continue
            best = INF
            keep = {}
            for u in sorted(d):
                v = d[u]
                if v < best:
                    best = v
                    keep[u] = v
            cur[k] = keep

    ans = INF
    for (stA, stB), d in cur.items():
        if stA[2] is not None or stB[2] is not None:
            continue
        m = min(d.values())
        if m < ans:
            ans = m
    return ans


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    pos = 0
    n = int(data[pos]); pos += 1
    D = int(data[pos]); pos += 1
    c = []
    for _ in range(2):
        row = [int(data[pos + k]) for k in range(n)]
        pos += n
        c.append(row)
    print(solve(n, D, c))


if __name__ == "__main__":
    main()
