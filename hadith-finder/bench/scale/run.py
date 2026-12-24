#!/usr/bin/env python3
"""القياس كاملًا بأمر واحد: يولّد البيانات الاصطناعية، ويبني الموقع بها، ويقيس، ويكتب النتائج.
  قبل التغيير:  python3 hadith-finder/bench/scale/run.py --label before --ref 03d1f31 --tmp DIR
  بعد التغيير:  python3 hadith-finder/bench/scale/run.py --label after --tmp DIR
خيارات: --factors 1,10,100   --langs ar,tr (التركية تقاس عند ×1 و×10)   --cpu 4   --port 8840
عند ×100 لا تُبطَّأ الشبكة (تنزيل ملف واحد وحده يأخذ أكثر من ربع ساعة على 4G بطيء)، ويُحسب زمن التنزيل من الحجم."""
import argparse, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'results-scale')
ap = argparse.ArgumentParser(); ap.add_argument('--label', required=True); ap.add_argument('--ref'); ap.add_argument('--tmp', required=True); ap.add_argument('--factors', default='1,10,100'); ap.add_argument('--langs', default='ar,tr')
ap.add_argument('--cpu', default='4'); ap.add_argument('--port', default='8840'); ap.add_argument('--out'); ap.add_argument('--deadline', default='900'); A = ap.parse_args()
os.makedirs(A.tmp, exist_ok=True); out = os.path.join(A.out or OUT, A.label); os.makedirs(out, exist_ok=True)
run = lambda *c: subprocess.run(c, check=True)
for f in A.factors.split(','):
    sites = []
    for rev in ((1,) if f == '100' else (1, 2)):
        d = os.path.join(A.tmp, f'data-x{f}-r{rev}'); site = os.path.join(A.tmp, f'site-{A.label}-x{f}-r{rev}')
        if not os.path.exists(os.path.join(d, 'manifest.json')): run('node', os.path.join(HERE, 'make_hadith.mjs'), '--factor', f, '--rev', str(rev), '--out', d)
        if not os.path.exists(os.path.join(site, 'sw.js')): run(sys.executable, os.path.join(HERE, 'prepare_site.py'), '--data', d, '--out', site, *(['--ref', A.ref] if A.ref else []))
        sites.append(site)
    for lang in A.langs.split(','):
        if f == '100' and lang != 'ar': continue
        run(sys.executable, os.path.join(HERE, 'measure.py'), '--site', sites[0], '--probe', os.path.join(A.tmp, f'data-x{f}-r1', 'probe.json'), '--lang', lang, '--cpu', A.cpu, '--port', A.port, '--deadline', A.deadline, '--tmp', A.tmp,
            '--label', f'{A.label} x{f}', '--out', os.path.join(out, f'x{f}-{lang}.json'), *(['--site2', sites[1]] if len(sites) > 1 else []), *(['--net', 'fast', '--steps', 'visit'] if f == '100' else []))
print('النتائج في', os.path.abspath(out))
