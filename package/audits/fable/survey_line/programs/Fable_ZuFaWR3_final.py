import sys
input = sys.stdin.readline

NEG = -1 << 60


def solve(n: int, P: list) -> int:
    """
    Time-reversed formulation: starting from the blueprint gap arrays, at each
    step i = 1..n we may apply one reverse-operation on one line
    ((x,y)->(0,x) or (x,y)->(y,0) on adjacent gaps), then score g1[i]+g2[i].

    Structure of optimal play: values ("movers") ride the scoring frontier over
    an interval of columns (using the fixed op-step of each covered column),
    with pre-positioning moves that are floating ops constrained by prefix
    (Hall) conditions.  DP over columns with per-line state:
      R    = None or (v, hrem): active ride with value v; hrem = home - i
             (>=1 home ahead, 0 home here, -1 home strictly passed)
      scar = number of upcoming destroyed columns (score 0 if uncovered)
      pend = None or (v, fresh): promised mover in transit (home < ride start)
    plus a global Hall balance B of free steps minus registered floating moves.
    """
    q1 = [P[0][0]] + [P[0][j] - P[0][j - 1] for j in range(1, n)]
    q2 = [P[1][0]] + [P[1][j] - P[1][j - 1] for j in range(1, n)]
    Q = [q1, q2]

    start = ((None, 0, None), (None, 0, None), 0)
    cur = {start: 0}
    for i in range(1, n + 1):
        nxt = {}

        def gen_opts(q, st):
            """yield (newstate, score, fixed_used, floats_registered)"""
            R, scar, pend = st
            out = []
            nscar = scar - 1 if scar > 0 else 0
            # consume pending mover: start a ride whose home is to the left
            if R is None and pend is not None:
                vp, fresh = pend
                fl = 0 if fresh else 1
                if i < n:
                    out.append((((vp, -1), nscar, None), vp, False, fl))
                out.append(((None, nscar, None), vp, False, fl))
            # base actions: (R', scar', score, fixed, floats, allowPromise, allowTransit)
            ractions = []
            if R is not None:
                v, hrem = R
                nh = hrem - 1 if hrem > -1 else -1
                ap = (hrem == -1)
                if i < n:
                    ractions.append(((v, nh), nscar, v, True, 0, ap, False))
                esc = hrem if hrem > 0 else 0
                ractions.append((None, (nscar if nscar > esc else esc), v,
                                 True, 0, ap, False))
            else:
                base = 0 if scar > 0 else q[i - 1]
                ractions.append((None, nscar, base, False, 0, True, True))
                for k in range(scar, n - i + 1):
                    v = q[i - 1 + k]
                    if k == 0:
                        if i < n:
                            ractions.append(((v, -1), nscar, v, False, 0,
                                             False, False))
                    else:
                        if i < n:
                            ractions.append(((v, k - 1), nscar, v, False, k,
                                             True, False))
                        ractions.append((None, (nscar if nscar > k else k), v,
                                         False, k, True, False))
            for (R2, sc2, scr, fx, rfl, allowP, allowT) in ractions:
                if pend is None:
                    out.append(((R2, sc2, None), scr, fx, rfl))
                    if allowP and scar == 0 and i < n:
                        pscr = 0 if (R is None and R2 is None) else scr
                        out.append(((R2, sc2, (q[i - 1], True)), pscr, fx,
                                    rfl + 1))
                else:
                    vp, fresh = pend
                    if allowT:
                        tscr = 0 if (R is None and R2 is None) else scr
                        fl = 0 if fresh else 1
                        out.append(((R2, sc2, (vp, False)), tscr, fx, rfl + fl))
            return out

        c1 = {}
        c2 = {}
        for (s1, s2, B), g in cur.items():
            if s1 not in c1:
                c1[s1] = gen_opts(Q[0], s1)
            if s2 not in c2:
                c2[s2] = gen_opts(Q[1], s2)
            for (n1, d1, f1, k1) in c1[s1]:
                gd1 = g + d1
                for (n2, d2, f2, k2) in c2[s2]:
                    if f1 and f2:
                        continue
                    nb = B + (0 if (f1 or f2) else 1) - k1 - k2
                    if nb < 0:
                        continue
                    if nb > n:
                        nb = n
                    key = (n1, n2, nb)
                    val = gd1 + d2
                    if nxt.get(key, NEG) < val:
                        nxt[key] = val
        cur = nxt
    return max(cur.values())


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    idx = 0
    n = int(data[idx]); idx += 1
    P = []
    for _ in range(2):
        row = [int(x) for x in data[idx:idx + n]]
        idx += n
        P.append(row)
    print(solve(n, P))


if __name__ == "__main__":
    main()
