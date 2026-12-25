#!/usr/bin/env python3
"""يقيس أداء الموقع المبني في متصفح حقيقي بظروف ثابتة، ويكتب النتائج JSON.

    # الأمر الواحد الكامل: يولّد المواقع ×1 و×10 و×100 (إن لم تكن موجودة) ويقيسها كلها
    python3 tests/perf/measure.py --work /tmp/scale --factors 1,10,100 --out tests/perf/results/after

    # «قبل»: المواقع نفسها من نسخة أقدم للمستودع (git worktree add /tmp/old <commit>)، بالأداة نفسها والظروف نفسها
    python3 tests/perf/measure.py --repo /tmp/old --work /tmp/scale-old --factors 1,10,100 --out tests/perf/results/before

    # جزء واحد من موقع واحد
    python3 tests/perf/measure.py --site /tmp/scale/x10/site --label x10 --parts search --out /tmp/r

الظروف (كما في الجولة الأولى من PERF-001): Chromium بمقاس هاتف، المعالج أبطأ ×4، شبكة 4G بطيئة (1.6 ميجابت/ث و150 مللي ثانية)،
وخادم محلي يحاكي GitHub Pages. الوسيط من عدة مرات. وكل طلب إلى خارج الجهاز محظور.
التاريخ في الصفحات مثبَّت على وسط آخر أسبوع في tasks.json، فلا تتغيّر النتيجة بتغيّر يوم القياس.

الأجزاء: static أحجام الملفات · sw عامل الخدمة بمحاكاة Node · first أول زيارة لكل صفحة · repeat زيارة ثانية · nav التنقل داخل الموقع
         search البحث في الرئيسية · update نشر ملف واحد · warm الحفظ الهادئ في متصفح حقيقي
"""
import argparse, gzip, json, os, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from server import Server, NETS, TEXT                                    # noqa: E402

PAGES = {'home': 'index.html', 'homeTr': 'tr/index.html', 'series': 'la-ilaha.html', 'lesson': 'l1/index.html', 'text': 'l1/text.html', 'slides': 'l1/slides.html',
         'quiz': 'l1/quiz.html', 'map': 'map.html#l1', 'qa': 'l1/qa.html', 'cards': 'cards.html', 'quizAll': 'quiz-all.html', 'tasks': 'tasks.html'}
PARTS = ['static', 'sw', 'first', 'repeat', 'nav', 'search', 'update', 'warm']
CPU = 4
# كل اسم غير محلي لا يُحلّ، ولا وسيط: لا يخرج من المتصفح طلب واحد (يشمل طلبات عامل الخدمة)
ARGS = ['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost , EXCLUDE 127.0.0.1', '--no-proxy-server', '--disable-background-networking',
        '--disable-component-update', '--disable-default-apps', '--no-first-run', '--autoplay-policy=no-user-gesture-required']

PROBE = '''(() => {
  if (window.top !== window) return;
  try { localStorage.setItem('tvh_w', '{"k":"test"}'); localStorage.setItem('tvh_wknote', '%(note)s'); } catch (e) {}
  const D = Date, off = D.parse('%(day)sT10:00:00') - D.now();                      /* يوم ثابت داخل أسبوع الواجب */
  window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(D.now() + off); } static now() { return D.now() + off; } };
  let seed = %(seed)d; Math.random = () => (seed = seed * 16807 %% 2147483647) / 2147483647;                /* البطاقات والأسئلة تُخلط: الترتيب نفسه كل مرة */
  const P = window.__perf = { fcp: 0, lcp: 0, lcpEl: '', cls: 0, shifts: [], long: [], ev: [], realNow: () => D.now() };
  const ob = (type, fn, o) => { try { new PerformanceObserver(l => l.getEntries().forEach(fn)).observe(Object.assign({ type, buffered: true }, o)); } catch (e) {} };
  const nm = n => !n ? '' : (n.nodeType === 1 ? n.tagName.toLowerCase() + (n.id ? '#' + n.id : '') + (typeof n.className === 'string' && n.className ? '.' + n.className.trim().split(/\\s+/).slice(0, 2).join('.') : '') : '#text');
  ob('paint', e => { if (e.name === 'first-contentful-paint') P.fcp = e.startTime; });
  ob('largest-contentful-paint', e => { P.lcp = e.startTime; P.lcpEl = nm(e.element) || e.url || ''; });
  let win = 0, first = 0, last = 0;
  ob('layout-shift', e => { if (e.hadRecentInput) return;
    if (win && e.startTime - last < 1000 && e.startTime - first < 5000) win += e.value; else { win = e.value; first = e.startTime; }
    last = e.startTime; P.cls = Math.max(P.cls, win);
    P.shifts.push({ t: Math.round(e.startTime), v: +e.value.toFixed(4), who: (e.sources || []).map(s => nm(s.node)).slice(0, 5) }); });
  ob('longtask', e => P.long.push([Math.round(e.startTime), Math.round(e.duration)]));
  ob('event', e => { if (e.interactionId) P.ev.push([e.name, Math.round(e.startTime), Math.round(e.duration)]); }, { durationThreshold: 16 });
})();'''


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 4) if xs else None

