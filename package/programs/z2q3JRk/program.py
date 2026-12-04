"""Swap Values On Tree.

We are given a tree with N vertices, vertex i holding value A[i] (A is a
permutation).  Using at most K swaps of values between two vertices we want to
maximise the largest sum of values on a simple path.

Model
-----
Fix a simple path P with L = |P| vertices.  A set S of L values can be placed
on P using exactly |S \\ P| swaps, hence S is feasible iff |S \\ P| <= K.
Maximising sum(S) over such sets is a partition-matroid problem, so the greedy
"scan the values in decreasing order, take a value if it already lies on P,
otherwise take it while the swap budget lasts" is optimal:

    F(P) = sum of the L largest elements of  P  union  (K largest values off P)
         = max_{0<=d<=min(K,L)}  (sum of L-d largest values on P)
                               + (sum of d largest values off P)

The answer is max over all simple paths P of F(P).  Because every value is
positive, extending a path never decreases F, so an optimal path joins two
leaves; also, if K >= (number of vertices of the longest path) the answer is
just the sum of the largest that many values.

Implementation
--------------
* Paths rooted at a vertex are enumerated with a DFS that keeps the current
  root->vertex path inside two Fenwick trees (counts / value sums indexed by the
  rank of the value).  Each path is evaluated in O(log N) using the closed form
  of the greedy above.  Enumerating every root is exact.
* For large inputs the number of DFS roots is bounded by a work budget, and
  additional strong candidate paths are produced with linear "maximum weight
  path" tree DPs (for several thresholds R the weights are the values that are
  not among the R largest ones) and evaluated exactly.
"""

import sys
from collections import deque


# ----------------------------------------------------------------- parsing --
def _is_tree(edges, n):
    if len(edges) != n - 1:
        return False
    par = list(range(n + 1))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for u, v in edges:
        if u == v or not (1 <= u <= n) or not (1 <= v <= n):
            return False
        ru, rv = find(u), find(v)
        if ru == rv:
            return False
        par[ru] = rv
    return True


def _parse(tokens):
    """N, M(=N-1), K, A[N], U[M], V[M]  (with a few tolerated variants)."""
    n = tokens[0]
    total = len(tokens)
    if total >= 3 and tokens[1] == n - 1 and total >= 3 + n + 2 * (n - 1):
        m, k, pos = tokens[1], tokens[2], 3
    else:
        m, k, pos = n - 1, (tokens[1] if total > 1 else 0), 2
    a = tokens[pos:pos + n]
    pos += n
    rest = tokens[pos:pos + 2 * m]
    if len(rest) < 2 * m:
        rest = rest + [1] * (2 * m - len(rest))
    edges = list(zip(rest[:m], rest[m:]))          # U block then V block
    if not _is_tree(edges, n):
        alt = [(rest[2 * i], rest[2 * i + 1]) for i in range(m)]
        if _is_tree(alt, n):
            edges = alt
    return n, k, a, edges


