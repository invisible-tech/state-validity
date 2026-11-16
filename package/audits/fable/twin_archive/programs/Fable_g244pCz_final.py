import sys
input = sys.stdin.readline

# Bank state: (sk, sp, f, T)
#   sk: 0=N (original block alive & shown), 1=X (slot shows D / block dead),
#       2=R(sp) rider shown, 3=CVD(sp) caravan display (r remaining)
#   f : 0 none, 1..n flyer(p), FD = D-valued flyer, CVP(k) caravan prepayment
#   T : 0 or destroyed-trail end
# Migration accounting per round: at most one "consume" (actual ride/erase step this
# round) across both banks; "demand" payments draw from banked idle-round credits
# (Hall's condition enforced by paying at deadline slots).

def _moves(st, t, n):
    sk, sp, f, T = st
    q = t + 1
    Tq = T if T > q else 0
    res = []
    if sk == 3:
        r = sp
        if r >= 1:
            res.append(((3, r - 1, 0, 0), 0, 0, -3))
            res.append(((3, r - 1, 0, 0), 0, 1, -1))
            return res
        res.append(((0, 0, 0, 0), 0, 0, -2))
        res.append(((1, 0, 0, 0), 0, 1, -1))
        res.append(((2, t - 1, 0, 0), 0, 1, t - 1))
        for p2 in range(q + 1, n + 1):
            res.append(((2, p2, 0, p2), p2 - q, 0, p2))
            res.append(((1, 0, 0, p2), p2 - q, 1, -1))
            res.append(((2, t - 1, 0, p2), p2 - q, 1, t - 1))
        if q <= n - 1:
            res.append(((1, 0, q, 0), 1, 0, -1))
            res.append(((2, t - 1, q, 0), 1, 1, t - 1))
            for P in range(q + 1, n + 1):
                res.append(((1, 0, q, P), P - q, 0, -1))
                res.append(((2, t - 1, q, P), P - q, 1, t - 1))
            res.append(((0, 0, -101, 0), 1, 0, -2))
            res.append(((1, 0, -101, 0), 1, 1, -1))
            res.append(((2, t - 1, -101, 0), 1, 1, t - 1))
        return res

    if f == 0:
        if T < q:
            res.append(((0, 0, 0, 0), 0, 0, -2))
            res.append(((1, 0, 0, 0), 0, 1, -1))
        else:
            res.append(((1, 0, 0, Tq), 0, 0, -1))
        if sk == 2:
            res.append(((2, sp, 0, Tq), 0, 1, sp))
        if sk == 0:
            res.append(((2, t, 0, Tq), 0, 1, t))
        lo = max(q, T) + 1
        for p2 in range(lo, n + 1):
            res.append(((2, p2, 0, p2), p2 - q, 0, p2))
            res.append(((1, 0, 0, p2), p2 - q, 1, -1))
            if sk == 2:
                res.append(((2, sp, 0, p2), p2 - q, 1, sp))
            if sk == 0:
                res.append(((2, t, 0, p2), p2 - q, 1, t))
        if T < q and q <= n - 1:
            res.append(((1, 0, q, 0), 1, 0, -1))
            if sk == 2:
                res.append(((2, sp, q, 0), 1, 1, sp))
            if sk == 0:
                res.append(((2, t, q, 0), 1, 1, t))
            for P in range(q + 1, n + 1):
                res.append(((1, 0, q, P), P - q, 0, -1))
                if sk == 2:
                    res.append(((2, sp, q, P), P - q, 1, sp))
                if sk == 0:
                    res.append(((2, t, q, P), P - q, 1, t))
            res.append(((0, 0, -101, 0), 1, 0, -2))
            res.append(((1, 0, -101, 0), 1, 1, -1))
            if sk == 2:
                res.append(((2, sp, -101, 0), 1, 1, sp))
            if sk == 0:
                res.append(((2, t, -101, 0), 1, 1, t))
        if T >= q and q <= n - 1:
            res.append(((1, 0, -1, Tq), 1, 0, -1))
            if sk == 2:
                res.append(((2, sp, -1, Tq), 1, 1, sp))
    elif f == -1:
        if q <= n - 1:
            res.append(((1, 0, -1, Tq), 1, 0, -1))
            if sk == 2:
                res.append(((2, sp, -1, Tq), 1, 1, sp))
        res.append(((1, 0, 0, Tq), 0, 0, -1))
        lo = max(q, T) + 1
        for p2 in range(lo, n + 1):
            res.append(((2, p2, 0, p2), p2 - q, 0, p2))
            res.append(((1, 0, 0, p2), p2 - q, 1, -1))
            if sk == 2:
                res.append(((2, sp, 0, p2), p2 - q, 1, sp))
            if q <= n - 1:
                res.append(((1, 0, -1, p2), p2 - q, 0, -1))
                if sk == 2:
                    res.append(((2, sp, -1, p2), p2 - q, 1, sp))
    elif f <= -100:
        k = -f - 100
        if k + 1 <= n and q <= n - 1:
            res.append(((0, 0, f - 1, 0), 1, 0, -2))
            res.append(((1, 0, f - 1, 0), 1, 1, -1))
            if sk == 2:
                res.append(((2, sp, f - 1, 0), 1, 1, sp))
            if sk == 0:
                res.append(((2, t, f - 1, 0), 1, 1, t))
        if sk == 0:
            if q + k <= n:
                res.append(((3, k, 0, 0), 0, 1, -3))
        else:
            if q + k - 1 <= n:
                res.append(((3, k - 1, 0, 0), 0, 0, -3))
    else:
        if q <= n - 1:
            res.append(((1, 0, f, Tq), 1, 0, -1))
            if sk == 2:
                res.append(((2, sp, f, Tq), 1, 1, sp))
        res.append(((2, f, 0, Tq), 0, 0, f))
        res.append(((1, 0, 0, Tq), 0, 1, -1))
        lo = max(q, T) + 1
        for p2 in range(lo, n + 1):
            res.append(((2, p2, 0, p2), p2 - q, 0, p2))
            res.append(((1, 0, 0, p2), p2 - q, 1, -1))
            if sk == 2:
                res.append(((2, sp, 0, p2), p2 - q, 1, sp))
            if q <= n - 1:
                res.append(((1, 0, f, p2), p2 - q, 0, -1))
                if sk == 2:
                    res.append(((2, sp, f, p2), p2 - q, 1, sp))
    return res


