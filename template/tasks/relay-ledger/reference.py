#!/usr/bin/env python3
"""Reference solution for the synthetic task Relay Ledger (template example; not a task of the study).

Working state: for every pair (second-last colour, last colour) of a permitted history, the best total value of a
history ending in that pair; 0 stands for "no entry yet". Two histories with the same pair permit the same future
entries and gain the same value from them, so keeping the best value per pair loses nothing (the merging condition of
the paper's state-validity criteria). There are at most (C + 1)^2 pairs, so nothing is ever discarded by score.

    python3 -B reference.py < instance.in
"""
import sys


def solve(entries):
    best = {(0, 0): 0}
    for v, c in entries:
        new = dict(best)
        for (p2, p1), val in best.items():
            if c != p1 and c != p2:
                key = (p1, c)
                if val + v > new.get(key, -1):
                    new[key] = val + v
        best = new
    return max(best.values())


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
