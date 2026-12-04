#!/usr/bin/env python3
"""Hidden-test generator for the synthetic task Shift Ledger (template example), with the reach check.

Writes a seeded suite (inputs and the reference's expected outputs) to a directory given on the command line, never
into this tree. For a transition defect the paper's advice is to test directly whether each update preserves the
task's invariant, so the reach quantity reported here is the number of places in each test where the defective
update can matter: a night shift, then one or more shifts each of which is a night shift or negative-valued, then a
night shift. A day shift of value 0 or more between two chosen night shifts can be chosen at no loss and legitimately
ends the run, so only skipped night shifts and negative-valued shifts let the reset admit a forbidden plan. A suite
with no such place never exercises the skip transition on a case where it can change the answer.

    python3 -B make_hidden_tests.py OUT_DIR [--seed 7] [--tests 15]
"""
import argparse, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def as_text(shifts):
    return f'{len(shifts)}\n' + ''.join(f'{v} {t}\n' for v, t in shifts)


def reset_sites(shifts):
    """Night shifts i that a later night shift follows across a non-empty block of night or negative-valued shifts."""
    count, n = 0, len(shifts)
    for i in range(n):
        if shifts[i][1] != 'N':
            continue
        k = i + 1
        while k < n and (shifts[k][1] == 'N' or shifts[k][0] < 0):
            if k > i + 1 and shifts[k][1] == 'N':
                count += 1
                break
            k += 1
    return count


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
        inst = [(rnd.randint(-10 ** 6, 10 ** 6), rnd.choice('DN')) for _ in range(n)]
        text = as_text(inst)
        out = subprocess.run([PY, '-B', os.path.join(HERE, 'reference.py')], input=text, capture_output=True, text=True).stdout
        open(os.path.join(a.out_dir, f'{i:02d}.in'), 'w').write(text)
        open(os.path.join(a.out_dir, f'{i:02d}.out'), 'w').write(out)
        print(f'test {i:02d}: N = {n:5d}; night / skippable block / night sites: {reset_sites(inst)}')
    print(f'{a.tests} tests written to {a.out_dir}; expected outputs are the reference solution\'s, which the gate checked only on small seeded instances')
    return 0


if __name__ == '__main__':
    sys.exit(main())
