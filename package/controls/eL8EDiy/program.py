"""The Mysterious Land.

We are given an array ``a`` of ``n`` powers and a multiset ``b`` of ``m`` group
sizes (sum(b) == n).  The array has to be split into ``m`` consecutive blocks
whose lengths are exactly the numbers of ``b`` in *any* order we like.

The "magic value" of a block is the k-th smallest element of that block, where
``k`` is the number of distinct values inside the block.  We have to maximise
the sum of the magic values of all blocks.

Solution outline
----------------
*  Every prefix that can be covered by a sub-multiset of ``b`` corresponds to a
   subset sum of ``b``; those sums are found with a bitset (Python big int).
*  For every distinct length ``L`` of ``b`` we pre-compute the magic value of
   the window ``a[s : s+L]`` for every reachable start ``s``.  Two techniques
   are used, whichever is cheaper for the given data:
      - direct evaluation with C level ``set``/``sorted`` calls,
      - a sliding window over a Fenwick tree (order statistic tree), which
        yields the number of distinct values and the k-th smallest value in
        O(log n) per step (the "merge sort tree" part of the task).
*  Finally a DP over the multiset of already used lengths (mixed radix
   encoding, so equal lengths are not counted twice) maximises the total.
   The position inside ``a`` is implied by the sum of the used lengths.
"""

import sys


def _window_values_direct(a, L, starts, n, out):
    """Magic values computed window by window (C level set / sort)."""
    for s in starts:
        seg = a[s:s + L]
        k = len(set(seg))
        if k == 1:
            out[s] = seg[0]
        elif k == L:
            out[s] = max(seg)
        else:
            out[s] = sorted(seg)[k - 1]