def merge(runs):
    """وسيط كل رقم على حدة، وأصغر قيمة وأكبرها لزمن الظهور"""
    out = {}
    for k in runs[0]:
        v = [r[k] for r in runs]
        out[k] = med(v) if all(isinstance(x, (int, float)) and not isinstance(x, bool) or x is None for x in v) else v[-1]
    out['runs'] = len(runs)
    if 'lcp' in out: out['lcpRange'] = [min(r['lcp'] for r in runs), max(r['lcp'] for r in runs)]
    return out

def task_day(site):
    """وسط آخر أسبوع في ملف الواجبات: اليوم الذي تراه الصفحات أثناء القياس"""
    try:
        weeks = [w for w in json.load(open(f'{site}/tasks.json', encoding='utf-8'))['weeks'] if w.get('days')]
        days = sorted(d['date'] for d in max(weeks, key=lambda w: w['days'][0]['date'])['days'])
        return days[len(days) // 2], days[0]
    except Exception: return '2026-01-01', '2026-01-01'


class Lab:
    def __init__(self, site, net, cpu=CPU, headed=False):
        from playwright.sync_api import sync_playwright
        self.site = site; self.net = net; self.cpu = cpu
        self.pw = sync_playwright().start()
        exe = '/usr/bin/google-chrome'
        self.browser = self.pw.chromium.launch(headless=not headed, args=ARGS, **({'executable_path': exe} if os.path.exists(exe) else {}))
        self.day, first = task_day(site)
        self.probe = PROBE % dict(day=self.day, note=f'{first}|{self.day}', seed=20261)
        self.leaks = []

    def close(self): self.browser.close(); self.pw.stop()

    def context(self, server):
        c = self.browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ar', timezone_id='Europe/Istanbul',
                                     reduced_motion='no-preference', color_scheme='light')
        c.add_init_script(self.probe)
        c.on('requestfinished', lambda r: None if r.url.startswith((server.url, 'data:', 'blob:')) else self.leaks.append(r.url))
        return c

    def page(self, ctx, cpu=None):
        p = ctx.new_page(); cdp = ctx.new_cdp_session(p); cpu = cpu or self.cpu
        if cpu > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': cpu})
        p.errors = []; p.on('pageerror', lambda e: p.errors.append(str(e)))
        return p, cdp

    def heap(self, cdp):
        cdp.send('HeapProfiler.enable'); cdp.send('HeapProfiler.collectGarbage')
        return cdp.send('Runtime.getHeapUsage')['usedSize']

    def vitals(self, page, cdp, server, mark):
        m = page.evaluate('''() => { const P = __perf, n = performance.getEntriesByType('navigation')[0];
            const blk = P.long.filter(l => l[0] + l[1] > P.fcp).reduce((a, l) => a + Math.max(0, l[1] - 50), 0);
            return { fcp: Math.round(P.fcp), lcp: Math.round(P.lcp), lcpEl: P.lcpEl, cls: +P.cls.toFixed(4), shifts: P.shifts, load: Math.round(n.loadEventEnd),
                     longTasks: P.long.length, longMs: P.long.reduce((a, l) => a + l[1], 0), blockMs: blk, dom: document.getElementsByTagName('*').length } }''')
        net = server.since(mark, sw=False); m['requests'], m['bytes'] = net['requests'], net['bytes']
        sw = server.since(mark, sw=True); m['swRequests'], m['swBytes'] = sw['requests'], sw['bytes']
        m['heap'] = self.heap(cdp); m['errors'] = list(page.errors)
        return m

    def open(self, page, server, path):
        """يفتح الصفحة وينتظر اكتمالها وهدوء الشبكة (قبل أن يبدأ الحفظ الهادئ بعد 6 ثوانٍ من الاكتمال)"""
        page.goto(server.url + path, wait_until='load', timeout=120000)
        t = time.time(); server.idle(quiet=.8, limit=4.5); page.wait_for_timeout(max(0, 300 - (time.time() - t) * 1000))


