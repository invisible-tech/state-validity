"""The Mysterious Land.

We are given n artifact powers a[0..n-1] and m group sizes b[0..m-1] with
sum(b) == n.  The array b may be permuted arbitrarily; it then splits a into
m consecutive blocks whose lengths are b[0], b[1], ...  For a block, let k be
the number of distinct powers inside it; the block's *magic value* is the
k-th smallest power of that block (1-indexed, duplicates counted).  We must
maximise the sum of the magic values of all m blocks.

Solution outline
----------------
*  magic(pos, L) -- magic value of a[pos : pos+L].  For every distinct length
   appearing in b the values for all starting positions are obtained with a
   single sliding window that keeps the multiset of the window inside a
   Fenwick tree (order-statistics tree, the same role a merge-sort tree plays)
   so that the "k-th smallest of a range" query costs O(log n).
*  The blocks are then ordered with a DP over the multiset of still unused
   lengths (equal lengths are grouped together, so the state space is the
   product of (multiplicity + 1) over the distinct lengths).  The current
   position in a is implied by the state, so no extra dimension is needed.
*  Should that state space be astronomically large, a wide beam search over
   the same states is used instead of the exhaustive enumeration.
"""

import random
import sys
import time


class MagicOracle:
    """Answers magic(pos, L) for the array a."""

    def __init__(self, a):
        self.a = a
        self.n = len(a)
        vals = sorted(set(a))
        self.vals = vals
        rank = {v: i + 1 for i, v in enumerate(vals)}
        self.ar = [rank[v] for v in a]
        self.V = len(vals)
        self.tables = {}
        self.cache = {}

    # ---------------------------------------------------------------- tables
    def build_table(self, L):
        """All magic values of the windows of length L (sliding window)."""
        a = self.ar
        n = self.n
        V = self.V
        vals = self.vals
        fen = [0] * (V + 1)
        freq = [0] * (V + 1)
        distinct = 0

        LOG = 1
        while (LOG << 1) <= V:
            LOG <<= 1

        for j in range(L):
            v = a[j]
            if freq[v] == 0:
                distinct += 1
            freq[v] += 1
            i = v
            while i <= V:
                fen[i] += 1
                i += i & (-i)

        res = [0] * (n - L + 1)
        for start in range(n - L + 1):
            k = distinct
            pos = 0
            step = LOG
            while step:
                nxt = pos + step
                if nxt <= V and fen[nxt] < k:
                    pos = nxt
                    k -= fen[nxt]
                step >>= 1
            res[start] = vals[pos]

            j = start + L
            if j < n:
                old = a[start]
                freq[old] -= 1
                if freq[old] == 0:
                    distinct -= 1
                i = old
                while i <= V:
                    fen[i] -= 1
                    i += i & (-i)
                new = a[j]
                if freq[new] == 0:
                    distinct += 1
                freq[new] += 1
                i = new
                while i <= V:
                    fen[i] += 1
                    i += i & (-i)
        self.tables[L] = res
        return res

    # ---------------------------------------------------------------- single
    def magic(self, pos, L):
        tab = self.tables.get(L)
        if tab is not None:
            return tab[pos]
        key = (pos, L)
        got = self.cache.get(key)
        if got is None:
            seg = sorted(self.a[pos:pos + L])
            k = len(set(seg))
            got = seg[k - 1]
            self.cache[key] = got
        return got


def dp_exact(lens, counts, oracle, total):
    """Exhaustive DP over the multiset of unused lengths.

    States are encoded in a mixed-radix number: digit i (radix counts[i]+1) is
    how many groups of length lens[i] have already been placed.  Because every
    transition increases exactly one digit, scanning the encoded states in
    increasing order visits every state after all of its predecessors, so a
    single forward sweep suffices.  An odometer keeps the digits (and the
    current position inside a) up to date without any division.
    """
    k = len(lens)
    weights = [0] * k
    size = 1
    for i in range(k):
        weights[i] = size
        size *= counts[i] + 1

    tables = []
    for i in range(k):
        L = lens[i]
        tab = oracle.tables.get(L)
        tables.append(tab)

    NEG = None
    dp = [NEG] * size
    dp[0] = 0

    digits = [0] * k
    pos = 0
    for idx in range(size):
        v = dp[idx]
        if v is not NEG:
            for i in range(k):
                if digits[i] < counts[i]:
                    tab = tables[i]
                    step = tab[pos] if tab is not None else oracle.magic(pos, lens[i])
                    cand = v + step
                    nidx = idx + weights[i]
                    cur = dp[nidx]
                    if cur is NEG or cur < cand:
                        dp[nidx] = cand
        # odometer: move to the next mixed-radix state
        i = 0
        while i < k:
            if digits[i] < counts[i]:
                digits[i] += 1
                pos += lens[i]
                break
            pos -= counts[i] * lens[i]
            digits[i] = 0
            i += 1
    res = dp[size - 1]
    return 0 if res is NEG else res


def order_value(order, oracle, n):
    """Total level up factor for one concrete ordering of b."""
    pos = 0
    tot = 0
    for L in order:
        if pos >= n:
            break
        if pos + L > n:
            L = n - pos
        tot += oracle.magic(pos, L)
        pos += L
    return tot