# ------------------------------------------------------------------- solve --
def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    tokens = [int(x) for x in data]
    n, k, a, edges = _parse(tokens)
    if n <= 0:
        print(0)
        return
    if k < 0:
        k = 0

    adj = [[] for _ in range(n)]
    for u, v in edges:
        u -= 1
        v -= 1
        if 0 <= u < n and 0 <= v < n and u != v:
            adj[u].append(v)
            adj[v].append(u)

    if n == 1:
        print(max(a) if k >= 1 else a[0])
        return

    # values sorted in decreasing order + their prefix sums
    desc = sorted(a, reverse=True)
    ps = [0] * (n + 1)
    for i, val in enumerate(desc):
        ps[i + 1] = ps[i] + val

    # ---- longest path (in vertices) -------------------------------------
    def bfs(src):
        dist = [-1] * n
        dist[src] = 0
        par = [-1] * n
        dq = deque([src])
        far = src
        while dq:
            v = dq.popleft()
            if dist[v] > dist[far]:
                far = v
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    par[w] = v
                    dq.append(w)
        return far, dist, par

    end_a, _, _ = bfs(0)
    end_b, dist_b, par_b = bfs(end_a)
    diam_vertices = dist_b[end_b] + 1

    if k >= diam_vertices:
        # every vertex of the longest path can receive one of the top values
        print(ps[diam_vertices])
        return

    # ---- ranks (rank 1 == largest value) --------------------------------
    order = sorted(range(n), key=lambda i: -a[i])
    rank = [0] * n
    for idx, v in enumerate(order):
        rank[v] = idx + 1

    best = 0

    # ---------------------------------------------------- exact evaluator --
    def eval_path(vertices):
        """F(P) for an explicit path given by its vertex list."""
        L = len(vertices)
        if L == 0:
            return 0
        on = bytearray(n + 2)
        vals = []
        for v in vertices:
            on[rank[v]] = 1
            vals.append(a[v])
        vals.sort(reverse=True)
        pref = [0] * (L + 1)
        for i, val in enumerate(vals):
            pref[i + 1] = pref[i] + val
        lim = k if k < L else L
        offpref = [0]
        r = 1
        while len(offpref) <= lim and r <= n:
            if not on[r]:
                offpref.append(offpref[-1] + desc[r - 1])
            r += 1
        res = 0
        for d in range(0, min(lim, len(offpref) - 1) + 1):
            cur = pref[L - d] + offpref[d]
            if cur > res:
                res = cur
        return res

    # rooted structure (root 0) used by the DP candidate generator
    parent = [-1] * n
    bfs_order = [0]
    seen = bytearray(n)
    seen[0] = 1
    qi = 0
    while qi < len(bfs_order):
        v = bfs_order[qi]
        qi += 1
        for w in adj[v]:
            if not seen[w]:
                seen[w] = 1
                parent[w] = v
                bfs_order.append(w)

    height = [1] * n                              # vertices on deepest chain
    for v in reversed(bfs_order):
        p = parent[v]
        if p >= 0 and height[v] + 1 > height[p]:
            height[p] = height[v] + 1

    def extend(path):
        """Extend a path at both ends (deepest continuation) - never worse."""
        if not path:
            return path
        used = set(path)
        for side in (0, 1):
            cur = path[0] if side == 0 else path[-1]
            add = []
            while True:
                nxt, bh = -1, -1
                for w in adj[cur]:
                    if w not in used and height[w] > bh:
                        bh, nxt = height[w], w
                if nxt < 0:
                    break
                used.add(nxt)
                add.append(nxt)
                cur = nxt
            if side == 0:
                path = add[::-1] + path
            else:
                path = path + add
        return path

    def best_weight_path(w):
        """Maximum weight (w >= 0) path; returns its vertex list."""
        down = [0] * n
        bestval = -1
        bv = -1
        bc = (-1, -1)
        for v in reversed(bfs_order):
            b1 = b2 = 0
            c1 = c2 = -1
            pv = parent[v]
            for u in adj[v]:
                if u != pv:
                    d = down[u]
                    if d > b1:
                        b2, c2 = b1, c1
                        b1, c1 = d, u
                    elif d > b2:
                        b2, c2 = d, u
            down[v] = w[v] + b1
            tot = w[v] + b1 + b2
            if tot > bestval:
                bestval, bv, bc = tot, v, (c1, c2)
        if bv < 0:
            return []
        left = []
        cur = bc[0]
        while cur >= 0:
            left.append(cur)
            nxt, bd = -1, -1
            for u in adj[cur]:
                if u != parent[cur] and down[u] > bd:
                    bd, nxt = down[u], u
            cur = nxt if bd > 0 else -1
        right = []
        cur = bc[1]
        while cur >= 0:
            right.append(cur)
            nxt, bd = -1, -1
            for u in adj[cur]:
                if u != parent[cur] and down[u] > bd:
                    bd, nxt = down[u], u
            cur = nxt if bd > 0 else -1
        return left[::-1] + [bv] + right

    # ------------------------------------------- candidate paths (linear) --
    # the diameter path
    dpath = []
    cur = end_b
    while cur >= 0:
        dpath.append(cur)
        cur = par_b[cur]
    cands = [dpath, extend(best_weight_path(a))]

    rset = set()
    dp_budget = 500000
    n_thr = max(4, min(160, dp_budget // max(1, n)))
    limit = min(n, diam_vertices + k)
    for i in range(n_thr + 1):
        rset.add(min(limit, i * limit // max(1, n_thr)))
        rset.add(min(limit, k + i))
        rset.add(min(limit, i))
    for R in sorted(rset):
        if R <= 0:
            continue
        w = list(a)
        for v in order[:R]:
            w[v] = 0
        cands.append(extend(best_weight_path(w)))

    for p in cands:
        if p:
            cur = eval_path(p)
            if cur > best:
                best = cur

    # ------------------------------------------------- DFS over the roots --
    size = n + 1
    cnt = [0] * size
    sm = [0] * size
    LOG = 0
    while (1 << (LOG + 1)) <= n:
        LOG += 1
    HIGH = 1 << LOG

    budget = 300000
    max_roots = max(2, budget // max(1, n))
    if max_roots >= n:
        roots = list(range(n))
    else:
        cand = [end_a, end_b]
        cand.extend(sorted(range(n), key=lambda v: -a[v])[:max_roots])
        leaves = [v for v in range(n) if len(adj[v]) == 1]
        if leaves:
            step = max(1, len(leaves) // max_roots)
            cand.extend(leaves[::step])
        cand.extend(range(0, n, max(1, n // max_roots)))
        roots, used = [], set()
        for v in cand:
            if v not in used:
                used.add(v)
                roots.append(v)
            if len(roots) >= max_roots:
                break

    kk = k
    for root in roots:
        stack = [(root, -1, False)]
        path_len = 0
        path_sum = 0
        while stack:
            v, par, leaving = stack.pop()
            r = rank[v]
            val = a[v]
            if leaving:
                i = r
                while i < size:
                    cnt[i] -= 1
                    sm[i] -= val
                    i += i & (-i)
                path_len -= 1
                path_sum -= val
                continue
            i = r
            while i < size:
                cnt[i] += 1
                sm[i] += val
                i += i & (-i)
            path_len += 1
            path_sum += val

            # only paths ending in a leaf have to be evaluated: extending a
            # path never decreases F, and every extension is enumerated too
            if len(adj[v]) > 1 or v == root and adj[v]:
                stack.append((v, par, True))
                for w2 in adj[v]:
                    if w2 != par:
                        stack.append((w2, v, False))
                continue

            # ---- evaluate the current root->v path in O(log N) ----------
            L = path_len
            c = 0
            i = L
            while i > 0:
                c += cnt[i]
                i -= i & (-i)
            if L - c <= kk:
                cur = ps[L]                     # the L largest values fit
            elif kk == 0:
                cur = path_sum
            else:
                # r0 : rank of the kk-th value that is not on the path
                pos_ = 0
                rem = kk
                step = HIGH
                while step:
                    nxt = pos_ + step
                    if nxt <= n:
                        zeros = step - cnt[nxt]
                        if zeros < rem:
                            rem -= zeros
                            pos_ = nxt
                    step >>= 1
                r0 = pos_ + 1
                s_big = 0
                i = r0
                while i > 0:
                    s_big += sm[i]
                    i -= i & (-i)
                # sum of the kk smallest values on the path
                rem = L - kk + 1
                pos_ = 0
                step = HIGH
                while step:
                    nxt = pos_ + step
                    if nxt <= n:
                        c2 = cnt[nxt]
                        if c2 < rem:
                            rem -= c2
                            pos_ = nxt
                    step >>= 1
                s_pref = 0
                i = pos_
                while i > 0:
                    s_pref += sm[i]
                    i -= i & (-i)
                cur = ps[r0] + path_sum - s_big - (path_sum - s_pref)
            if cur > best:
                best = cur
            # -------------------------------------------------------------

            stack.append((v, par, True))
            for w2 in adj[v]:
                if w2 != par:
                    stack.append((w2, v, False))

    print(best)


if __name__ == "__main__":
    main()