def _window_values_sliding(a, ranks, vals, V, L, starts, n, out):
    """Magic values via a sliding window over a Fenwick tree."""
    tree = [0] * (V + 1)
    cnt = [0] * (V + 2)
    distinct = 0
    LOGBIT = 1
    while LOGBIT * 2 <= V:
        LOGBIT *= 2

    cur_l = 0
    cur_r = 0  # current window is [cur_l, cur_r)
    for s in starts:
        e = s + L
        while cur_r < e:                      # extend to the right
            r = ranks[cur_r]
            if cnt[r] == 0:
                distinct += 1
            cnt[r] += 1
            i = r
            while i <= V:
                tree[i] += 1
                i += i & (-i)
            cur_r += 1
        while cur_l < s:                      # shrink from the left
            r = ranks[cur_l]
            cnt[r] -= 1
            if cnt[r] == 0:
                distinct -= 1
            i = r
            while i <= V:
                tree[i] -= 1
                i += i & (-i)
            cur_l += 1
        # k-th smallest with k = number of distinct values
        k = distinct
        idx = 0
        bit = LOGBIT
        while bit:
            t = idx + bit
            if t <= V and tree[t] < k:
                idx = t
                k -= tree[t]
            bit >>= 1
        out[s] = vals[idx]


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    x0 = int(data[0])
    x1 = int(data[1])
    n, m = x0, x1
    a = [int(v) for v in data[2:2 + n]]
    b = [int(v) for v in data[2 + n:2 + n + m]]
    if sum(b) != n and len(data) >= 2 + x1 + x0:
        # tolerate the reversed header order "m n" if that is consistent
        n2, m2 = x1, x0
        a2 = [int(v) for v in data[2:2 + n2]]
        b2 = [int(v) for v in data[2 + n2:2 + n2 + m2]]
        if len(b2) == m2 and sum(b2) == n2:
            n, m, a, b = n2, m2, a2, b2
    b = [x for x in b if x > 0]
    if n <= 0 or not b:
        sys.stdout.write("0\n")
        return

    # ---- distinct lengths with multiplicities -------------------------------
    counts = {}
    for x in b:
        counts[x] = counts.get(x, 0) + 1
    Ls = sorted(counts)
    cntv = [counts[L] for L in Ls]
    d = len(Ls)

    # ---- reachable block boundaries (subset sums of b) ----------------------
    mask = 1
    for i in range(d):
        L = Ls[i]
        c = cntv[i]
        step = 1
        while c > 0:                     # binary splitting of the multiplicity
            t = step if step < c else c
            mask |= mask << (L * t)
            c -= t
            step <<= 1
    bits = bin(mask)[2:][::-1]
    achievable = [i for i, ch in enumerate(bits) if ch == '1' and i <= n]

    # ---- value compression (needed by the Fenwick variant) -----------------
    need_ranks = False
    for L in Ls:
        starts = [s for s in achievable if s + L <= n]
        if starts and len(starts) * L > 15 * (starts[-1] - starts[0] + L) + 200000:
            need_ranks = True
            break
    if need_ranks:
        vals = sorted(set(a))
        rank_of = {v: i + 1 for i, v in enumerate(vals)}
        ranks = [rank_of[x] for x in a]
        V = len(vals)
    else:
        vals = ranks = None
        V = 0

    # ---- magic value of every needed window --------------------------------
    ftab = []
    for L in Ls:
        starts = [s for s in achievable if s + L <= n]
        out = [None] * (n + 1)
        if starts:
            span = starts[-1] - starts[0] + L
            if len(starts) * L <= 15 * span + 200000:
                _window_values_direct(a, L, starts, n, out)
            else:
                _window_values_sliding(a, ranks, vals, V, L, starts, n, out)
        ftab.append(out)

    # ---- DP over the multiset of used lengths ------------------------------
    strides = [0] * d
    S = 1
    overflow = False
    for i in range(d - 1, -1, -1):
        strides[i] = S
        S *= (cntv[i] + 1)
        if S > 3000000:
            overflow = True
    m = len(b)

    NEG = -1 << 60
    if not overflow:
        dp = [NEG] * S
        dp[0] = 0
        digits = [0] * d
        pos = 0
        rng = range(d)
        for idx in range(S):
            v = dp[idx]
            if v != NEG:
                for i in rng:
                    if digits[i] < cntv[i]:
                        w = ftab[i][pos]
                        if w is not None:
                            nv = v + w
                            ni = idx + strides[i]
                            if dp[ni] < nv:
                                dp[ni] = nv
            # odometer step: enumeration order == increasing encoded index
            i = d - 1
            while i >= 0:
                if digits[i] < cntv[i]:
                    digits[i] += 1
                    pos += Ls[i]
                    break
                pos -= digits[i] * Ls[i]
                digits[i] = 0
                i -= 1
        ans = dp[S - 1]
    else:
        # The exact state space is far too large; fall back to a layered beam
        # search which keeps only the most promising states of every layer.
        W = 10                                    # states kept per position
        LIMIT = max(200, min(100000, 12000000 // max(1, m * d)))
        rng = range(d)
        cur = {(0,) * d: (0, 0)}                  # state -> (value, position)
        for _ in range(m):
            if len(cur) > LIMIT:                  # prune before expanding
                by_pos = {}
                for st, (v, pos) in cur.items():
                    lst = by_pos.get(pos)
                    if lst is None:
                        by_pos[pos] = [(v, st)]
                    else:
                        lst.append((v, st))
                kept = []
                for pos, lst in by_pos.items():
                    if len(lst) > W:
                        lst.sort(key=lambda t: -t[0])
                        del lst[W:]
                    for v, st in lst:
                        kept.append((v, st, pos))
                if len(kept) > LIMIT:
                    kept.sort(key=lambda t: -t[0])
                    del kept[LIMIT:]
                cur = {st: (v, pos) for v, st, pos in kept}
            nxt = {}
            for st, (v, pos) in cur.items():
                for i in rng:
                    if st[i] < cntv[i]:
                        w = ftab[i][pos]
                        if w is not None:
                            ns = st[:i] + (st[i] + 1,) + st[i + 1:]
                            nv = v + w
                            old = nxt.get(ns)
                            if old is None or old[0] < nv:
                                nxt[ns] = (nv, pos + Ls[i])
            if not nxt:
                cur = {}
                break
            cur = nxt
        full = tuple(cntv)
        ans = cur[full][0] if full in cur else NEG

    if ans == NEG:
        ans = 0
    sys.stdout.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
