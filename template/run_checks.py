#!/usr/bin/env python3
"""Run the package's own replay checker on this template folder.

    python3 -B run_checks.py all                 every folder under programs/ and controls/ here
    python3 -B run_checks.py capped-example      one folder
    python3 -B run_checks.py --list
    python3 -B run_checks.py --write-manifest    rewrite MANIFEST.sha256 after editing the template

This is not a new checker. It loads ../package/check.py, points its root at this folder and hands over the command
line, so a program folder here is checked exactly as a folder of the package is: its files against MANIFEST.sha256,
program.py on each witness against output.txt, edited.py against expected.txt, and the comparison value recomputed by
the "recompute:" line of expected.txt (here the exhaustive oracle of the synthetic task). --write-manifest is the
one addition: in the package the build writes the manifest; here you write it yourself after an edit.
"""
import hashlib, importlib.util, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(os.path.dirname(HERE), 'package', 'check.py')


def write_manifest():
    lines = []
    for root, dirs, files in os.walk(HERE):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d != '__pycache__')
        for f in sorted(files):
            if f == 'MANIFEST.sha256' or f.endswith('.pyc'):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, HERE).replace(os.sep, '/')
            lines.append(hashlib.sha256(open(p, 'rb').read()).hexdigest() + '  ' + rel)
    open(os.path.join(HERE, 'MANIFEST.sha256'), 'w', encoding='utf-8').write('\n'.join(sorted(lines, key=lambda l: l.split('  ', 1)[1])) + '\n')
    print(f'{len(lines)} files in MANIFEST.sha256')


def main():
    if sys.argv[1:] == ['--write-manifest']:
        write_manifest()
        return 0
    spec = importlib.util.spec_from_file_location('package_check', CHECK)
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    check.ROOT = HERE
    sys.argv[0] = CHECK
    return check.main()


if __name__ == '__main__':
    sys.exit(main())