# ------------------------------------------------------------------ الأجزاء
def part_static(site, a):
    """أحجام الملفات على القرص: خام، وبعد الضغط كما تصل إلى الهاتف"""
    out = {'files': {}, 'library': {}}
    def size(rel):
        b = open(f'{site}/{rel}', 'rb').read()
        return len(b), (len(gzip.compress(b, 6, mtime=0)) if os.path.splitext(rel)[1] in TEXT else len(b))
    all_ = []
    for dp, _, fn in os.walk(site):
        for f in fn: all_.append(os.path.relpath(os.path.join(dp, f), site).replace(os.sep, '/'))
    watch = ['index.html', 'tr/index.html', 'search.json', 'tr/search.json', 'tasks.json', 'data.js', 'tr/data_tr.js', 'map.html', 'cards.html', 'quiz-all.html', 'tasks.html',
             'sw.js', 'l1/index.html', 'l1/text.html', 'l1/slides.html', 'l1/qa.html', 'l1/quiz.html', 'l1/map.js', 'assets/site.js', 'assets/site.css']
    for f in watch:
        if f in all_: r, z = size(f); out['files'][f] = dict(raw=r, gz=z)
    out['fileCount'] = len(all_)
    return out

def part_sw(site, a):
    """كم ينزّل عامل الخدمة عند التثبيت وفي الخلفية (محاكاة تشغّل sw.js الحقيقي)"""
    r = {}
    for lang in ('ar', 'tr'):
        x = json.loads(subprocess.run(['node', f'{HERE}/sw_sim.mjs', site, lang], capture_output=True, text=True, check=True).stdout)[0]
        r[lang] = x
    return r

def part_first(site, a):
    lab = Lab(site, a.net); out = {}
    srv = Server(site, NETS[a.net]).start()
    try:
        for name in a.pages:
            runs = []
            for _ in range(a.runs):
                ctx = lab.context(srv); page, cdp = lab.page(ctx); i = srv.mark()
                lab.open(page, srv, PAGES[name]); runs.append(lab.vitals(page, cdp, srv, i)); ctx.close()
            out[name] = merge(runs); say(name, out[name])
        assert not lab.leaks, lab.leaks[:3]
    finally: lab.close(); srv.stop()
    return out

def part_repeat(site, a):
    """زيارة ثانية بعد أن تولّى عامل الخدمة: ما ينزل وكم يظهر"""
    lab = Lab(site, a.net); srv = Server(site, NETS['none']).start(); out = {}
    try:
        ctx = lab.context(srv); page, cdp = lab.page(ctx, 1)
        for n in ('home', 'text', 'quiz', 'map', 'tasks'): page.goto(srv.url + PAGES[n], wait_until='load')
        page.wait_for_function('navigator.serviceWorker.controller'); page.goto(srv.url + PAGES['home'], wait_until='load')
        for n in ('text', 'quiz', 'map', 'tasks', 'home'): page.goto(srv.url + PAGES[n], wait_until='load'); srv.idle(.5, 5)
        page.close(); srv.set_net(NETS[a.net])
        for n in ('home', 'text', 'quiz', 'map', 'tasks'):
            runs = []
            for _ in range(a.runs):
                page, cdp = lab.page(ctx); i = srv.mark(); lab.open(page, srv, PAGES[n]); runs.append(lab.vitals(page, cdp, srv, i)); page.close()
            out[n] = merge(runs); say('repeat ' + n, out[n])
        ctx.close()
    finally: lab.close(); srv.stop()
    return out

