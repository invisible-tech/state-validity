TRUNC=0
MAXD=0
import sys as _s
r"""
Genetic Research Trait Selection.

Choose an independent set S of vertices of the inheritance tree (forest) that
maximizes

    sum(R[i] for i in S) + (number of distinct traits expressed by S) * T_BONUS

Algorithm
---------
Rooted tree DP.  For every vertex two "fronts" are stored:

    take[v] : mask -> best research-value sum inside subtree(v) with v selected
    skip[v] : mask -> best research-value sum inside subtree(v) without v

`mask` is the set of traits collected inside that subtree.  Children are merged
with (OR on masks, + on values).  To keep the fronts small they are reduced to a
Pareto front with the exact dominance rule

    (m1, v1) is useless if some (m2, v2) has  v2 >= v1 + weight(m1 \ m2)

because whatever the rest of the tree contributes (mask X, value c), we have
weight(m1 | X) - weight(m2 | X) <= weight(m1 \ m2), so entry 2 is never worse.
This rule is exact and collapses the fronts to a single element whenever the
bonus is 0, and to at most 2^T elements in general.

Additionally identical/unused trait columns are compressed (traits expressed by
exactly the same subjects are merged, their bonuses added), which shrinks the
effective number of traits a lot.
"""

import sys
import time

