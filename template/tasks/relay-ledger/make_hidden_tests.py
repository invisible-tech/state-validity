#!/usr/bin/env python3
"""Hidden-test generator for the synthetic task Relay Ledger (template example), with the reach check.

Writes a seeded suite of hidden tests (inputs and the reference's expected outputs) to a directory given on the command
line, never into this tree. The example publishes the generator and seed so that readers can reproduce the tests;
for a genuine held-out evaluation they too must be kept out of reach of the evaluated agent. For each test
it also reports a reach quantity, here the largest number of distinct colour pairs that compete at any one step,
which is the regime in which a retention cap on the number of histories binds. The paper's design principle "let the
suite reach the restriction" is a statement about this quantity: a suite whose tests never exceed a program's cap
leaves the capped branch untested.

    python3 -B make_hidden_tests.py OUT_DIR [--seed 7] [--tests 15]
"""
import argparse, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
COLOURS = 3


def as_text(entries):
    return f'{len(entries)}\n' + ''.join(f'{v} {c}\n' for v, c in entries)


def competing_pairs(entries):
    """Largest number of distinct (second-last, last) colour pairs reachable after any prefix."""
    pairs, most = {(0, 0)}, 1
    for _, c in entries:
        pairs = pairs | {(p1, c) for p2, p1 in pairs if c != p1 and c != p2}
        most = max(most, len(pairs))
    return most


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out_dir')
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--tests', type=int, default=15)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    rnd = random.Random(a.seed)
    sizes = [rnd.randint(1, 8) for _ in range(a.tests // 3)] + [rnd.randint(9, 200) for _ in range(a.tests // 3)]
    sizes += [rnd.randint(201, 2000) for _ in range(a.tests - len(sizes))]
    for i, n in enumerate(sizes, 1):
        inst = [(rnd.randint(1, 10 ** 6), rnd.randint(1, COLOURS)) for _ in range(n)]
        text = as_text(inst)
        out = subprocess.run([PY, '-B', os.path.join(HERE, 'reference.py')], input=text, capture_output=True, text=True).stdout
        open(os.path.join(a.out_dir, f'{i:02d}.in'), 'w').write(text)
        open(os.path.join(a.out_dir, f'{i:02d}.out'), 'w').write(out)
        print(f'test {i:02d}: N = {n:5d}; competing colour pairs at the widest step: {competing_pairs(inst)}')
    print(f'{a.tests} tests written to {a.out_dir}; expected outputs are the reference solution\'s, which the gate checked only on small seeded instances')
    return 0


if __name__ == '__main__':
    sys.exit(main())
