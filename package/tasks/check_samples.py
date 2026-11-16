#!/usr/bin/env python3
"""Replay the sample cases printed in the seven task statements, from this package alone.

    python3 -B tasks/check_samples.py

For each task, the three sample cases are read from tasks/<task>/statement.md (each "Input" block and the "Output"
block after it). On every sample the script runs
  1. the task's exact oracle (the one tasks/README.md names), and
  2. every program of the task in this package: programs/<run>/program.py, controls/<run>/program.py and
     supplementary/<run>/program.py (the task of each folder is the one its card.md names),
and compares each answer with the printed output. Genetic Research's oracle is a brute force over all independent sets
(2^N subsets) on the samples with N <= 16; on a larger sample it is an enumeration of the independent sets of the tree
(branching on each vertex in order, same scoring), which covers every sample. Nothing is written into
the package: compiled oracles go to a temporary directory. Needs Python 3.9 or later and a C++17 compiler as g++ (with
Apple clang, set CPLUS_INCLUDE_PATH to compat/). Exit status 0 only if every answer equals the printed output.
"""
import importlib.util, os, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
BRUTE_MAX_N = 16


def independent_sets_genetic(N, R, E, edges, T, bonus):
    """Same value as brute_genetic: the best raw value plus bonus times the distinct traits covered, over every
    independent set of the tree, enumerated by branching on vertices 1..N (a vertex is skipped once a chosen
    neighbour excludes it), so only independent sets are visited."""
    adj = [set() for _ in range(N + 1)]
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    best = 0
    stack = [(1, frozenset(), 0, 0)]
    while stack:
        i, banned, m, val = stack.pop()
        if i > N:
            best = max(best, val + bin(m).count("1") * bonus)
            continue
        stack.append((i + 1, banned, m, val))
        if i not in banned:
            stack.append((i + 1, banned | adj[i], m | E[i - 1], val + R[i - 1]))
    return best
# task name as the cards give it -> task folder under tasks/
TASKS = {'Twin Echo Relay': 'twin-echo-relay', 'Genetic Research': 'genetic-research-trait-selection',
         'The Mysterious Land': 'the-mysterious-land', 'Swap Values On Tree': 'swap-values-on-tree',
         'Ember and Fuse': 'ember-and-fuse', 'Twin Archive Audit': 'twin-archive-audit',
         'Survey Line': 'survey-line-reconstruction', 'Survey Line Reconstruction': 'survey-line-reconstruction'}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def samples(slug):
    """[(input text, printed output)] from the statement's Input and Output blocks, in order."""
    t = open(os.path.join(ROOT, 'tasks', slug, 'statement.md'), encoding='utf-8').read()
    blocks = re.findall(r'\*\*(Input|Output):?\*\*\s*\n+```[^\n]*\n(.*?)```', t, re.S)
    pairs = [(blocks[i][1], blocks[i + 1][1].strip()) for i in range(0, len(blocks) - 1, 2)
             if blocks[i][0] == 'Input' and blocks[i + 1][0] == 'Output']
    if len(pairs) != 3:
        raise SystemExit(f'tasks/{slug}/statement.md: {len(pairs)} sample cases found, expected 3')
    return pairs


def first_line(r):
    return r.stdout.strip().splitlines()[0].strip() if r.returncode == 0 and r.stdout.strip() else f'ERROR rc {r.returncode}'