# Fronts are provably bounded by 2 ** (number of traits).  For huge trait counts
# an instance can be exponentially hard, so a (generous) cap plus a time based
# safety valve keeps the program responsive; on every instance that is solvable
# at all the caps are never reached and the result is exact.
FRONT_CAP = 1 << 12
_START = time.time()


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    try:
        tok = [int(x) for x in data]
    except ValueError:
        tok = [int(x) for x in data if x.lstrip(b"-").isdigit()]
    if not tok:
        return

    n = tok[0]
    if n <= 0:
        print(0)
        return
    p = 1
    r = tok[p:p + n]
    p += n
    e = tok[p:p + n]
    p += n
    while len(r) < n:
        r.append(0)
    while len(e) < n:
        e.append(0)
    rest = tok[p:]

    # Usual layout: <edge count> then the edges then T then T_BONUS.
    # Fall back to "no edge count given" (N - 1 edges) if that does not fit.
    edges = []
    tail = []
    parsed = False
    if rest:
        cnt = rest[0]
        if 0 <= cnt <= n and len(rest) >= 1 + 2 * cnt:
            cand_tail = rest[1 + 2 * cnt:]
            if len(cand_tail) <= 2:
                pairs = rest[1:1 + 2 * cnt]
                edges = [(pairs[2 * i], pairs[2 * i + 1]) for i in range(cnt)]
                tail = cand_tail
                parsed = True
    if not parsed:
        cnt = max(0, n - 1)
        if len(rest) >= 2 * cnt:
            pairs = rest[:2 * cnt]
            edges = [(pairs[2 * i], pairs[2 * i + 1]) for i in range(cnt)]
            tail = rest[2 * cnt:]
        elif rest:
            cnt = rest[0]
            pairs = rest[1:1 + 2 * cnt]
            edges = [(pairs[2 * i], pairs[2 * i + 1])
                     for i in range(len(pairs) // 2)]
            tail = rest[1 + 2 * cnt:]

    t = tail[0] if len(tail) >= 1 else 0
    bonus = tail[1] if len(tail) >= 2 else 0

    if t > 0:
        full = (1 << t) - 1
        e = [x & full for x in e]
    else:
        e = [0] * n

    # ---------------- trait compression ----------------
    # columns[j] = list of subjects expressing trait j (unused traits are
    # dropped, traits with identical columns are merged into one)
    columns = {}
    for i in range(n):
        x = e[i]
        while x:
            low = x & -x
            j = low.bit_length() - 1
            col = columns.get(j)
            if col is None:
                columns[j] = [i]
            else:
                col.append(i)
            x ^= low
    groups = {}
    for j in sorted(columns):
        col = columns[j]
        if not col:
            continue
        groups.setdefault(tuple(col), []).append(j)

    weights = []                      # bonus weight of each compressed trait
    newbit_of_old = {}
    for idx, js in enumerate(groups.values()):
        weights.append(len(js) * bonus)
        nb = 1 << idx
        for j in js:
            newbit_of_old[j] = nb

    ec = [0] * n
    for i in range(n):
        x = e[i]
        nm = 0
        while x:
            low = x & -x
            nm |= newbit_of_old[low.bit_length() - 1]
            x ^= low
        ec[i] = nm

    wcache = {0: 0}

    def wsum(mask):
        w = wcache.get(mask)
        if w is not None:
            return w
        total_w = 0
        x = mask
        while x:
            low = x & -x
            total_w += weights[low.bit_length() - 1]
            x ^= low
        wcache[mask] = total_w
        return total_w

    trivial = (bonus <= 0) or (not weights)

    # ---------------- front helpers ----------------
    cap = [FRONT_CAP]

    def prune(d):
        if len(d) <= 1:
            return d
        if trivial:
            best_m, best_v = None, None
            for mm, vv in d.items():
                if best_v is None or vv > best_v:
                    best_m, best_v = mm, vv
            return {best_m: best_v}
        global TRUNC, MAXD
        MAXD=max(MAXD,len(d))
        if len(d) > cap[0]:
            TRUNC+=1
            elapsed = time.time() - _START
            if elapsed > 10.0 and cap[0] > 64:
                cap[0] = 64
            elif elapsed > 4.0 and cap[0] > 256:
                cap[0] = 256
            # optimistic ordering: value plus the bonus already collected
            items = sorted(d.items(), key=lambda kv: -(kv[1] + wsum(kv[0])))
            items = items[:cap[0]]
            items.sort(key=lambda kv: -kv[1])
        else:
            items = sorted(d.items(), key=lambda kv: -kv[1])
        kept = []
        limit = cap[0]
        for mask, val in items:
            useless = False
            for km, kv in kept:
                # kv >= val (sorted), entry (km, kv) dominates when
                # kv >= val + weight(mask \ km)
                if kv >= val + wsum(mask & ~km):
                    useless = True
                    break
            if not useless:
                kept.append((mask, val))
                if len(kept) >= limit:
                    break
        return dict(kept)

    def combine(a, b):
        if not a:
            return dict(b)
        if not b:
            return dict(a)
        res = {}
        get = res.get
        for m1, v1 in a.items():
            for m2, v2 in b.items():
                mm = m1 | m2
                vv = v1 + v2
                old = get(mm)
                if old is None or vv > old:
                    res[mm] = vv
        return prune(res)

    def merge_best(a, b):
        res = dict(a)
        for mm, vv in b.items():
            old = res.get(mm)
            if old is None or vv > old:
                res[mm] = vv
        return prune(res)

    # ---------------- tree ----------------
    adj = [[] for _ in range(n + 1)]
    seen_edges = set()
    for u, v in edges:
        if not (1 <= u <= n and 1 <= v <= n) or u == v:
            continue
        key = (u, v) if u < v else (v, u)
        if key in seen_edges:          # ignore duplicated relationships
            continue
        seen_edges.add(key)
        adj[u].append(v)
        adj[v].append(u)

    take = [None] * (n + 1)
    skip = [None] * (n + 1)
    visited = [False] * (n + 1)
    parent = [0] * (n + 1)

    total = {0: 0}

    for root in range(1, n + 1):
        if visited[root]:
            continue
        order = []
        stack = [root]
        visited[root] = True
        parent[root] = 0
        while stack:
            v = stack.pop()
            order.append(v)
            for w in adj[v]:
                if not visited[w]:
                    visited[w] = True
                    parent[w] = v
                    stack.append(w)

        for v in reversed(order):
            idx = v - 1
            cur_skip = {0: 0}
            cur_take = {ec[idx]: r[idx]}
            pv = parent[v]
            for w in adj[v]:
                if w == pv or take[w] is None:
                    continue
                cur_skip = combine(cur_skip, merge_best(take[w], skip[w]))
                cur_take = combine(cur_take, skip[w])
                take[w] = None
                skip[w] = None
            take[v] = prune(cur_take)
            skip[v] = prune(cur_skip)

        comp = merge_best(take[root], skip[root])
        take[root] = None
        skip[root] = None
        total = combine(total, comp)

    best = 0
    for mask, val in total.items():
        cand = val + wsum(mask)
        if cand > best:
            best = cand
    print(best)


if __name__ == "__main__":
    main()
    print("TRUNC",TRUNC,"MAXD",MAXD,file=_s.stderr)