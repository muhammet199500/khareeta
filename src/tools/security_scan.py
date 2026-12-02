# -*- coding: utf-8 -*-
"""Scan a folder (the published site, by default docs/) with the same rules the build uses.
Usage: python3 src/tools/security_scan.py [folder]   → exit code 1 and a list if anything is found."""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
sys.path.insert(0, SRC)
target = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, '..', 'docs'))
sys.argv = [sys.argv[0], '/tmp/_unused_out']          # build.py reads its output folder from argv
spec = importlib.util.spec_from_file_location('build', os.path.join(SRC, 'build.py'))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
b.security_check(target)
print('security scan: clean', target)
