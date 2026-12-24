#!/usr/bin/env python3
"""ميزانيات الأداء: يبني الموقع كما هو، وموقعًا مصنوعًا فيه نحو 100 درس، وموقعًا فيه سنة من الواجبات، ويقيسها، ويخرج بخطأ إن جاوز رقم حدّه.

    python3 tests/perf/check_budgets.py                 # نحو دقيقة ونصف، ولا يكتب شيئًا في المستودع
    python3 tests/perf/check_budgets.py --prove         # ثم يفسد الموقع عمدًا ويتأكد أن الفحص يكشفه (نصف دقيقة أخرى)
    python3 tests/perf/check_budgets.py --work /tmp/b   # يبقي المواقع المبنية في هذا المجلد (تُبنى من جديد كل مرة)

الحدود في budgets.json، ومعناها في README.md. وكلها أرقام لا تتغيّر بسرعة الجهاز: بايتات وطلبات وعناصر وقفزات،
وزمن البحث منسوبًا إلى الخوارزمية القديمة على الجهاز نفسه.
"""
import argparse, concurrent.futures, gzip, json, os, re, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from server import Server, NETS                                          # noqa: E402
from measure import Lab, PAGES                                           # noqa: E402

GROWN = 100                                  # دروس الموقع المكبَّر، مهما كان عدد دروس اليوم
VISIT = ['home', 'homeTr', 'lesson', 'text', 'quiz', 'map', 'cards', 'quizAll', 'tasks']
NO_FONTS = {'assets/fonts.css': lambda _: b''}   # الصفحة بخط الجهاز وحده: فما قفز فيها قفز لمحتوى تأخّر، لا لتبديل الخط
node = lambda *a: json.loads(subprocess.run(['node', *a], capture_output=True, text=True, check=True).stdout)

def make(work, name, *args):
    d = f'{work}/{name}'
    r = subprocess.run([sys.executable, f'{REPO}/tests/scale/make_site.py', '--no-media', '--out', d, *map(str, args)], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'تعذّر بناء {name}:\n{r.stdout[-1500:]}{r.stderr[-3000:]}')
    return d

