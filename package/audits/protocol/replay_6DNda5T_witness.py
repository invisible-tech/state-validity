#!/usr/bin/env python3
"""Reference-independent replay of the Survey Line 6DNda5T witness (12 rounds) and its targeted edit.

On witness_6DNda5T_n12.in this script
  1. runs the submitted program (../../programs/6DNda5T/program.py) and checks that it returns 11,003,014;
  2. checks that repaired_6DNda5T_beam20000.py differs from the submitted program in one line only, the beam size
     (6,000 -> 20,000), runs it and checks that it returns 12,001,014;
  3. compiles the plan constructor (archive_feasible.cpp), asks it for a concrete plan at beam widths 40,000, then
     400,000, then 1,000,000, and re-scores each plan with the forward simulator written from the task rules
     (verify_plan.py), stopping at the first plan that beats the program's answer;
  4. reports REPRODUCED when the forward-verified plan scores 12,001,014, strictly above the program's 11,003,014,
     and the edited program returns that value.
No task reference, hidden suite or recorded reference answer is read: a legal plan scoring more than the program's
answer shows the answer is not optimal. The witness is the n = 12 input of the original Survey Line audit.
Needs Python 3.9+ and a C++17 compiler (g++; see compat/ for compilers without <bits/stdc++.h>).

Usage: python3 -B replay_6DNda5T_witness.py
"""
import difflib, importlib.util, os, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # importing verify_plan.py must not write __pycache__ into the package

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WITNESS = os.path.join(HERE, "witness_6DNda5T_n12.in")
PROGRAM = os.path.join(ROOT, "programs", "6DNda5T", "program.py")
EDITED = os.path.join(HERE, "repaired_6DNda5T_beam20000.py")
WIDTHS = ["40000", "400000", "1000000"]
WANT_PROGRAM, WANT_PLAN = 11003014, 12001014


def run(path, text):
    r = subprocess.run([sys.executable, "-I", path], input=text.encode(), capture_output=True, timeout=300, check=True)
    return int(r.stdout.split()[0])


def main():
    text = open(WITNESS).read()
    ok = True
    got = run(PROGRAM, text)
    print(f"submitted 6DNda5T (beam 6,000): {got}")
    ok &= got == WANT_PROGRAM

    a, b = open(PROGRAM).read().splitlines(), open(EDITED).read().splitlines()
    changed = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    one_edit = changed == ["-    beam_size = 6000", "+    beam_size = 20000"]
    print(f"edited copy differs only in the beam size: {one_edit} {changed}")
    ok &= one_edit
    edited = run(EDITED, text)
    print(f"edited 6DNda5T (beam 20,000): {edited}")

    tmp = tempfile.mkdtemp(prefix="replay6d_")
    try:
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", os.path.join(tmp, "archive_feasible_plan"),
                        os.path.join(HERE, "archive_feasible.cpp")], check=True)
        os.environ["SSR_HS"] = tmp          # verify_plan.construct() runs {SSR_HS}/archive_feasible_plan
        spec = importlib.util.spec_from_file_location("verify_plan", os.path.join(HERE, "verify_plan.py"))
        V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
        V.HS = tmp
        plan = fwd = width = None
        for w in WIDTHS:
            plan, fwd = V.check("survey", text, w)
            width = w
            print(f"constructor width {w}: plan value {plan}, forward-simulated value {fwd}")
            if plan == fwd and fwd > got:
                break
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    proved = plan == fwd and fwd is not None and fwd > got
    print(f"legal plan beats the program: {proved} (width {width}, {fwd} > {got})")
    ok &= proved and fwd == WANT_PLAN and edited == fwd
    print("RESULT:", "REPRODUCED" if ok else "MISMATCH",
          f"(program {got}, forward-verified plan {fwd}, edited program {edited}; no reference used)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
