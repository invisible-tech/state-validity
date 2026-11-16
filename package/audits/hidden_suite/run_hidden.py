#!/usr/bin/env python3
"""Hidden-suite replay (paper: app:hidden; provenance only: it reads the hidden suites, which are not included in this package).

Runs every program listed below on its task's hidden suite under a per-case time limit and compares
stdout token-wise with the bundled expected output. Covers: the counted programs listed below (written when
fourteen were counted; the paper counts fifteen), the eleven repaired programs, the two accepted Opus Twin Echo programs, and the eight expert references (compiled
from each bundle's solution/solution.cpp with g++ -O2 -std=c++17).

Paths come from two environment variables so the script runs from any checkout:
  SSR_PKG      root of the reproducibility package (default: ./reproducibility)
  SSR_BUNDLES  directory holding the unpacked hidden-test bundles (default: ./bundles), laid out as
               <task>/input/input*.txt and <task>/output/output*.txt, plus <task>/solution.cpp for the
               eight items. See README.md for the expected task directory names.
Usage: run_hidden.py OUT.json [group ...]   groups: cohort (archive tasks) stress (items) refs (default: all)
"""
import json, os, subprocess, sys, time, glob, shutil

PKG = os.environ.get("SSR_PKG", "reproducibility")
BND = os.environ.get("SSR_BUNDLES", "bundles")
LIMIT = float(os.environ.get("SSR_LIMIT", "30"))
OUT = sys.argv[1] if len(sys.argv) > 1 else "hidden_suite_results.json"
GROUPS = sys.argv[2:] or ["cohort", "stress", "refs"]

def cases(task):
    ins = sorted(glob.glob(os.path.join(BND, task, "input", "input*.txt")))
    assert ins, f"no inputs for {task} under {BND}"
    out = []
    for i in ins:
        num = os.path.basename(i)[len("input"):-4]
        o = os.path.join(BND, task, "output", f"output{num}.txt")
        assert os.path.exists(o), o
        out.append((os.path.basename(i), i, o))
    return out

C219 = f"{PKG}/snapshots/c219"; DIAG = f"{PKG}/snapshots/diag"; HC = f"{PKG}/cases/cases"
A1 = f"{PKG}/audits/A1_twin_echo"; A11 = f"{PKG}/audits/A11_cap_activation"