def part_nav(site, a):
    """من الضغط على الرابط إلى ظهور الصفحة التالية، وعامل الخدمة يعمل والصفحة لم تُحفظ بعد"""
    lab = Lab(site, a.net); srv = Server(site, NETS[a.net]).start(); runs = []
    steps = [('home→series', '.scard.live h3 a[href="la-ilaha.html"]'), ('series→lesson', 'a.pill[href="l1/index.html"]'), ('lesson→text', 'a[href="text.html"]'), ('text→quiz', None)]
    try:
        for _ in range(a.runs):
            ctx = lab.context(srv); page, cdp = lab.page(ctx); r = {}
            lab.open(page, srv, PAGES['home']); page.wait_for_function('navigator.serviceWorker.controller', timeout=60000); srv.idle(.6, 5)
            for name, sel in steps:
                t0 = page.evaluate('__perf.realNow()')
                if sel: page.evaluate('s => { const a = document.querySelector(s); a.click(); }', sel)
                else: page.evaluate('() => { location.href = "quiz.html"; }')
                page.wait_for_function('t => performance.timeOrigin > t - 5 && __perf.fcp > 0', arg=t0, timeout=60000, polling=30)
                r[name] = round(page.evaluate('performance.timeOrigin + __perf.fcp') - t0); srv.idle(.6, 6)
            runs.append(r); ctx.close()
        out = merge(runs); say('nav', out)
    finally: lab.close(); srv.stop()
    return out

QUERIES = {'ar': ['الطاغوت', 'عبادة الله', 'الوضوء من', 'ما', 'لا يوجد هذا'], 'tr': ['İbadet', 'abdest alma', 'su']}
def part_search(site, a):
    """الكتابة في مربع البحث حرفًا حرفًا بلوحة مفاتيح حقيقية (المتصفح يقيس زمن كل ضغطة حتى ظهور أثرها)"""
    lab = Lab(site, a.net); srv = Server(site, NETS[a.net]).start(); out = {}
    try:
        for lang, home in (('ar', 'home'), ('tr', 'homeTr')):
            runs = []
            for _ in range(max(1, min(a.runs, 3))):
                ctx = lab.context(srv); page, cdp = lab.page(ctx); lab.open(page, srv, PAGES[home]); h0 = lab.heap(cdp); i = srv.mark()
                page.evaluate('''() => { const b = document.getElementById('inBand'), c = document.getElementById('inCount'); window.__hit = 0;
                    new MutationObserver(() => { if (!b.hidden && !window.__hit) window.__hit = performance.now(); }).observe(b, { attributes: true, childList: true, subtree: true }); }''')
                page.focus('#libQ'); w = QUERIES[lang][0]
                t0 = page.evaluate('() => { __perf.ev.length = 0; __perf.long.length = 0; return performance.now(); }')
                for ch in w[:2]: page.keyboard.type(ch); page.wait_for_timeout(130)
                page.wait_for_function('window.__hit > 0', timeout=120000, polling=50); firstMs = round(page.evaluate('window.__hit') - t0)
                net = srv.since(i); srv.idle(.5, 8); page.wait_for_timeout(1500)
                loadLong = page.evaluate('() => Math.max(0, ...__perf.long.map(l => l[1]))')
                # بعد أن حُمّل الفهرس: كل ضغطة على حدة
                keys = []; hits = {}
                for q in QUERIES[lang]:
                    page.evaluate('() => { const q = document.getElementById("libQ"); q.value = ""; q.dispatchEvent(new Event("input", { bubbles: true })); }'); page.wait_for_timeout(300)
                    page.evaluate('() => { __perf.ev.length = 0; __perf.long.length = 0; }')
                    for ch in q: page.keyboard.type(ch); page.wait_for_timeout(180)
                    page.wait_for_timeout(700)
                    r = page.evaluate('() => ({ ev: __perf.ev, long: __perf.long, n: document.getElementById("inBand").hidden ? "" : document.getElementById("inCount").textContent })')
                    by = {}
                    for _n, st, d in r['ev']: by[st] = max(by.get(st, 0), d)
                    keys += list(by.values()) or [16]; hits[q] = r['n']
                    if max(keys) > 3000: break                              # بطء بيّن: لا داعي لإكمال بقية الكلمات
                keys.sort()
                runs.append(dict(indexBytes=net['bytes'], indexRequests=net['requests'], firstResultsMs=firstMs, loadLongestTask=loadLong, keyMedian=med(keys), keyP98=keys[min(len(keys) - 1, int(len(keys) * .98))], keyMax=keys[-1],
                                 heapBefore=h0, heapAfter=lab.heap(cdp), hits=hits, errors=list(page.errors)))
                ctx.close()
                if keys[-1] > 1000: break                                   # تكفي مرة واحدة
            out[lang] = merge(runs); say('search ' + lang, out[lang])
    finally: lab.close(); srv.stop()
    return out

