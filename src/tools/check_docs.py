#!/usr/bin/env python3
"""هل الموقع المنشور (docs/) هو نفسه ما يولّده المصدر (src/) الآن؟

    python3 src/tools/check_docs.py

يبني الموقع في مجلد مؤقت ويقارنه بـ docs/ ملفًا ملفًا. يفشل إن اختلف ملف أو نقص أو زاد، فيُعرف أن أحدًا
عدّل docs/ بيده، أو عدّل المصدر ونسي البناء. الفيديوهات وصورها تُرفع إلى docs/media/ يدويًا، فلا تُحسب زائدة.
لا يغيّر شيئًا في المستودع."""
import filecmp, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs')

def by_hand(f):
    return f.startswith('media/news/') or (f.startswith('media/') and f.endswith('.mp4'))

def files(top):
    return {os.path.relpath(os.path.join(r, f), top).replace(os.sep, '/') for r, _, fs in os.walk(top) for f in fs}

with tempfile.TemporaryDirectory() as tmp:
    b = subprocess.run([sys.executable, os.path.join(ROOT, 'src', 'build.py'), tmp], capture_output=True, text=True)
    if b.returncode:
        sys.exit('✗ فشل البناء:\n' + (b.stdout + b.stderr)[-2000:])
    new, old = files(tmp), files(DOCS)
    bad = [('ينقص المنشور', f) for f in sorted(new - old)]
    bad += [('زائد في المنشور', f) for f in sorted(old - new) if not by_hand(f)]
    bad += [('يختلف عن المصدر', f) for f in sorted(new & old) if not filecmp.cmp(os.path.join(tmp, f), os.path.join(DOCS, f), shallow=False)]

for why, f in bad[:40]:
    print(f'✗ {why}: {f}')
if bad:
    sys.exit(f'✗ {len(bad)} ملفًا لا يطابق المصدر. شغّل: python3 src/build.py ثم احفظ docs/ مع المصدر.')
print(f'✓ الموقع المنشور يطابق مصدره ({len(new)} ملفًا).')
