#!/usr/bin/env python3
"""هل تغيّر شكل أي صفحة؟ يبني الموقع كما كان في نسخة سابقة وكما هو في هذا المجلد، ويصوّر كل الصفحات في النسختين
(هاتف، وحاسوب، ووضع داكن)، ثم يقارن كل صورتين نقطةً نقطة:
  python3 tests/visual/run.py [--ref origin/main] [--modes phone,desktop,dark] [--only تعبير] [--out مجلد]
يخرج برمز 1 إن اختلفت صفحة أو نقصت، ويضع صورة الفرق (قبل | بعد) في مجلد diff. وصفحة جديدة لا مقابل لها ليست خطأ.
محاكاة لحجم الشاشة في Chromium، لا هاتف حقيقي. يحتاج: playwright لـ node، وPillow وnumpy."""
import argparse, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from sites import build, build_ref
A = argparse.ArgumentParser(); A.add_argument('--ref', default='origin/main'); A.add_argument('--modes', default='phone,desktop,dark'); A.add_argument('--only', default='')
A.add_argument('--out'); A.add_argument('--port', type=int, default=8770); A.add_argument('--jobs', type=int, default=2); A = A.parse_args()


def shoot(site, out, only):
    """كل عملية تصوّر حصتها من الصفحات. only: {الوضع: صفحاته} أو تعبير واحد لكل الأوضاع"""
    for mode in A.modes.split(','):
        rx = only.get(mode) if isinstance(only, dict) else only
        if rx is None: continue
        jobs = [subprocess.Popen(['node', os.path.join(HERE, 'shoot.mjs'), site, out, str(A.port + k), mode],
                                 env={**os.environ, 'SHARD': f'{k}/{A.jobs}', 'ONLY': rx}) for k in range(A.jobs)]
        if any([j.wait() for j in jobs]): sys.exit('تعذّر تصوير بعض الصفحات (الأسباب أعلاه)')


def differ(p, q):
    """لا شيء إن تطابقت الصورتان، وإلا (وصف الفرق، أين يبدأ، الصورتان)"""
    x, y = Image.open(p).convert('RGB'), Image.open(q).convert('RGB')
    if x.size != y.size: return f'تغيّر طول الصفحة: {x.size[1]} ثم {y.size[1]}', 0, x, y
    d = np.abs(np.asarray(x, np.int16) - np.asarray(y, np.int16)).max(axis=2) > 12
    if not d.any(): return None
    ys, xs = np.where(d); return f'{int(d.sum())} نقطة، x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}', int(ys.min()), x, y


def find(names, rounds):
    """ما لا تتطابق فيه أي صورة «قبل» مع أي صورة «بعد» من كل الجولات"""
    left = {}
    for name in names:
        shots = [[p for r in range(1, rounds + 1) if os.path.exists(p := os.path.join(out, f'{side}-{r}', name))] for side in ('before', 'after')]
        if not shots[1]: left[name] = ('لم تعد موجودة', 0, None, None); continue
        got = None
        for p in shots[0]:
            for q in shots[1]:
                got = differ(p, q)
                if got is None: break
            if got is None: break
        if got: left[name] = got
    return left


out = os.path.abspath(A.out or tempfile.mkdtemp(prefix='visual-')); os.makedirs(out, exist_ok=True)
if not build_ref(A.ref, os.path.join(out, 'site-before')): sys.exit(f'النسخة {A.ref} ليست في هذا المستودع')
build(os.path.join(out, 'site-after'))
names, left = None, None
# حواف الحروف قد تختلف نقاطها من تشغيل إلى آخر للموقع نفسه: ما اختلف يُصوَّر من جديد في النسختين، ولا يُعدّ مختلفًا إلا إن بقي مختلفًا كل مرة
for r in range(1, 4):
    only = A.only or '.' if left is None else {m: '^(' + '|'.join(re.escape(n.split(os.sep, 1)[1][:-4].replace('__', '/')) for n in left if n.startswith(m + os.sep)) + ')$'
                                              for m in {n.split(os.sep, 1)[0] for n in left}}
    for side in ('before', 'after'): shoot(os.path.join(out, 'site-' + side), os.path.join(out, f'{side}-{r}'), only)
    if names is None: names = [os.path.relpath(os.path.join(dp, f), os.path.join(out, 'before-1')) for dp, _, fs in os.walk(os.path.join(out, 'before-1')) for f in sorted(fs)]
    left = find(left or names, r)
    if not left: break
print(f'{"✓" if not left else "✗"} متطابقة {len(names) - len(left)} · مختلفة {len(left)}')
for n, (why, top, x, y) in sorted(left.items()):
    print('  ', n[:-4].replace('__', '/'), '|', why)
    if x is None: continue
    top = max(0, top - 40); h = min(max(x.size[1], y.size[1]) - top, 1400); im = Image.new('RGB', (x.size[0] + y.size[0] + 12, h), (200, 0, 0))
    im.paste(x.crop((0, top, x.size[0], top + h)), (0, 0)); im.paste(y.crop((0, top, y.size[0], top + h)), (x.size[0] + 12, 0))
    os.makedirs(os.path.join(out, 'diff'), exist_ok=True); im.save(os.path.join(out, 'diff', n.replace(os.sep, '__')))
print('الصور في', out); sys.exit(bool(left))