SW_VERSION = '''async () => { const c = await caches.open('wt-data'), r = await c.match(new URL('__sw_meta.json', document.querySelector('link[rel=manifest]').href).href);
    const g = await navigator.serviceWorker.getRegistration(); return g && !g.installing && !g.waiting && r ? (await r.json()).version : '' }'''

def wait_version(page, ver, limit=60):
    """ينتظر حتى تتولى نسخة ver من عامل الخدمة"""
    end = time.time() + limit
    while time.time() < end:
        if page.evaluate(SW_VERSION) == ver: return True
        page.wait_for_timeout(150)
    return False

def part_update(site, a):
    """نُشر تعديل في درس واحد: ما الذي ينزل عند طالب محفوظة عنده المكتبة (من فتح صفحة حتى تتولى النسخة الجديدة، ثم فتح الدرس المعدَّل)"""
    lab = Lab(site, 'none', cpu=1); srv = Server(site, NETS['none']).start()
    try:
        ctx = lab.context(srv); page, cdp = lab.page(ctx, 1); page.goto(srv.url + 'index.html', wait_until='load'); page.wait_for_function('navigator.serviceWorker.controller')
        for f in ('l1/text.html', 'l1/index.html'): page.goto(srv.url + f, wait_until='load'); srv.idle(.6, 4)
        b = srv.body('l1/text.html'); ver = srv.publish({'l1/text.html': b.replace(b'</main>', b'<!-- edit --></main>', 1)}); i = srv.mark(); t0 = time.time()
        page.goto(srv.url + 'l1/index.html', wait_until='load'); took = wait_version(page, ver); sec = time.time() - t0; u = srv.since(i)
        page.goto(srv.url + 'l1/text.html', wait_until='load'); srv.idle(.5, 3); t = srv.since(i)
        out = dict(newVersionTookOver=took, afterMs=round(sec * 1000), requests=u['requests'], bytes=u['bytes'], full=u['full'], files=sorted({x['path'] for x in srv.log[i:] if x['status'] == 200}),
                   withPage=dict(requests=t['requests'], bytes=t['bytes'], full=t['full']), newContentShown='<!-- edit -->' in page.content())
        say('update', out); ctx.close()
    finally: lab.close(); srv.stop()
    return out

