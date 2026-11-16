#!/usr/bin/env python3
"""Synthetic example program for Pass Ledger (template; written for this template, not an agent's program).

It keeps one history per last chosen colour: the one with the highest total value, together with that history's own
pass flag, so every plan it builds is permitted. The representation under study is the key: two histories that end
in the same colour but differ in whether the pass is still available are merged, and the lower-valued one is
discarded even when it is the only one that can take a later repeat. The paper calls two histories with the same
program state but different permitted futures a collision.
"""
import sys


def solve(entries):
    histories = {(0, False): (0, False)}        # edited: (last colour, pass used) -> (best total value, pass used)
    for v, c in entries:
        new = dict(histories)
        for (last, _), (val, used) in histories.items():
            if c != last:
                nused = used
            elif not used:
                nused = True
            else:
                continue
            if val + v > new.get((c, nused), (-1, False))[0]:
                new[(c, nused)] = (val + v, nused)
        histories = new
    return max(val for val, _ in histories.values())


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
