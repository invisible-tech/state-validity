#!/usr/bin/env python3
"""Reference-quality gate for the synthetic task Relay Ledger (template example).

The paper's gate has two checks: the reference solution agrees with an independent small-domain oracle on a fixed set
of seeded instances generated without reference to any program, and it runs within the limit at the stated maximum
input size. Passing both is not a proof of correctness over the input domain; it is the minimum before the reference
is used to produce expected outputs.

    python3 -B gate.py [--seed 1] [--instances 50]

Nothing is written. Exit status 0 only if every seeded instance agrees and the maximum-size run finishes in time.
"""
import argparse, os, random, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
STATED_MAX_N, STATED_MAX_V, COLOURS, TIME_LIMIT_S = 2000, 10 ** 6, 3, 2.0


def as_text(entries):
    return f'{len(entries)}\n' + ''.join(f'{v} {c}\n' for v, c in entries)


def run(script, text):
    t0 = time.time()
    r = subprocess.run([PY, '-B', os.path.join(HERE, script)], input=text, capture_output=True, text=True, timeout=600)
    return r.stdout.strip(), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--instances', type=int, default=50)
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    agree = 0
    for _ in range(a.instances):
        n = rnd.randint(1, 12)
        inst = [(rnd.randint(1, 30), rnd.randint(1, COLOURS)) for _ in range(n)]
        o, _ = run('oracle.py', as_text(inst))
        r, _ = run('reference.py', as_text(inst))
        agree += o == r
    print(f'seeded instances (seed {a.seed}, N <= 12): reference agrees with the exhaustive oracle on {agree} of {a.instances}')
    big = [(rnd.randint(1, STATED_MAX_V), rnd.randint(1, COLOURS)) for _ in range(STATED_MAX_N)]
    _, secs = run('reference.py', as_text(big))
    print(f'reference at the stated maximum N = {STATED_MAX_N}: {secs:.2f} s (limit {TIME_LIMIT_S:.0f} s)')
    ok = agree == a.instances and secs <= TIME_LIMIT_S
    print('GATE:', 'passed' if ok else 'FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
