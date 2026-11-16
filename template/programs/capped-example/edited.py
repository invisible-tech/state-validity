#!/usr/bin/env python3
"""Synthetic example program for Relay Ledger (template; written for this template, not an agent's program).

It keeps a list of histories as (total value, second-last colour, last colour) and, after every entry, retains only
the TOP_K histories with the highest total value. The retention cap is the decision under study: once more than TOP_K
histories compete, the history that the remaining entries need can be discarded without an argument that it cannot
win. The program is exact while at most TOP_K histories compete.
"""
import sys

TOP_K = None   # edited: the retention cap is lifted; every merged history is kept


def solve(entries):
    histories = [(0, 0, 0)]
    for v, c in entries:
        extended = list(histories)
        for val, p2, p1 in histories:
            if c != p1 and c != p2:
                extended.append((val + v, p1, c))
        # merge histories that end in the same colour pair, keeping the better value
        merged = {}
        for val, p2, p1 in extended:
            if val > merged.get((p2, p1), -1):
                merged[(p2, p1)] = val
        histories = sorted(((val, p2, p1) for (p2, p1), val in merged.items()), reverse=True)[:TOP_K]
    return max(val for val, _, _ in histories)


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