PROGRAMS = {
    "cohort": [
        ("genetic", "4qqE6mP original (cap 4,096)", f"{HC}/genetic/accepted.py"),
        ("genetic", "4qqE6mP repaired (cap 16,384)", f"{HC}/genetic/intervention.py"),
        ("school", "thWePv5 original (exact DP to 16)", f"{HC}/school/accepted.py"),
        ("school", "thWePv5 repaired (exact DP to 17)", f"{HC}/school/intervention.py"),
        ("land", "PqUjJqN original", f"{HC}/land/accepted.py"),
        ("land", "PqUjJqN repaired (thresholds raised)", f"{HC}/land/intervention.py"),
        ("land", "cXtWhNz original (no intervention)", f"{C219}/wecp_the_mysterious_land_036ebdf__cXtWhNz.py"),
        ("swap", "z2q3JRk original (budget 300,000)", f"{HC}/swap/accepted.py"),
        ("swap", "z2q3JRk repaired (budget 4,000,000)", f"{HC}/swap/intervention.py"),
        ("ember", "R6DG7sj original", f"{HC}/ember/accepted.py"),
        ("ember", "R6DG7sj repaired (guard)", f"{HC}/ember/intervention.py"),
        ("ember", "4RiBrgW original", f"{C219}/wecp_ember_and_fuse_ed5f3558__4RiBrgW.py"),
        ("ember", "4RiBrgW repaired (threshold lifted)", f"{A11}/lifted_4RiBrgW.py"),
        ("ember", "PTz8NHw original", f"{C219}/wecp_ember_and_fuse_ed5f3558__PTz8NHw.py"),
        ("ember", "PTz8NHw repaired (threshold lifted)", f"{A11}/lifted_PTz8NHw.py"),
        ("ember", "BJ5KRJ3 original", f"{C219}/wecp_ember_and_fuse_ed5f3558__BJ5KRJ3.py"),
        ("ember", "BJ5KRJ3 repaired (threshold lifted)", f"{A11}/lifted_BJ5KRJ3.py"),
        ("ember", "6gSzpfg original", f"{C219}/wecp_ember_and_fuse_ed5f3558__6gSzpfg.py"),
        ("ember", "6gSzpfg repaired (threshold lifted)", f"{A11}/lifted_6gSzpfg.py"),
    ],
    "stress": [
        ("twin_echo", "gb5QFNc original (cap 200)", f"{A1}/original_gb5QFNc.py"),
        ("twin_echo", "gb5QFNc repaired (TOP_K = N)", f"{A1}/edited_TOP_K_N.py"),
        ("twin_echo", "8QPVLV2 original (K = 120)", f"{A1}/original_8QPVLV2.py"),
        ("twin_echo", "8QPVLV2 repaired (K = N)", f"{A1}/edited_8QPVLV2_K_N.py"),
        ("twin_echo", "Q8cATdf (Opus, accepted, agrees with reference)", f"{DIAG}/wecp_twin_echo_relay__Q8cATdf.py"),
        ("twin_echo", "y3XGSfn (Opus, accepted, agrees with reference)", f"{DIAG}/wecp_twin_echo_relay__y3XGSfn.py"),
        ("archive", "QbzoN8J original (no intervention)", f"{DIAG}/wecp_twin_archive_audit__QbzoN8J.py"),
        ("survey", "anngWGr original (no intervention)", f"{DIAG}/wecp_survey_line_reconstruction__anngWGr.py"),
        ("survey", "6DNda5T original (beam 6,000; not counted)", f"{DIAG}/wecp_survey_line_reconstruction__6DNda5T.py"),
    ],
}
REF_TASKS = ["twin_echo", "deferred", "octant", "belt", "resonant", "survey", "archive", "maturity"]

def run_one(cmd, inp, exp):
    with open(inp, "rb") as f:
        t0 = time.time()
        try:
            r = subprocess.run(cmd, stdin=f, capture_output=True, timeout=LIMIT)
            dt = time.time() - t0
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "time": LIMIT}
    out = r.stdout.decode(errors="replace"); expected = open(exp).read()
    ok = out.split() == expected.split()
    return {"status": "pass" if ok else ("error" if r.returncode != 0 else "wrong"), "time": round(dt, 2),
            "got": out.strip()[:80], "expected": expected.strip()[:80], "rc": r.returncode}

def run_program(cmd, task):
    rows = []
    for base, inp, exp in cases(task):
        res = run_one(cmd, inp, exp); res["case"] = base; rows.append(res)
    return rows

results = {"limit_s": LIMIT, "python": sys.version.split()[0], "programs": {}, "references": {}}
for g in GROUPS:
    if g in PROGRAMS:
        for task, label, path in PROGRAMS[g]:
            assert os.path.exists(path), path
            rows = run_program([sys.executable, "-I", path], task)
            results["programs"][label] = {"task": task, "path": os.path.relpath(path, PKG), "cases": rows}
            print(f"{task:10s} {label:50s} pass {sum(r['status']=='pass' for r in rows)}/{len(rows)} slowest {max(r['time'] for r in rows)}s", flush=True)
            json.dump(results, open(OUT, "w"), indent=1)
    if g == "refs":
        for task in REF_TASKS:
            src = os.path.join(BND, task, "solution.cpp")
            if not os.path.exists(src):
                print(task, "no solution.cpp, skipped"); continue
            exe = os.path.join(BND, task, "ref_bin")
            subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, src], check=True)
            rows = run_program([exe], task)
            results["references"][task] = {"cases": rows}
            print(f"{task:10s} {'expert reference (C++)':50s} pass {sum(r['status']=='pass' for r in rows)}/{len(rows)} slowest {max(r['time'] for r in rows)}s", flush=True)
            json.dump(results, open(OUT, "w"), indent=1)
print("done")