def greedy_best_next(lens, counts, oracle, total):
    """Always take the length with the best immediate magic value."""
    rem = list(counts)
    k = len(lens)
    pos = 0
    tot = 0
    while pos < total:
        best = None
        bi = -1
        for i in range(k):
            if rem[i] == 0 or pos + lens[i] > total:
                continue
            v = oracle.magic(pos, lens[i])
            if best is None or v > best:
                best = v
                bi = i
        if bi < 0:
            break
        tot += best
        rem[bi] -= 1
        pos += lens[bi]
    return tot


def random_restarts(lens, counts, oracle, total, deadline):
    plain = []
    for i in range(len(lens)):
        plain.extend([lens[i]] * counts[i])
    best = order_value(sorted(plain), oracle, total)
    v = order_value(sorted(plain, reverse=True), oracle, total)
    if v > best:
        best = v
    rng = random.Random(12345)
    while time.time() < deadline:
        rng.shuffle(plain)
        v = order_value(plain, oracle, total)
        if v > best:
            best = v
    return best


def dp_beam(lens, counts, oracle, total):
    """Beam search over the same states, for gigantic state spaces."""
    k = len(lens)
    m = sum(counts)
    if not all(L in oracle.tables for L in lens):
        # no pre-computed tables -> single queries are expensive, fall back to
        # cheap heuristics inside a small time budget
        best = greedy_best_next(lens, counts, oracle, total)
        v = random_restarts(lens, counts, oracle, total, time.time() + 2.0)
        return v if v > best else best
    width = 3_000_000 // max(1, m * k)
    if width < 40:
        width = 40
    elif width > 20000:
        width = 20000

    states = {tuple(counts): 0}
    for _ in range(m):
        nxt = {}
        for state, val in states.items():
            pos = total
            for i in range(k):
                c = state[i]
                if c:
                    pos -= c * lens[i]
            for i in range(k):
                if state[i] == 0:
                    continue
                ns = list(state)
                ns[i] -= 1
                ns = tuple(ns)
                cand = val + oracle.magic(pos, lens[i])
                cur = nxt.get(ns)
                if cur is None or cur < cand:
                    nxt[ns] = cand
        if not nxt:
            break
        if len(nxt) > width:
            nxt = dict(sorted(nxt.items(), key=lambda kv: -kv[1])[:width])
        states = nxt
    best = max(states.values()) if states else 0

    # plain greedy orderings, as a safety net for the pruning above
    plain = []
    for i in range(k):
        plain.extend([lens[i]] * counts[i])
    for order in (sorted(plain), sorted(plain, reverse=True)):
        v = order_value(order, oracle, total)
        if v > best:
            best = v
    v = greedy_best_next(lens, counts, oracle, total)
    if v > best:
        best = v
    return best


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    nums = [int(x) for x in data]
    n = nums[0]

    def parse_primary():
        if len(nums) < 2:
            return None
        m = nums[1]
        a = nums[2:2 + n]
        b = nums[2 + n:2 + n + m]
        if len(a) < n or len(b) < m:
            return None
        return a, b

    def parse_alternate():
        # n, a[0..n-1], m, b[0..m-1]
        a = nums[1:1 + n]
        if len(a) < n or len(nums) < n + 2:
            return None
        m = nums[1 + n]
        b = nums[2 + n:2 + n + m]
        if len(b) < m:
            return None
        return a, b

    parsed = None
    for fn in (parse_primary, parse_alternate):
        got = fn()
        if got is not None and sum(got[1]) == n:
            parsed = got
            break
    if parsed is None:
        parsed = parse_primary() or parse_alternate()
    if parsed is None:
        sys.stdout.write("0\n")
        return
    a, b = parsed
    b = [x for x in b if x > 0]
    m = len(b)

    if n <= 0 or m == 0:
        sys.stdout.write("0\n")
        return

    total = sum(b)
    if total > n:                      # be tolerant to malformed input
        total = n
        b.sort()
        keep = []
        acc = 0
        for L in b:
            if acc + L > n:
                if acc < n:
                    keep.append(n - acc)
                    acc = n
                break
            keep.append(L)
            acc += L
        b = keep
        m = len(b)
        if m == 0:
            sys.stdout.write("0\n")
            return

    oracle = MagicOracle(a)

    distinct = sorted(set(b))
    counts = [b.count(L) for L in distinct]
    k = len(distinct)

    # how big is the exhaustive state space?
    space = 1
    for c in counts:
        space *= (c + 1)
        if space > 3_000_000:
            break
    exact = space <= 3_000_000

    # pre-compute the sliding-window tables when that is worth it
    budget = 8_000_000 if exact else 2_000_000
    if k * n <= budget:
        for L in distinct:
            if L <= n:
                oracle.build_table(L)

    if k == 1:                         # all groups have the same size
        L = distinct[0]
        ans = sum(oracle.magic(i * L, L) for i in range(counts[0]))
        sys.stdout.write(str(ans) + "\n")
        return

    if exact:
        ans = dp_exact(distinct, counts, oracle, total)
    else:
        ans = dp_beam(distinct, counts, oracle, total)

    sys.stdout.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
