#!/usr/bin/env python3
"""Hidden-test generator for the synthetic task Pass Ledger (template example), with the reach check.

Writes a seeded suite (inputs and the reference's expected outputs) to a directory given on the command line, never
into this tree. For a collision the paper's advice is to test whether discarded information can matter later: here
the information is the pass flag, which matters only when a history that has kept its pass meets a repeat it wants
to take. The reach quantity reported per test is the number of adjacent same-colour pairs in the ledger. With at
most one such pair (and every value positive), taking every entry is permitted and optimal, and the program keeps
that history, so a suite with at most one such pair per test never needs the flag to be distinguished. A repeat can
also join two non-adjacent entries by skipping the entries between them; the count is the reach quantity, not a list
of every place where the pass can be used.

    python3 -B make_hidden_tests.py OUT_DIR [--seed 7] [--tests 15]
"""
import argparse, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
COLOURS = 2


def as_text(entries):
    return f'{len(entries)}\n' + ''.join(f'{v} {c}\n' for v, c in entries)


def repeat_sites(entries):
    return sum(1 for i in range(1, len(entries)) if entries[i][1] == entries[i - 1][1])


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
        print(f'test {i:02d}: N = {n:5d}; adjacent same-colour pairs: {repeat_sites(inst)}')
    print(f'{a.tests} tests written to {a.out_dir}; expected outputs are the reference solution\'s, which the gate checked only on small seeded instances')
    return 0


if __name__ == '__main__':
    sys.exit(main())