class Oracles:
    def __init__(self, tmp):
        self.tmp, self.bins = tmp, {}
        self.twin_echo = load('audits/twin_echo/a1_twin_echo.py', 'a1_twin_echo')
        self.genetic = load('audits/hidden_suite/genetic_vs_brute_force.py', 'genetic_vs_brute_force')
        self.survey = load('audits/fable/survey_line/exact_oracle.py', 'survey_exact_oracle')

    def cpp(self, src, args, inp):
        if src not in self.bins:
            exe = os.path.join(self.tmp, os.path.basename(src).replace('.', '_'))
            subprocess.run(['g++', '-std=c++17', '-O2', '-o', exe, os.path.join(ROOT, src)], check=True)
            self.bins[src] = exe
        return first_line(subprocess.run([self.bins[src]] + args, input=inp, capture_output=True, text=True, timeout=600))

    def run(self, slug, inp):
        """(oracle label, answer or None when the oracle is not run on this input)."""
        tok = list(map(int, inp.split()))
        if slug == 'twin-echo-relay':
            n = tok[0]
            rows = [tuple(tok[1 + 10 * i:11 + 10 * i]) for i in range(n)]
            return 'audits/twin_echo/a1_twin_echo.py oracle()', str(self.twin_echo.oracle(rows))
        if slug == 'genetic-research-trait-selection':
            n = tok[0]; R = tok[1:1 + n]; E = tok[1 + n:1 + 2 * n]; m = tok[1 + 2 * n]
            ed = [(tok[2 + 2 * n + 2 * i], tok[3 + 2 * n + 2 * i]) for i in range(m)]
            T, bonus = tok[2 + 2 * n + 2 * m], tok[3 + 2 * n + 2 * m]
            label = 'audits/hidden_suite/genetic_vs_brute_force.py brute_genetic()'
            if n > BRUTE_MAX_N:
                return 'tasks/check_samples.py independent_sets_genetic()', str(independent_sets_genetic(n, R, E, ed, T, bonus))
            return label, str(self.genetic.brute_genetic(n, R, E, ed, T, bonus))
        if slug == 'the-mysterious-land':
            return 'cases/oracles/exact.cpp land', self.cpp('cases/oracles/exact.cpp', ['land'], inp)
        if slug == 'swap-values-on-tree':
            return 'cases/oracles/swap.cpp', self.cpp('cases/oracles/swap.cpp', [], inp)
        if slug == 'ember-and-fuse':
            return 'cases/oracles/ember.cpp', self.cpp('cases/oracles/ember.cpp', [], inp)
        if slug == 'twin-archive-audit':
            r = subprocess.run([PY, '-B', os.path.join(ROOT, 'audits/fable/twin_archive/exact_oracle.py')], input=inp,
                               capture_output=True, text=True, timeout=600)
            return 'audits/fable/twin_archive/exact_oracle.py', first_line(r)
        if slug == 'survey-line-reconstruction':
            n = tok[0]
            return 'audits/fable/survey_line/exact_oracle.py solve()', str(self.survey.solve(n, [tok[1:1 + n], tok[1 + n:1 + 2 * n]]))
        raise SystemExit(f'no oracle for {slug}')


def programs():
    """{task folder: [(run, program path)]} for every program, control and supplementary folder of the seven tasks."""
    out = {}
    for s in ('programs', 'controls', 'supplementary'):
        d = os.path.join(ROOT, s)
        for run in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            card = open(os.path.join(d, run, 'card.md'), encoding='utf-8').readline()
            m = re.match(r'# \S+: (.+?)( \(control\))?$', card.strip())
            slug = TASKS.get(m.group(1)) if m else None
            if slug:
                out.setdefault(slug, []).append((run, f'{s}/{run}/program.py'))
    return out


def main():
    tmp = tempfile.mkdtemp(prefix='samples_')
    bad, n_cmp, n_skip = [], 0, 0
    try:
        orc, progs = Oracles(tmp), programs()
        for slug in sorted(set(TASKS.values())):
            print(f'{slug}:')
            for i, (inp, want) in enumerate(samples(slug), 1):
                label, got = orc.run(slug, inp)
                if got is None:
                    n_skip += 1
                    print(f'    sample {i}: printed {want}; oracle {label}')
                else:
                    n_cmp += 1
                    print(f'    sample {i}: printed {want}; oracle {got} ({label}) {"ok" if got == want else "DIFFERS"}')
                    if got != want:
                        bad.append(f'{slug} sample {i}: oracle {got}, printed {want}')
                res = []
                for run, p in progs.get(slug, []):
                    r = subprocess.run([PY, '-B', os.path.join(ROOT, p)], input=inp, capture_output=True, text=True, timeout=600)
                    a = first_line(r)
                    n_cmp += 1
                    res.append(f'{run} {a}' + ('' if a == want else ' DIFFERS'))
                    if a != want:
                        bad.append(f'{slug} sample {i}: {p} returns {a}, printed {want}')
                print(f'              programs: {"; ".join(res) or "none"}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for b in bad:
        print('MISMATCH', b)
    print(f'RESULT: {"REPRODUCED" if not bad else "MISMATCH"} ({n_cmp - len(bad)} of {n_cmp} answers equal the printed sample '
          f'outputs; {n_skip} oracle runs skipped by the size limit)')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