def part_warm(site, a):
    """الحفظ الهادئ كاملًا في متصفح حقيقي: يُنتظر حتى يهدأ الخادم 6 ثوانٍ"""
    lab = Lab(site, 'none', cpu=1); srv = Server(site, NETS['none']).start()
    try:
        ctx = lab.context(srv); page, cdp = lab.page(ctx, 1); page.goto(srv.url + 'index.html', wait_until='load'); page.wait_for_function('navigator.serviceWorker.controller'); srv.idle(1.5, 5)
        i = srv.mark(); t0 = time.time(); page.wait_for_timeout(7000); srv.idle(6, a.warm_limit); w = srv.since(i, sw=True)
        est = page.evaluate('navigator.storage.estimate()'); n = page.evaluate('caches.open("wt-files").then(c => c.keys()).then(k => k.length)')
        out = dict(requests=w['requests'], bytes=w['bytes'], savedFiles=n, storageUsed=est['usage'], seconds=round(time.time() - t0 - 6)); say('warm', out)
        srv.down = True; page.goto(srv.url + 'l3/text.html'); out['offlineOpens'] = page.locator('main .doc').count() == 1; ctx.close()
    finally: lab.close(); srv.stop()
    return out


def say(name, r):
    keys = ('fcp', 'lcp', 'cls', 'bytes', 'requests', 'swRequests', 'swBytes', 'longMs', 'blockMs', 'heap', 'dom', 'firstResultsMs', 'loadLongestTask', 'keyMedian', 'keyMax', 'indexBytes')
    print(f'  {name:14s}', ' '.join(f'{k}={r[k]:g}' for k in keys if isinstance(r.get(k), (int, float))) or json.dumps(r, ensure_ascii=False), flush=True)
    if r.get('errors'): print('   ! أخطاء في الصفحة:', r['errors'][:2])

def run(site, label, a):
    os.makedirs(a.out, exist_ok=True); path = f'{a.out}/{label}.json'
    R = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    info = os.path.join(os.path.dirname(os.path.realpath(site)), 'site.json')
    if os.path.exists(info): R['site'] = json.load(open(info, encoding='utf-8')); R['site'].pop('seconds', None)
    R['conditions'] = dict(net=a.net, cpu=CPU, runs=a.runs, viewport='390x844@2', note='محاكاة في Chromium لا هاتف حقيقي')
    for p in a.parts:
        t = time.time(); print(f'[{label}] {p}', flush=True); r = globals()['part_' + p](site, a)
        if isinstance(R.get(p), dict) and p == 'first': R[p].update(r)
        else: R[p] = r
        with open(path, 'w', encoding='utf-8') as f: json.dump(R, f, ensure_ascii=False, indent=1); f.write('\n')
        print(f'[{label}] {p}: {time.time() - t:.0f}s', flush=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--site', help='مجلد موقع مبني'); ap.add_argument('--label', default='site')
    ap.add_argument('--work', help='مجلد تُولَّد فيه المواقع المكبَّرة'); ap.add_argument('--factors', default='1,10,100'); ap.add_argument('--repo', default=REPO, help='من أي نسخة للمستودع تُولَّد')
    ap.add_argument('--out', required=True); ap.add_argument('--parts', default=','.join(PARTS)); ap.add_argument('--pages', default='home,text,quiz,map,cards,quizAll,tasks')
    ap.add_argument('--runs', type=int, default=3); ap.add_argument('--net', choices=NETS, default='slow4g'); ap.add_argument('--warm-limit', type=int, default=240)
    a = ap.parse_args(); a.parts = a.parts.split(','); a.pages = a.pages.split(',')
    if a.site: return run(a.site, a.label, a)
    if not a.work: ap.error('--site أو --work')
    for f in (int(x) for x in a.factors.split(',')):
        d = f'{a.work}/x{f}'
        if not os.path.exists(f'{d}/site.json'): subprocess.run([sys.executable, f'{REPO}/tests/scale/make_site.py', '--factor', str(f), '--repo', a.repo, '--out', d], check=True)
        parts = a.parts
        if f >= 10: a.parts = [p for p in parts if p != 'warm']        # الحفظ الكامل في متصفح حقيقي يطول؛ والمحاكاة (sw) تعدّه بدقة
        run(f'{d}/site', f'x{f}', a); a.parts = parts

if __name__ == '__main__': main()
