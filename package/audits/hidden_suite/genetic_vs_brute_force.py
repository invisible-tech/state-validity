#!/usr/bin/env python3
"""Genetic Research 4qqE6mP against a brute-force oracle on the 300 random small instances (the paper says the program is
right on those inputs, while the task's own solution is wrong on 41 of them; this script checks all 300).

The instances are regenerated exactly as check_shipped_solutions.py drew them: random.Random(5), 300 draws with
N in [2, 12] nodes, T in [2, 6] traits and a bonus in {1, 5, 50}. The brute force enumerates every independent set
of the tree (2^N subsets) and scores raw value plus bonus times the number of distinct traits covered; it is the
function brute_genetic of check_shipped_solutions.py. The submitted program is cases/cases/genetic/accepted.py.
The task's solution is not included in this package and is not run. As a check that the regeneration is the recorded one, the
recorded examples in results/shipped_solutions_check.json (the first instances on which the task's solution was
wrong) must match the regenerated draws in size, bonus, brute-force value and program output.

Prints "300 of 300" only if the program equals the brute force on every instance. Writes nothing.
Usage: python3 -B genetic_vs_brute_force.py
"""
import json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROG = os.path.join(ROOT, "cases", "cases", "genetic", "accepted.py")
RECORD = os.path.join(HERE, "results", "shipped_solutions_check.json")


def brute_genetic(N, R, E, edges, T, bonus):
    adj = [set() for _ in range(N + 1)]
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    best = 0
    for mask in range(1 << N):
        sel = [i + 1 for i in range(N) if mask >> i & 1]
        if any(v in adj[u] for u in sel for v in sel if v > u):
            continue
        m = 0; val = 0
        for u in sel:
            m |= E[u - 1]; val += R[u - 1]
        best = max(best, val + bin(m).count("1") * bonus)
    return best


def draws():
    rng = random.Random(5)
    for _ in range(300):
        N = rng.randint(2, 12); T = rng.randint(2, 6); bonus = rng.choice([1, 5, 50])
        R = [rng.randint(1, 20) for _ in range(N)]
        E = []
        for _ in range(N):
            m = 0
            for _ in range(rng.randint(0, 2)):
                m |= 1 << rng.randrange(T)
            E.append(m)
        edges = [(rng.randint(1, i - 1), i) for i in range(2, N + 1)]
        inp = f"{N}\n" + "\n".join(map(str, R)) + "\n" + "\n".join(map(str, E)) + f"\n{N-1}\n" + \
              "\n".join(f"{u} {v}" for u, v in edges) + f"\n{T} {bonus}\n"
        yield N, T, bonus, inp, brute_genetic(N, R, E, edges, T, bonus)


def main():
    rec = json.load(open(RECORD))["genetic_vs_brute_force"]
    agree, rows = 0, []
    for N, T, bonus, inp, b in draws():
        r = subprocess.run([sys.executable, "-I", PROG], input=inp.encode(), capture_output=True, timeout=120)
        p = r.stdout.decode().split()[:1]
        agree += p == [str(b)]
        rows.append((N, T, bonus, str(b), p))
    # the recorded examples must appear, in order, among the regenerated draws
    it = iter(rows)
    matched = all(any((N, T, bonus, b, p) == (e["N"], e["T"], e["bonus"], e["brute"], e["program"]) for N, T, bonus, b, p in it)
                  for e in rec["examples"])
    print(f"recorded run: {rec['instances']} instances, program wrong on {rec['program_wrong']}; "
          f"recorded examples found in the regenerated draws: {matched} ({len(rec['examples'])} examples)")
    ok = agree == len(rows) == rec["instances"] == 300 and matched and rec["program_wrong"] == 0
    if ok:
        print(f"Genetic Research 4qqE6mP equals the brute-force oracle on 300 of 300 instances")
        print("RESULT: REPRODUCED")
    else:
        print(f"Genetic Research 4qqE6mP equals the brute-force oracle on {agree} of {len(rows)} instances")
        print("RESULT: MISMATCH")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
