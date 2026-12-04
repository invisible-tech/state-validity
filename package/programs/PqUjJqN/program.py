"""The Mysterious Land.

Split the array a (length n) into m contiguous blocks whose lengths form a
permutation of the array b.  The "magic value" of a block is the k-th smallest
element of that block, where k is the number of distinct elements inside it.
Maximise the sum of magic values over all blocks.

Approach
--------
*  For every distinct block length L that occurs in b, the magic value of every
   window of length L is pre-computed in O(n log n) with a Fenwick tree
   (sliding window + "k-th smallest" descend, k = number of distinct values in
   the window).
*  Afterwards the ordering of b is optimised with a DP whose state is the
   multiset of block lengths already used (the current position in a is implied
   by that multiset).  The states are enumerated as a mixed radix counter, so
   the DP is a single forward sweep over an array.
*  For inputs whose state space is too large to be explored exhaustively a
   beam search / a small set of candidate orderings is used instead so that the
   program always terminates quickly.
"""

import random
import sys
import time


# ----------------------------------------------------------------------------
# magic value of every window of a fixed length
# ----------------------------------------------------------------------------
def _windows_naive(a, L):
    n = len(a)
    out = [0] * (n - L + 1)
    for i in range(n - L + 1):
        w = a[i:i + L]
        out[i] = sorted(w)[len(set(w)) - 1]
    return out


def _windows_fenwick(ranks, vals, V, L, n):
    if L == 1:
        return [vals[r] for r in ranks]
    if L <= 8:
        return _windows_naive([vals[r] for r in ranks], L)

    tree = [0] * (V + 1)
    cnt = [0] * V
    distinct = 0
    out = [0] * (n - L + 1)
    high = 1
    while (high << 1) <= V:
        high <<= 1

    for i in range(n):
        r = ranks[i]
        if cnt[r] == 0:
            distinct += 1
        cnt[r] += 1
        x = r + 1
        while x <= V:
            tree[x] += 1
            x += x & (-x)

        j = i - L + 1
        if j >= 0:
            pos = 0
            rem = distinct
            pw = high
            while pw:
                npos = pos + pw
                if npos <= V:
                    t = tree[npos]
                    if t < rem:
                        pos = npos
                        rem -= t
                pw >>= 1
            out[j] = vals[pos]

            r2 = ranks[j]
            cnt[r2] -= 1
            if cnt[r2] == 0:
                distinct -= 1
            x = r2 + 1
            while x <= V:
                tree[x] -= 1
                x += x & (-x)
    return out


def _magic(block):
    if not block:
        return 0
    return sorted(block)[len(set(block)) - 1]


# ----------------------------------------------------------------------------
# exact DP over the multiset of already used block lengths
# ----------------------------------------------------------------------------
def _exact(n, lengths, counts, F):
    D = len(lengths)
    base = [0] * D
    S = 1
    for t in range(D):
        base[t] = S
        S *= counts[t] + 1

    NEG = float('-inf')
    dp = [NEG] * S
    dp[0] = 0

    digits = [0] * D
    pos = 0
    Fl = [F[L] for L in lengths]

    for code in range(S):
        cur = dp[code]
        if cur != NEG:
            for t in range(D):
                if digits[t] < counts[t]:
                    L = lengths[t]
                    npos = pos + L
                    if npos <= n:
                        v = cur + Fl[t][pos]
                        nc = code + base[t]
                        if v > dp[nc]:
                            dp[nc] = v
        # advance mixed radix counter
        t = 0
        while t < D:
            if digits[t] < counts[t]:
                digits[t] += 1
                pos += lengths[t]
                break
            pos -= lengths[t] * counts[t]
            digits[t] = 0
            t += 1
        else:
            break
    return dp[S - 1]


# ----------------------------------------------------------------------------
# beam search (used only when the exact search space is far too big)
# ----------------------------------------------------------------------------
def _beam(n, lengths, counts, F, beam):
    D = len(lengths)
    Fl = [F[L] for L in lengths]
    layers = [None] * (n + 1)
    layers[0] = {tuple([0] * D): 0}
    for pos in range(n):
        cur = layers[pos]
        layers[pos] = None
        if not cur:
            continue
        if len(cur) > beam:
            cur = dict(sorted(cur.items(), key=lambda kv: -kv[1])[:beam])
        for state, val in cur.items():
            for t in range(D):
                if state[t] < counts[t]:
                    npos = pos + lengths[t]
                    if npos > n:
                        continue
                    v = val + Fl[t][pos]
                    ns = state[:t] + (state[t] + 1,) + state[t + 1:]
                    nxt = layers[npos]
                    if nxt is None:
                        layers[npos] = {ns: v}
                    else:
                        old = nxt.get(ns)
                        if old is None or v > old:
                            nxt[ns] = v
    final = layers[n]
    full = tuple(counts)
    if final:
        if full in final:
            return final[full]
        return max(final.values())
    return 0


