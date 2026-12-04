import sys


def solve(n: int, P: list[list[int]]) -> int:
    """Return the maximum total inspection score.

    We use gap lengths rather than marker coordinates.  See the comments below
    for the compressed (block) representation of a reconstruction history.
    """
    # Prescribed final lengths of the n elementary intervals.
    gaps = []
    for row in P:
        prev = 0
        cur = []
        for x in row:
            cur.append(x - prev)
            prev = x
        gaps.append(cur)

    a, b = gaps

    # Reverse an operation.  On two neighboring gaps it is
    #
    #       (u,v) -> (0,u), or (u,v) -> (v,0).
    #
    # Consequently, after removing zero observations, identities of the final
    # gaps seen by one line are nondecreasing.  By the standard uncrossing
    # argument for adjacent moves, an optimum can be represented by blocks:
    # one final gap i is observed at every position in a contiguous block.
    # The i's of consecutive blocks are strictly increasing.
    #
    # If such a block starts at inspection position l (both 1-based), then
    # abs(i-l) positioning operations are flexible but must be done by l.
    # Every later position of this same block needs an operation in precisely
    # that round.
    #
    # Scan inspection positions from 1 through n.  At every position, each
    # line either continues its current block or starts a new one.  Both lines
    # may not continue: that would need two operations in this round.
    #
    # Let B be the total number of blocks started so far and W the positioning
    # work due so far.  Through position l, block continuations already require
    # 2*l-B fixed operation slots.  Thus the remaining scheduling slack is
    #
    #                  slack = B - l - W >= 0.
    #
    # This prefix condition is also sufficient (schedule flexible operations
    # in earliest-deadline order).  The DP state is
    # (last final-gap index on line 1, last index on line 2, slack).

    # At position 1 both lines start a block.  There is one operation slot in
    # the prefix, so together their displacement from position 1 is at most 1.
    dp: dict[tuple[int, int, int], int] = {}
    for i in range(n):
        for j in range(n):
            slack = 1 - i - j  # |(i+1)-1| + |(j+1)-1| = i+j
            if slack >= 0:
                dp[(i, j, slack)] = a[i] + b[j]

    # pos is the new block/inspection position, in 1-based coordinates.
    for pos in range(2, n + 1):
        nd: dict[tuple[int, int, int], int] = {}
        nd_get = nd.get

        for (i, j, slack), value in dp.items():
            # Line 1 starts a block; line 2 continues.  One start offsets the
            # increase of l, so no new unit of scheduling slack is created.
            add_b = b[j]
            for ni in range(i + 1, n):
                ns = slack - abs((ni + 1) - pos)
                if ns >= 0:
                    key = (ni, j, ns)
                    nv = value + a[ni] + add_b
                    old = nd_get(key)
                    if old is None or nv > old:
                        nd[key] = nv

            # Line 2 starts a block; line 1 continues.
            add_a = a[i]
            for nj in range(j + 1, n):
                ns = slack - abs((nj + 1) - pos)
                if ns >= 0:
                    key = (i, nj, ns)
                    nv = value + add_a + b[nj]
                    old = nd_get(key)
                    if old is None or nv > old:
                        nd[key] = nv

            # Both start.  There is no forced continuation operation in this
            # round, hence one additional free operation slot.
            for ni in range(i + 1, n):
                rem = slack + 1 - abs((ni + 1) - pos)
                if rem < 0:
                    continue
                va = value + a[ni]
                for nj in range(j + 1, n):
                    ns = rem - abs((nj + 1) - pos)
                    if ns < 0:
                        continue
                    key = (ni, nj, ns)
                    nv = va + b[nj]
                    old = nd_get(key)
                    if old is None or nv > old:
                        nd[key] = nv

        dp = nd

    return max(dp.values())


def main() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    n = data[0]
    need = 1 + 2 * n
    if len(data) < need:
        return
    P = [data[1:1 + n], data[1 + n:1 + 2 * n]]
    print(solve(n, P))


if __name__ == "__main__":
    main()