def solve(n: int, D: int, c: list) -> int:
    INF = float('inf')
    Dv = D

    # ---- state packing ----
    def fenc(f):
        if f == 0:
            return 0
        if f == -1:
            return 1
        if f >= 1:
            return 1 + f
        return 30 + (-f - 100)   # CVP(k) -> 30+k

    def pack(st):
        sk, sp, f, T = st
        return sk | (sp << 2) | (fenc(f) << 7) | (T << 13)

    def cost_of(b, q, s):
        if s == -1:
            return Dv
        if s == -2:
            return c[b][q - 1]
        if s == -3:
            return c[b][q - 2]
        return c[b][s - 1]

    # initial options
    io = [((0, 0, 0, 0), 0, -2)]
    if n >= 2:
        io.append(((1, 0, 1, 0), 1, -1))
        for P in range(2, n + 1):
            io.append(((1, 0, 1, P), P - 1, -1))
        io.append(((0, 0, -101, 0), 1, -2))
    for p in range(2, n + 1):
        io.append(((2, p, 0, p), p - 1, p))

    lb0 = min(D, min(c[0]))
    lb1 = min(D, min(c[1]))
    lbslot = lb0 + lb1

    CR = n + 1  # credit cap (exclusive bound n)

    def filt_moves(mv):
        # remove dominated duplicates: same (nstate, show) keep Pareto (demand, consume)
        best = {}
        for ns, d, k, sh in mv:
            key = (ns, sh)
            lst = best.setdefault(key, [])
            dominated = False
            keep = []
            for (d2, k2) in lst:
                if d2 <= d and k2 <= k:
                    dominated = True
                    keep.append((d2, k2))
                elif not (d <= d2 and k <= k2):
                    keep.append((d2, k2))
            if not dominated:
                keep.append((d, k))
            best[key] = keep
        out = []
        for (ns, sh), lst in best.items():
            for d, k in lst:
                out.append((ns, d, k, sh))
        return out

    def run(beam):
        # returns best final cost; if beam is not None, restrict layer size (gives UB)
        dp = {}
        for s0, d0, v0 in io:
            for s1, d1, v1 in io:
                cr = 1 - d0 - d1
                if cr < 0:
                    continue
                key = (pack(s0) << 24) | (pack(s1) << 6) | cr
                v = cost_of(0, 1, v0) + cost_of(1, 1, v1)
                if v < dp.get(key, INF):
                    dp[key] = v

        UB = INF
        if beam is None:
            UB = run(4000)  # beam pass for upper bound

        M0 = 1 << 24
        M1 = 1 << 6
        for t in range(1, n):
            q = t + 1
            rem = (n - q + 1) * lbslot   # admissible LB for slots q..n (state covers 1..t)
            rem2 = (n - q) * lbslot      # admissible LB for slots q+1..n (after move cost added)
            mvcache = {}
            # ---- half step 1: bank0 ----
            inter = {}
            for key, v in dp.items():
                if v + rem > UB:
                    continue
                cr = key & 63
                p1 = (key >> 6) & 0x3FFFF
                p0 = key >> 24
                mv = mvcache.get(p0)
                if mv is None:
                    st = ((p0 & 3), (p0 >> 2) & 31, 0, (p0 >> 13) & 31)
                    fe = (p0 >> 7) & 63
                    f = 0 if fe == 0 else (-1 if fe == 1 else (fe - 1 if fe < 30 else -100 - (fe - 30)))
                    st = (st[0], st[1], f, st[3])
                    mv = [(pack(ns), d, k, cost_of(0, q, sh)) for ns, d, k, sh in filt_moves(_moves(st, t, n))]
                    mvcache[p0] = mv
                base = v
                for np0, d, k, cst in mv:
                    ncr = cr + 1 - k - d   # +1 for this round's potential idle credit
                    if ncr < 0:
                        continue
                    nv = base + cst
                    ikey = (np0 << 26) | (p1 << 8) | (ncr << 1) | k
                    if nv < inter.get(ikey, INF):
                        inter[ikey] = nv
            # ---- half step 2: bank1 ----
            mvcache1 = {}
            ndp = {}
            for ikey, v in inter.items():
                k0 = ikey & 1
                cr = (ikey >> 1) & 127
                p1 = (ikey >> 8) & 0x3FFFF
                np0 = ikey >> 26
                mv = mvcache1.get(p1)
                if mv is None:
                    st = ((p1 & 3), (p1 >> 2) & 31, 0, (p1 >> 13) & 31)
                    fe = (p1 >> 7) & 63
                    f = 0 if fe == 0 else (-1 if fe == 1 else (fe - 1 if fe < 30 else -100 - (fe - 30)))
                    st = (st[0], st[1], f, st[3])
                    mv = [(pack(ns), d, k, cost_of(1, q, sh)) for ns, d, k, sh in filt_moves(_moves(st, t, n))]
                    mvcache1[p1] = mv
                for np1, d, k, cst in mv:
                    if k0 and k:
                        continue
                    ncr = cr - k - d
                    if ncr < 0:
                        continue
                    if ncr >= CR:
                        ncr = CR - 1
                    nv = v + cst
                    if nv + rem2 > UB:
                        continue
                    nkey = (np0 << 24) | (np1 << 6) | ncr
                    if nv < ndp.get(nkey, INF):
                        ndp[nkey] = nv
            # ---- Pareto prune on credit per state pair ----
            groups = {}
            for key, v in ndp.items():
                cr = key & 63
                sp_ = key >> 6
                groups.setdefault(sp_, []).append((cr, v, key))
            dp = {}
            for sp_, lst in groups.items():
                lst.sort(key=lambda x: -x[0])  # credit descending
                bestv = INF
                for cr, v, key in lst:
                    if v < bestv:
                        bestv = v
                        dp[key] = v
            # ---- beam restriction ----
            if beam is not None and len(dp) > beam:
                items = sorted(dp.items(), key=lambda kv: kv[1])[:beam]
                dp = dict(items)

        ans = INF
        for key, v in dp.items():
            p1 = (key >> 6) & 0x3FFFF
            p0 = key >> 24
            if ((p0 >> 7) & 63) == 0 and ((p1 >> 7) & 63) == 0:
                if v < ans:
                    ans = v
        if UB < ans:
            ans = UB
        return ans

    return run(None)


def main() -> None:
    try:
        n = int(input())
        D = int(input())
        c = []
        for _ in range(2):
            line = input().split()
            c.append([int(x) for x in line[:n]] if line else [])
        result = solve(n, D, c)
        print(result)
    except (EOFError, ValueError):
        pass


if __name__ == "__main__":
    main()