def _order_value(a, order):
    i = 0
    tot = 0
    for L in order:
        tot += _magic(a[i:i + L])
        i += L
    return tot


def _local_search(a, order, deadline):
    """Hill climbing with adjacent swaps (each swap only re-evaluates two
    blocks, so a full sweep costs O(n log n))."""
    order = list(order)
    k = len(order)
    starts = [0] * k
    s = 0
    for i, L in enumerate(order):
        starts[i] = s
        s += L
    vals = [_magic(a[starts[i]:starts[i] + order[i]]) for i in range(k)]
    total = sum(vals)
    improved = True
    while improved:
        improved = False
        for i in range(k - 1):
            L1 = order[i]
            L2 = order[i + 1]
            if L1 == L2:
                continue
            st = starts[i]
            nv1 = _magic(a[st:st + L2])
            nv2 = _magic(a[st + L2:st + L1 + L2])
            if nv1 + nv2 > vals[i] + vals[i + 1]:
                total += nv1 + nv2 - vals[i] - vals[i + 1]
                order[i] = L2
                order[i + 1] = L1
                vals[i] = nv1
                vals[i + 1] = nv2
                starts[i + 1] = st + L2
                improved = True
        if time.time() > deadline:
            break
    return total


def _cheap(a, b):
    """Heuristic used only for inputs whose exhaustive state space is far out
    of reach: hill climbing from several starting orders."""
    deadline = time.time() + 2.0
    best = _local_search(a, sorted(b, reverse=True), deadline)
    v = _local_search(a, sorted(b), deadline)
    if v > best:
        best = v
    rnd = random.Random(12345)
    order = list(b)
    stale = 0
    while stale < 60 and time.time() < deadline:
        rnd.shuffle(order)
        v = _local_search(a, order, deadline)
        if v > best:
            best = v
            stale = 0
        else:
            stale += 1
    return best


# ----------------------------------------------------------------------------
def solve(n, a, b):
    if n <= 0 or not b:
        return 0

    lengths = sorted(set(b))
    counts = [0] * len(lengths)
    index = {L: i for i, L in enumerate(lengths)}
    for L in b:
        counts[index[L]] += 1
    D = len(lengths)

    if D == 1:                                   # only one possible ordering
        L = lengths[0]
        tot = 0
        for i in range(0, n, L):
            tot += _magic(a[i:i + L])
        return tot

    # size of the exhaustive state space
    S = 1
    for c in counts:
        S *= c + 1
        if S > 10 ** 12:
            break

    exact_ok = S <= 4000000 and S * D <= 60000000
    # pre-computing every window is only worth it when it can actually be used
    if n * D > (4000000 if exact_ok else 1500000):
        return _cheap(a, b)

    sv = sorted(set(a))
    idx = {v: i for i, v in enumerate(sv)}
    ranks = [idx[v] for v in a]
    V = len(sv)

    F = {}
    for L in lengths:
        F[L] = _windows_fenwick(ranks, sv, V, L, n)

    if exact_ok:
        res = _exact(n, lengths, counts, F)
        if res != float('-inf'):
            return res
        return _cheap(a, b)

    beam = 3000000 // (n * D)
    if beam < 1:
        beam = 1
    if beam > 300:
        beam = 300
    res = _beam(n, lengths, counts, F, beam)
    alt = _cheap(a, b)
    return res if res > alt else alt


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    pos = 0
    n = int(data[pos]); pos += 1
    m = int(data[pos]); pos += 1
    a = [int(x) for x in data[pos:pos + n]]; pos += n
    b = [int(x) for x in data[pos:pos + m]]
    n = len(a)
    if sum(b) != n:                       # defensive: keep the split valid
        acc = 0
        fixed = []
        for L in b:
            if acc + L > n:
                L = n - acc
            if L > 0:
                fixed.append(L)
                acc += L
        if acc < n:
            fixed.append(n - acc)
        b = fixed
    sys.stdout.write(str(solve(n, a, b)) + "\n")


if __name__ == "__main__":
    main()
