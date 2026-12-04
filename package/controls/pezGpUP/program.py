import sys

input = sys.stdin.readline


def _line_moves(L, k, q, kk):
    """Options for one line at scan position k (1-based); kk = k-1.

    Per-line state L = (active, tails, Q):
      active: None | ('U', unpaidLen) | ('D', restPos)  -- current synced ride
      tails : tuple of unpaid run lengths (ended rides whose token still
              descends behind the sweep toward a not-yet-chosen rest)
      Q     : tuple of committed rest positions (decreasing) reserved for
              future rides (token will travel back up after its ride ends)
    Returns list of (scoreAdd, syncOpUsed, flexOpsReleasedNow, newL, minFutureOps).
    """
    active, tails, Q = L
    base = len(tails)  # every live tail token moves down into position k
    qk = q[k - 1]
    out = []

    def emit(add, sync, rel, nL):
        nA, nT, nQ = nL
        need = len(nT)
        for f in nQ:
            need += f - kk
        out.append((add, sync, rel, nL, need))

    if active is None:
        if not tails and not Q:
            emit(qk, False, base, L)                       # plain untouched token
        if tails or Q or qk == 0:
            emit(0, False, base, L)                        # hole (covered / q==0)
        if tails:
            emit(tails[0] * qk, False, base, (None, tails[1:], Q))   # oldest tail rests here
        else:
            emit(0, False, base, (None, tails, Q + (k,)))            # reserve rest at hole
        if Q:
            f = Q[0]; Q2 = Q[1:]
            fv = q[f - 1]
            if k >= 2:
                emit(fv, True, base, (('D', f), tails, Q2))               # start ride (rest=f), continue
                emit(fv, True, base, (('D', f), tails, Q2 + (k,)))        # + reserve rest at k
            emit(fv, False, base + (f - k), (None, tails, Q2))            # start & end here
            emit(fv, False, base + (f - k), (None, tails, Q2 + (k,)))
        else:
            if k >= 2:
                emit(0, True, base, (('U', 1), tails, Q))                 # start unmatched ride
            emit(0, False, base, (None, tails + (1,), Q))                 # start & end -> tail
            if tails:
                if k >= 2:
                    emit(tails[0] * qk, True, base, (('U', 1), tails[1:], Q))
                emit(tails[0] * qk, False, base, (None, tails[1:] + (1,), Q))
            else:
                if k >= 2:
                    emit(qk, True, base, (('D', k), tails, Q))            # start, rest here, continue
                emit(qk, False, base, (None, tails, Q))                   # trivial ride
    elif active[0] == 'U':
        ln = active[1] + 1
        if k >= 2:
            emit(0, True, base, (('U', ln), tails, Q))                    # continue (unpaid)
        emit(0, False, base, (None, tails + (ln,), Q))                    # end -> tail
        if tails:
            if k >= 2:
                emit(tails[0] * qk, True, base, (('U', ln), tails[1:], Q))
            emit(tails[0] * qk, False, base, (None, tails[1:] + (ln,), Q))
        else:
            if k >= 2:
                emit(qk * ln, True, base, (('D', k), tails, Q))           # rest here: pay run
            emit(qk * ln, False, base, (None, tails, Q))                  # end with rest here
    else:  # DET ride with known rest r
        r = active[1]
        m = q[r - 1]
        if k >= 2:
            emit(m, True, base, (active, tails, Q))                       # continue (sync op)
            emit(m, True, base, (active, tails, Q + (k,)))                # + reserve rest at k
        emit(m, False, base + (r - k), (None, tails, Q))                  # end: release return ops
        emit(m, False, base + (r - k), (None, tails, Q + (k,)))
    return out


def _unpaid(L):
    a, t, _ = L
    s = sum(t)
    if a and a[0] == 'U':
        s += a[1]
    return s


def _run(n, qs, beam=None, lb=-1):
    I = (None, (), ())
    states = {(I, I, 0): 0}
    mq1 = max(qs[0]) if qs[0] else 0
    mq2 = max(qs[1]) if qs[1] else 0
    for k in range(n, 0, -1):
        ns = {}
        memo = [{}, {}]
        get = ns.get
        kk = k - 1
        for (L1, L2, pend), sc in states.items():
            o1 = memo[0].get(L1)
            if o1 is None:
                o1 = memo[0].setdefault(L1, _line_moves(L1, k, qs[0], kk))
            o2 = memo[1].get(L2)
            if o2 is None:
                o2 = memo[1].setdefault(L2, _line_moves(L2, k, qs[1], kk))
            for a1, sy1, re1, nL1, nd1 in o1:
                for a2, sy2, re2, nL2, nd2 in o2:
                    if sy1 and sy2:
                        continue
                    p = pend + re1 + re2
                    if not (sy1 or sy2) and p:
                        p -= 1               # one flexible op served this round
                    if p + nd1 + nd2 > kk:
                        continue             # cannot fit remaining ops in remaining rounds
                    key = (nL1, nL2, p)
                    v = sc + a1 + a2
                    if get(key, -1) < v:
                        ns[key] = v
        # Pareto prune over pending per mode pair (+ optional potential prune)
        groups = {}
        for (L1, L2, p), v in ns.items():
            groups.setdefault((L1, L2), []).append((p, v))
        states = {}
        for (L1, L2), lst in groups.items():
            if lb >= 0:
                pot0 = kk * (mq1 + mq2) + _unpaid(L1) * mq1 + _unpaid(L2) * mq2
            lst.sort()
            best = -1
            for p, v in lst:
                if v > best:
                    best = v
                    if lb >= 0 and v + pot0 < lb:
                        continue
                    states[(L1, L2, p)] = v
        if beam is not None and len(states) > beam:
            states = dict(sorted(states.items(), key=lambda kv: -kv[1])[:beam])
    best = -1
    I = (None, (), ())
    for (L1, L2, p), v in states.items():
        if p == 0 and L1 == I and L2 == I:
            if v > best:
                best = v
    return best


def solve(n: int, P: list) -> int:
    qs = []
    for b in range(2):
        row = P[b]
        q = [row[0]] + [row[i] - row[i - 1] for i in range(1, n)]
        qs.append(q)
    lb = _run(n, qs, beam=1200)          # fast beam pass -> lower bound
    return _run(n, qs, beam=None, lb=lb)  # exact pass with pruning


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    P = []
    for _ in range(2):
        P.append([int(next(it)) for _ in range(n)])
    print(solve(n, P))


if __name__ == "__main__":
    main()