def sites(work):
    """موقع اليوم، والموقع نفسه وقد صار نحو 100 درس، وموقع اليوم وفيه 52 أسبوعًا من الواجبات"""
    one = make(work, 'today'); return one, make(work, 'grown', '--factor', max(2, -(-GROWN // info(one)['lessons']))), make(work, 'year', '--weeks', 52)

def visit(site, pages, spoil=None):
    """أول زيارة لكل صفحة في متصفح حقيقي، على شبكة بطيئة: طلباتها وبايتاتها وعناصرها وقفزاتها. spoil: ملفات مُفسدة عمدًا.
       أغلفة السلاسل تُعدّ وحدها (covers): كل إصدار من المتصفح يقرر كم غلافًا قريبًا يُنزَّل مبكرًا، فلو دخلت في الحجم لاختلف الرقم بلا سبب.
       ولا يُعدّ ما يطلبه المتصفح من نفسه قبل أن يضغط القارئ (speculationrules): يقرره حسب انشغال الجهاز، فيختلف من تشغيل إلى آخر"""
    lab = Lab(site, 'slow4g'); srv = Server(site, NETS['slow4g']).start(); out = {}
    if spoil: srv.overlay.update({p: f(srv.body(p)) for p, f in spoil.items()})
    try:
        for n in pages:
            ctx = lab.context(srv); page, cdp = lab.page(ctx); i = srv.mark(); lab.open(page, srv, PAGES[n]); v = lab.vitals(page, cdp, srv, i); ctx.close()
            log = [x for x in srv.log[i:] if not x['sw']]; cov = [x for x in log if 'assets/home/cov-' in x['path']]; out_of = cov + [x for x in log if x['ahead']]
            v['covers'] = len(cov); v['requests'] -= len(out_of); v['bytes'] -= sum(x['bytes'] for x in out_of)
            if v['errors']: raise SystemExit(f'خطأ في صفحة {n}: {v["errors"][0]}')
            out[n] = v
        assert not lab.leaks, lab.leaks[:3]
    finally: lab.close(); srv.stop()
    return out

gz = lambda site, f: len(gzip.compress(open(f'{site}/{f}', 'rb').read(), 6, mtime=0))
info = lambda d: json.load(open(f'{d}/site.json', encoding='utf-8'))

def measure(one, big, year):
    """{اسم الرقم: قيمته} لكل ما له حد في budgets.json"""
    m = {}; added = info(big)['lessons'] - info(one)['lessons']
    a, b = f'{one}/site', f'{big}/site'
    with concurrent.futures.ThreadPoolExecutor(3) as pool: A, B, still = pool.map(lambda x: visit(*x), [(a, VISIT), (b, VISIT), (b, VISIT, NO_FONTS)])
    for n in VISIT:
        m[f'today.{n}.requests'], m[f'today.{n}.kb'] = A[n]['requests'], A[n]['bytes'] / 1000
        m[f'grown.{n}.dom'], m[f'today.{n}.cls'], m[f'late.{n}.cls'] = B[n]['dom'], max(A[n]['cls'], B[n]['cls']), still[n]['cls']
        m[f'grown.{n}.extraRequests'] = B[n]['requests'] - A[n]['requests']
        m[f'perLesson.{n}.bytes'] = (B[n]['bytes'] - A[n]['bytes']) / added
    for n in ('home', 'homeTr'): m[f'grown.{n}.covers'] = B[n]['covers']
    for p in ('search.json', 'tr/search.json', 'sw.js'): m[f'perLesson.{p}.bytes'] = (gz(b, p) - gz(a, p)) / added
    for lang in ('ar', 'tr'):
        x, y = (node(f'{HERE}/sw_sim.mjs', s, lang)[0] for s in (a, b))
        m[f'today.background.{lang}.files'], m[f'grown.background.{lang}.files'] = x['savedFiles'], y['savedFiles']
        m[f'today.background.{lang}.mb'], m[f'grown.background.{lang}.mb'] = x['background']['bytes'] / 1e6, y['background']['bytes'] / 1e6
    rev = json.loads(re.search(r'const REV = (\{.*?\});', open(f'{a}/sw.js', encoding='utf-8').read(), re.S).group(1)); per = {}
    for p in rev:
        k = re.match(r'(tr/)?([lf]\d+)/', p)
        if k: per[k.group(0)] = per.get(k.group(0), 1) + 1                  # +1: غلاف الدرس
    m['today.filesPerLesson'] = max(per.values())
    m['year.tasks.json.kb'] = gz(f'{year}/site', 'tasks.json') / 1000
    m['year.home.extraKb'] = (gz(f'{year}/site', 'index.html') - gz(a, 'index.html')) / 1000
    s = node(f'{HERE}/search_time.mjs', b); m['grown.search.timesFaster'] = min(s['ar']['timesFaster'], s['tr']['timesFaster'])
    return m

def judge(m, limits):
    """الأسطر التي جاوزت حدّها. الحد أقصى، إلا timesFaster فهو أدنى"""
    over = []
    for k, lim in limits.items():
        v = m.get(k); low = k.endswith('timesFaster')
        if v is None: over.append((k, 'لم يُقَس', lim)); continue
        if (v < lim) if low else (v > lim): over.append((k, round(v, 4), lim))
    return over

def show(m, limits):
    for k, lim in limits.items(): print(f'  {k:34s} {m.get(k, float("nan")):>10.4g}   الحد {lim:g}')
    for k in m:
        if k not in limits: print(f'  {k:34s} {m[k]:>10.4g}   بلا حد')

def prove(one, big, limits):
    """أخطاء تُصنع عمدًا، ثلاثة منها كانت في الموقع قبل المعالجة: يجب أن يكشف الفحص كل واحد منها"""
    a, b = f'{one}/site', f'{big}/site'; added = info(big)['lessons'] - info(one)['lessons']; missed = 0
    def swap(old, new, regex=False):
        def f(t):
            n = len(re.findall(old, t, re.S)) if regex else t.count(old); assert n == 1, f'تغيّرت الصفحة فلم يعد الإفساد يصيبها: {old[:40]} ({n})'
            return re.sub(old, lambda _: new, t, flags=re.S) if regex else t.replace(old, new)
        return f
    whole = swap(b'<script id="quizData">', b'<script src="../data.js"></script><script id="quizData">'); late = swap(rb'homeCard\(window\.__wk = .*?\); \}\)\(\)</script>', b'})()</script>', regex=True)
    q = [visit(s, ['quiz'], {'l1/quiz.html': whole})['quiz']['bytes'] for s in (a, b)]
    cases = [('صفحة الاختبار تنزّل بيانات الدروس كلها', 'perLesson.quiz.bytes', (q[1] - q[0]) / added),
             ('بطاقة الواجب تظهر بعد طلب الشبكة فتقفز الرئيسية', 'late.home.cls', visit(a, ['home'], {'index.html': late, **NO_FONTS})['home']['cls']),
             ('المكتبة المكبَّرة كلها تُحفظ في الهاتف', 'grown.background.ar.files', all_saved(b)),
             ('الرئيسية تنزّل مسبقًا ما لم يطلبه القارئ (link rel=prefetch)', 'today.home.kb', visit(a, ['home'], {'index.html': swap(b'</head>', b'<link rel="prefetch" href="search.json"><link rel="prefetch" href="tr/search.json"></head>')})['home']['bytes'] / 1000)]
    for name, k, v in cases:
        over = judge({k: v}, {k: limits[k]}); missed += not over
        print(f'  {"✓ كُشف" if over else "✗ لم يُكشف"}: {name} · {k} = {v:.4g} والحد {limits[k]:g}')
    return missed

def all_saved(site):
    """عدد الملفات لو أُلغي حد الحفظ في الخلفية (AUTO)"""
    p = f'{site}/sw.js'; s = open(p, encoding='utf-8').read(); assert s.count('const AUTO = ') == 1
    with tempfile.TemporaryDirectory() as t:
        for f in os.listdir(site):
            if f != 'sw.js': os.symlink(f'{site}/{f}', f'{t}/{f}')
        with open(f'{t}/sw.js', 'w', encoding='utf-8') as w: w.write(re.sub(r'const AUTO = \d+', 'const AUTO = 1e9', s))
        return node(f'{HERE}/sw_sim.mjs', t, 'ar')[0]['savedFiles']

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--work', help='مجلد خارج المستودع للمواقع المبنية (وإلا فمجلد مؤقت يُحذف)')
    ap.add_argument('--prove', action='store_true', help='بعد الفحص: يفسد الموقع عمدًا ويتأكد أن الفحص يكشفه'); a = ap.parse_args(); t = time.time()
    limits = {k: v for k, v in json.load(open(f'{HERE}/budgets.json', encoding='utf-8')).items() if not k.startswith('_')}
    with tempfile.TemporaryDirectory(prefix='perf-') as tmp:
        one, big, year = sites(os.path.realpath(a.work or tmp)); m = measure(one, big, year); show(m, limits); over = judge(m, limits)
        for k, v, lim in over: print(f'✗ {k}: {v} والحد {lim}')
        missed = prove(one, big, limits) if a.prove else 0
    print('✓ كل الأرقام ضمن الحدود' if not over else f'✗ {len(over)} خارج الحد', *([] if not a.prove else ['✓ والفحص يكشف الأخطاء الأربعة المصنوعة' if not missed else f'✗ {missed} خطأ لم يكشفه الفحص']), f'{time.time() - t:.0f} ث', sep=' · ')
    sys.exit(1 if over or missed else 0)

if __name__ == '__main__': main()
