#!/usr/bin/env python3
"""يبني الموقع كاملًا في مجلد مؤقت ببيانات موسوعة معيّنة (حقيقية أو اصطناعية)، من نسخة سابقة (قبل) أو من الملفات الحالية (بعد).
  python3 prepare_site.py --out DIR [--ref COMMIT] [--data DATA_DIR]
لا يكتب شيئًا داخل المستودع."""
import argparse, os, shutil, subprocess, sys, tempfile
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--ref'); ap.add_argument('--data')
A = ap.parse_args(); out = os.path.abspath(A.out)
if out.startswith(REPO + os.sep): sys.exit('مجلد المخرجات يجب أن يكون خارج المستودع')
tree = tempfile.mkdtemp(prefix='site-tree-', dir=os.path.dirname(out))
try:
    if A.ref: p1 = subprocess.Popen(['git', '-C', REPO, 'archive', A.ref, 'src', 'hadith-finder'], stdout=subprocess.PIPE)
    else:
        names = subprocess.run(['git', '-C', REPO, 'ls-files', '-co', '--exclude-standard', '-z', 'src', 'hadith-finder'], capture_output=True, check=True).stdout
        names = b'\0'.join(n for n in names.split(b'\0') if n and os.path.exists(os.path.join(REPO.encode(), n)))
        lst = os.path.join(tree, '.names'); open(lst, 'wb').write(names); p1 = subprocess.Popen(['tar', '-C', REPO, '--null', '-T', lst, '-cf', '-'], stdout=subprocess.PIPE)
    subprocess.run(['tar', '-x', '-C', tree], stdin=p1.stdout, check=True); p1.wait()
    data = os.path.join(tree, 'hadith-finder', 'data')
    if A.data:
        shutil.rmtree(data); shutil.copytree(A.data, data, ignore=shutil.ignore_patterns('probe.json'))
        tool = os.path.join(tree, 'hadith-finder', 'tools', 'build_index.mjs')
        if os.path.exists(tool): subprocess.run(['node', '--max-old-space-size=12000', tool], check=True)
    shutil.rmtree(out, ignore_errors=True)
    r = subprocess.run([sys.executable, os.path.join(tree, 'src', 'build.py'), out], capture_output=True, text=True, env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
    if r.returncode: sys.exit('فشل البناء:\n' + (r.stdout + r.stderr)[-3000:])
    print('site:', out, f"{sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs) / 1e6:.1f} MB")
finally: shutil.rmtree(tree, ignore_errors=True)
