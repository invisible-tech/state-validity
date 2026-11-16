import sys
input = sys.stdin.readline

def solve(n: int, D: int, c: list) -> int:
    C = [[0] + list(c[0]), [0] + list(c[1])]  # 1-based
    INF = float('inf')
    # bank mode: (bk, bp, fs)
    #  bk 'I' pristine idle | 'J' idle w/ D-block at frontier | 'Gh',l drag home block c[l]
    #  'Gb',e drag of block brought from e (free D-trail to e) | 'T',e coasting D-trail till e
    #  'X' dead base (only while flight active)
    # fs: home slot of in-flight escorted block (0 = none). Flight burns 1 flex token/round.
    # Tokens: exact = needs this round's migration; flex = any unused round <= now (Hall/slack F).

    menu_cache = {}

    def brings(b, t, F, emin):
        cb = C[b]
        hi = min(n, t + F + 1)
        return [(cb[s], 0, s - t, ('Gb', s, 0)) for s in range(max(t + 1, emin + 1), hi + 1)]

    def base_menu(b, t, F, isj):
        cb = C[b]
        res = [(cb[t], 0, 0, ('Gh', t, 0))]        # show original / home drag
        if isj:
            res.append((D, 0, 1, ('J', 0, 0)))     # D-walk (flex)
        elif t >= 2:
            res.append((D, 1, 0, ('J', 0, 0)))     # standalone clean erase (exact)
        if t <= n - 1:
            res.append((D, 0, 1, ('X', 0, t)))     # launch flight from home t, D coverage
        res += brings(b, t, F, t)
        return res

    def actions(mode, b, t, F):
        Fc = min(F, n)  # menus depend on F only up to bring caps
        key = (mode, b, t, Fc)
        r = menu_cache.get(key)
        if r is not None:
            return r
        bk, bp, fs = mode
        cb = C[b]
        if fs:
            res = [(cb[fs], 0, 0, ('Gh', fs, 0)),  # land
                   (D, 0, 1, ('J', 0, 0))]         # abandon (flex)
            if t <= n - 1:
                res.append((D, 0, 1, ('X', 0, fs)))            # continue, D coverage
                res.append((cb[fs], 0, 1, ('Gh', fs, t)))      # land + relaunch (home t)
                res.append((D, 0, 2, ('X', 0, t)))             # abandon + relaunch (home t)
                if bk in ('Gh', 'Gb'):
                    res.append((cb[bp], 1, 1, (bk, bp, fs)))   # continue, drag coverage
            res += brings(b, t, F, t)              # bring eats in-flight block
        elif bk == 'I':
            res = base_menu(b, t, F, False)
        elif bk == 'J':
            res = base_menu(b, t, F, True)
        elif bk == 'Gh':
            res = [(cb[bp], 1, 0, mode)]
            if t <= n - 1:
                res.append((cb[bp], 1, 1, ('Gh', bp, t)))      # continue + launch flight
            for s in range(t + 1, min(n, t + F) + 1):          # final drag + trail purchase
                res.append((cb[bp], 1, s - t, ('T', s, 0)))
            res += base_menu(b, t, F, False)
        elif bk == 'Gb':
            e = bp
            if t <= e:
                res = [(cb[e], 1, 0, mode),
                       (D, 0, 0, (('T', e, 0) if t < e else ('J', 0, 0)))]
                for s in range(e + 1, min(n, t + F) + 1):
                    res.append((cb[e], 1, s - t, ('T', s, 0)))
                res += brings(b, t, F, e)
            else:
                res = [(cb[e], 1, 0, mode)]
                if t <= n - 1:
                    res.append((cb[e], 1, 1, ('Gb', e, t)))
                for s in range(t + 1, min(n, t + F) + 1):
                    res.append((cb[e], 1, s - t, ('T', s, 0)))
                res += base_menu(b, t, F, False)
        else:  # 'T'
            e = bp
            res = [(D, 0, 0, (('T', e, 0) if t < e else ('J', 0, 0)))]
            res += brings(b, t, F, e)
        menu_cache[key] = res
        return res

    lb_round = min(D, min(C[0][1:])) + min(D, min(C[1][1:]))
    I0 = ('I', 0, 0)

    def run(beam, ub):
        states = {(I0, I0, 0): 0}
        for t in range(1, n + 1):
            lb_rest = (n - t) * lb_round
            new = {}
            get = new.get
            for (m0, m1, F), cost in states.items():
                a0 = actions(m0, 0, t, F)
                a1 = actions(m1, 1, t, F)
                for (p0, x0, f0, nm0) in a0:
                    bc = cost + p0
                    if bc + lb_rest > ub:
                        continue
                    F0 = F + 1 - x0 - f0
                    for (p1, x1, f1, nm1) in a1:
                        if x0 and x1:
                            continue
                        F2 = F0 - x1 - f1
                        if F2 < 0:
                            continue
                        v = bc + p1
                        if v + lb_rest > ub:
                            continue
                        if F2 > n:
                            F2 = n
                        k = (nm0, nm1, F2)
                        if get(k, INF) > v:
                            new[k] = v
            # Pareto prune over F per mode-pair
            groups = {}
            for (m0, m1, F), cost in new.items():
                groups.setdefault((m0, m1), []).append((F, cost))
            states = {}
            for gm, lst in groups.items():
                lst.sort(key=lambda x: -x[0])
                best = INF
                for F, cost in lst:
                    if cost < best:
                        best = cost
                        states[(gm[0], gm[1], F)] = cost
            if beam and len(states) > beam:
                items = sorted(states.items(), key=lambda kv: kv[1])[:beam]
                states = dict(items)
        return min(states.values()) if states else INF

    ub = run(300, INF)          # beam pass -> valid achievable upper bound
    return run(None, ub)        # exact pass with pruning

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
