#!/usr/bin/env python3
"""Reference solution for the synthetic task Shift Ledger (template example; not a task of the study).

Working state: the number of night shifts at the end of the chosen sequence, 0, 1 or 2 (a run of 3 is forbidden),
with the best total value per run length. A day shift resets the run to 0; a skipped shift leaves it unchanged,
because the rule counts consecutive *chosen* shifts.

    python3 -B reference.py < instance.in
"""
import sys


def solve(shifts):
    best = {0: 0}
    for v, t in shifts:
        new = dict(best)                      # skipping the shift keeps every state as it is
        for run, val in best.items():
            nrun = run + 1 if t == 'N' else 0
            if nrun <= 2 and val + v > new.get(nrun, float('-inf')):
                new[nrun] = val + v
        best = new
    return max(best.values())


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), data[2 + 2 * i]) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
