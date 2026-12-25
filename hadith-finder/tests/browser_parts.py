#!/usr/bin/env python3
"""اختبار الموسوعة بالأجزاء في متصفح حقيقي: ما لا تراه المقارنة (compare_sites.py) من شبكة تضعف وتنقطع، وحفظ للقراءة بلا إنترنت، وتحديث.
  python3 hadith-finder/tests/browser_parts.py [--tmp DIR] [--only اسم,اسم] [--port 8843] [--old 03d1f31]
يبني بنفسه مواقع مؤقتة ببيانات اصطناعية (لا نصوص حقيقية): نسختين متتاليتين من البيانات، ومع --old الموقع كما كان قبل التقسيم.
كل طلب إلى خارج الجهاز ممنوع. محاكاة على حاسوب، لا هاتف حقيقي. يخرج برمز 1 عند أي إخفاق."""
import argparse, collections, json, os, re, shutil, subprocess, sys, tempfile, time, traceback
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); SCALE = os.path.join(HERE, '..', 'bench', 'scale'); sys.path.insert(0, SCALE)
from slow_server import Server
CHROME = '/usr/bin/google-chrome'
ap = argparse.ArgumentParser(); ap.add_argument('--tmp'); ap.add_argument('--only'); ap.add_argument('--port', type=int, default=8843); ap.add_argument('--old'); ap.add_argument('--list', action='store_true'); A = ap.parse_args()
tmp = os.path.abspath(A.tmp or tempfile.mkdtemp(prefix='hadith-parts-')); os.makedirs(tmp, exist_ok=True)
GATE = """try{localStorage.setItem('tvh_w','{"k":"test"}')}catch(e){}"""
SAVED = """async()=>{const o={};for(const r of await (await caches.open('wt-data')).keys())o[r.url.replace(location.origin+'/','')]=1;return Object.keys(o)}"""
NOSW = 'delete Navigator.prototype.serviceWorker;'
SAVER = "Object.defineProperty(navigator,'connection',{value:{saveData:true,effectiveType:'4g'}});"
TESTS = []
def test(name, old=False): return lambda f: (TESTS.append((name, f, old)), f)[1]


def site(name, *args):
    out = os.path.join(tmp, name)
    if not os.path.exists(os.path.join(out, 'sw.js')): subprocess.run([sys.executable, os.path.join(SCALE, 'prepare_site.py'), '--out', out, *args], check=True, stdout=subprocess.DEVNULL)
    return out
def data(rev):
    d = os.path.join(tmp, f'data-r{rev}')
    if not os.path.exists(os.path.join(d, 'probe.json')): subprocess.run(['node', os.path.join(SCALE, 'make_hadith.mjs'), '--factor', '1', '--rev', str(rev), '--out', d], check=True, stdout=subprocess.DEVNULL)
    return d


class T:
    """جهاز واحد: متصفح بذاكرته وخادمه. go يفتح الباحث، وsearch يبحث ويعيد الحالة والمعرّفات"""
    def __init__(self, pw, root, lang='ar', init='', page='hadith.html'):
        self.srv = Server(root, A.port, cache_dir=os.path.join(tmp, 'gz')); self.lang, self.dir = lang, tempfile.mkdtemp(prefix='dev-', dir=tmp); self.pre = 'tr/' if lang == 'tr' else ''
        self.c = pw.chromium.launch_persistent_context(self.dir, **({'executable_path': CHROME} if os.path.exists(CHROME) else {}), viewport={'width': 390, 'height': 844},
            args=['--no-sandbox', '--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', '--disable-background-networking', '--disable-component-update'])
        self.c.add_init_script(GATE + init); self.c.set_default_timeout(20000); self.p = self.c.new_page(); self.errors = []; self.p.on('pageerror', lambda e: self.errors.append(str(e)))
    def url(self, tail=''): return self.srv.url + self.pre + 'hadith.html' + tail
    def twice(self, wait='.hadday'):
        """زيارات متتابعة حتى يتولى عامل الخدمة هذه النسخة وتُحفظ الصفحة نفسها (فتُفتح بلا إنترنت)"""
        rev = re.search(r'"%shadith\.html": ?"(\w+)"' % self.pre, open(os.path.join(self.srv.root, 'sw.js'), encoding='utf-8').read()).group(1)
        for _ in range(8):
            self.go(wait=wait); self.p.evaluate("navigator.serviceWorker.ready.then(()=>new Promise(r=>setTimeout(r,1600)))")
            if self.p.evaluate("async u=>!!(await (await caches.open('wt-files')).match(u))", f'/{self.pre}hadith.html?__rev={rev}'): return self
        raise AssertionError('لم تُحفظ الصفحة')
    def go(self, tail='', wait='.hadday', p=None):
        (p or self.p).goto('about:blank'); (p or self.p).goto(self.url(tail)); (p or self.p).wait_for_selector(wait); return self
    def search(self, q, p=None, wait=True):
        p = p or self.p; p.evaluate("q=>{const o=document.getElementById('hadOut');o.removeAttribute('data-q');o.removeAttribute('data-state');document.getElementById('hadQ').value=q;document.getElementById('hadForm').requestSubmit()}", q)
        if not wait: return
        p.wait_for_selector('#hadOut[data-state]'); return self.result(p)
    def result(self, p=None): return (p or self.p).evaluate("()=>{const o=document.getElementById('hadOut');return[o.dataset.state,[...o.querySelectorAll('.hadcard-r')].map(e=>e.dataset.id+':'+e.querySelector('h3').textContent+(e.querySelector('.htext')||{}).textContent)]}")
    def asked(self, i=0, ok=True): return [e['path'].split('/')[-1] for e in self.srv.log[i:] if e['path'].startswith('/hadith/') and (not ok or e['status'] in (200, 304))]
    def saved(self): return self.p.evaluate(SAVED)
    def parts(self, lang=None, root=None, more=False):
        P = json.load(open(os.path.join(root or self.srv.root, 'hadith', 'manifest.json'), encoding='utf-8'))['parts']['langs'][lang or self.lang]
        return {P['tree'], *P['lists'], *[x[0] for k in (('words', 'docs', 'more') if more else ('words', 'docs')) for x in P[k]]}
    def filled(self, lang=None, more=False, timeout=60):
        """ينتظر حتى تكتمل أجزاء اللغة في الخلفية"""
        end = time.time() + timeout; lang = lang or self.lang
        while time.time() < end:
            s = self.saved()
            if f'hadith/manifest.json?whole={lang}' in s and self.parts(lang, more=more) <= {x.split('/')[-1] for x in s}: return True
            time.sleep(.3)
        raise AssertionError('لم يكتمل الحفظ في الخلفية: ' + str(sorted(self.parts(lang, more=more) - {x.split('/')[-1] for x in s}))[:300])
    def nav(self, h, wait): self.p.evaluate("h=>{location.hash=h}", h); self.p.wait_for_selector(wait); return self   # تنقّل داخل الصفحة المفتوحة، بلا إعادة تحميل
    def cold(self, wait='.hadday'): self.c.new_cdp_session(self.p).send('Network.clearBrowserCache'); return self.go(wait=wait)
    def text(self, sel): return self.p.locator(sel).first.inner_text()
    def close(self): self.c.close(); self.srv.httpd.shutdown(); self.srv.httpd.server_close(); shutil.rmtree(self.dir, ignore_errors=True)
def eq(a, b, what=''): assert a == b, f'{what}: {str(a)[:300]} ≠ {str(b)[:300]}'
def probe(lang): return json.load(open(os.path.join(data(1), 'probe.json'), encoding='utf-8'))[lang]


@test('أول فتح: «حديث اليوم» بملفين، والبحث والباب والحديث بملفات قليلة')
def first(new):
    for lang in ('ar', 'tr'):
        t = new(lang=lang, init=NOSW); P = probe(lang)
        eq(len(t.asked()), 2, 'طلبات أول فتح (البيان وجزء واحد)')
        cdp = t.c.new_cdp_session(t.p)
        def cost(f): cdp.send('Network.clearBrowserCache'); n = len(t.srv.log); f(); return len(t.asked(n))   # كأن شيئًا لم يُحمَّل بعد، ومعها البيان
        n = {'بحث': cost(lambda: t.go('?q=' + P['queries'][4], '#hadOut[data-state=results]')), 'باب': cost(lambda: t.go(f'#browse/c{P["leafs"][0]}', '#hadVBrowse .hadrow')), 'حديث': cost(lambda: t.go(f'#h/{P["ids"][0]}/all', '.hadread')), 'حديث في باب': cost(lambda: t.go(f'#h/{P["ids"][0]}/c{P["leafs"][0]}', '.hadread')), 'أبواب': cost(lambda: t.go('#browse', '#hadVBrowse .hadcats'))}
        print('   ', lang, n); assert n['أبواب'] == 2 and n['باب'] == 3 and n['حديث'] == 2 and n['حديث في باب'] <= 4, n; t.close()   # وطلبات البحث يفحصها check_budget.mjs

@test('الحفظ في الخلفية: كل جزء يُطلب مرة واحدة فقط، ثم لا يُطلب بعدها شيء')
def background(new):
    t = new().go(); t.search(probe('ar')['first']); t.filled()
    got = collections.Counter(x for x in t.asked() if x != 'manifest.json'); eq({k: v for k, v in got.items() if v > 1}, {}, 'أجزاء طُلبت أكثر من مرة'); eq(set(got), t.parts(), 'المطلوب هو أجزاء اللغة وحدها، بلا «الفوائد» لمن لم يفتحها')
    print('    ملفات الإكمال:', len(got)); n = len(t.srv.log); t.go()
    for q in probe('ar')['queries'][:12]: t.search(q)
    t.go(f'#browse/c{probe("ar")["root"]}/all', '#hadVBrowse .hadrow'); time.sleep(4); eq([x for x in t.asked(n) if x != 'manifest.json'], [], 'طلبات بعد الاكتمال'); t.close()

@test('بلا إنترنت بعد الاكتمال: كل شيء يعمل كما كان، واللغة الأخرى تقول إنها غير متاحة')
def offline(new):
    for lang in ('ar', 'tr'):
        t = new(lang=lang).twice(); day = t.text('.hadday'); P = probe(lang); Q = P['queries'][:14] + [P['first']]; on = [t.search(q) for q in Q]
        t.p.evaluate("([k,v])=>localStorage.setItem(k,JSON.stringify(v))", ['had.fav.' + lang, P['ids']]); t.filled(); t.srv.down = True
        t.go(); eq(t.text('.hadday'), day); eq([t.search(q) for q in Q], on, 'نتائج البحث بلا إنترنت')
        t.go('#browse', '#hadVBrowse .hadcats .hadcat'); t.go(f'#browse/c{P["leafs"][0]}', '#hadVBrowse .hadrow'); t.go('#browse/all', '#hadVBrowse .hadrow'); t.p.click('#hadVBrowse .hadmore'); t.p.wait_for_function("document.querySelectorAll('#hadVBrowse .hadrow').length===80")
        t.go('#fav', '#hadVFav .hadrow'); eq(t.p.locator('#hadVFav .hadrow').count(), len(P['ids'])); t.go(f'#h/{P["ids"][1]}/fav', '.hadread'); t.p.click('.hadtrans'); t.p.wait_for_selector('.hadtnote:not([hidden])')
        if t.p.locator('.hadread details').count() > 1:   # «الفوائد» لم تُفتح من قبل: رسالة واضحة، ثم تعمل عند عودة الاتصال
            t.p.locator('.hadread details summary').nth(1).click(); t.p.wait_for_function("/تعذّر|yüklenemedi/.test(document.querySelectorAll('.hadread details')[1].textContent)")
            t.srv.down = False; t.p.locator('.hadread details summary').nth(1).click(); t.p.locator('.hadread details summary').nth(1).click(); t.p.wait_for_function("!/تعذّر|yüklenemedi|…/.test(document.querySelectorAll('.hadread details')[1].textContent)"); t.filled(more=True)
        t.close()

@test('بلا إنترنت قبل الاكتمال: رسالة واضحة وزر إعادة المحاولة، لا انتظار بلا نهاية')
def partly(new):
    t = new(); ok = set()   # يصل من الأجزاء ستة فقط، ثم تنقطع الشبكة
    t.srv.rule(r'/parts/', lambda p: None if p in ok or len(ok) < 6 and not ok.add(p) else 'drop'); t.twice(); time.sleep(6)
    t.srv.down = True; have = {x.split('/')[-1] for x in t.saved()}; assert t.parts() - have, 'اكتمل الحفظ قبل القطع'; t.go()
    bad = next((q for q in probe('ar')['queries'] if t.search(q)[0] == 'data-load-failed'), None); assert bad, 'لا استعلام يحتاج جزءًا ناقصًا'
    assert 'تعذّر' in t.text('#hadOut .hadempty') and t.p.locator('#hadStatus').is_hidden(), t.text('#hadApp')
    t.go(f'#browse/c{probe("ar")["leafs"][1]}', '#hadVBrowse .hadempty, #hadVBrowse .hadrow, #hadVBrowse .hadvh'); assert 'جارٍ' not in t.text('#hadVBrowse')
    t.srv.down = False; t.srv.rules.clear(); t.go(); t.search(bad); eq(t.result()[0], 'results'); t.filled(); t.close()

@test('ملف بطيء: تظهر «جارٍ التحميل…» ثم النتائج؛ وملف يخفق: رسالة، وإعادة المحاولة تنجح')
def slow(new):
    t = new(init=NOSW); q = probe('ar')['first']; want = t.search(q); rule = {'do': 1.2, 'on': r'-words-'}; t.srv.rule('/parts/', lambda p: rule['do'] if re.search(rule['on'], p) else None)
    t.cold(); t.search(q, wait=False); t.p.wait_for_function("/^جارٍ التحميل/.test(document.getElementById('hadStatus').textContent)"); t.p.wait_for_selector('#hadOut[data-state=results]'); eq(t.result(), want, 'بعد البطء'); assert t.p.locator('#hadStatus').is_hidden()
    rule['do'] = (500, b'x'); t.cold(); eq(t.search(q)[0], 'data-load-failed'); rule['do'] = None; t.p.click('#hadOut button'); t.p.wait_for_selector('#hadOut[data-state=results]'); eq(t.result(), want, 'بعد إعادة المحاولة')
    # تصل أول ثلاث نتائج وتخفق بقية الصفحة: يبقى ما ظهر، وزر «عرض المزيد» يكملها
    man = json.load(open(os.path.join(t.srv.root, 'hadith', 'manifest.json'), encoding='utf-8'))['parts']['langs']['ar']['docs']; where = lambda hits: {b[0] for b in man for h in hits if b[1] <= int(h.split(':')[0]) <= b[2]}
    for q in probe('ar')['queries']:
        want = t.search(q)
        if len(want[1]) == 20 and where(want[1]) - where(want[1][:3]): break
    rule.update({'do': 'drop', 'on': '|'.join(where(want[1]) - where(want[1][:3]))}); t.cold('.hadday, .hadtop .hint'); r = t.search(q); eq(r, ['results', want[1][:3]], 'أول النتائج'); assert t.text('#hadToast').startswith('تعذّر')
    rule['do'] = None; t.p.click('#hadOut .hadmore'); t.p.wait_for_function('document.querySelectorAll("#hadOut .hadcard-r").length===20'); eq(t.result()[1], want[1], 'بعد «عرض المزيد»')
    rule.update({'do': 'drop', 'on': '.'}); t.cold('.hadtop .hint'); assert 'تعذّر' in t.text('.hadtop'); t.close()

@test('ملف تالف من الخادم مرة: يُطلب ثانية ولا يظهر منه شيء؛ وتالف دائمًا: رسالة، ولا يُحفظ')
def corrupt(new):
    t = new(); q = probe('ar')['first']; rule = {'n': 0, 'max': 1}
    def spoil(p):
        if rule['n'] < rule['max']:
            rule['n'] += 1; b = open(t.srv.root + p, encoding='utf-8').read(); i = b.index('"p":"') + 5; return 200, (b[:i] + 'A' + b[i + 1:]).encode()   # ملف سليم الشكل، تغيّر فيه حرف
    t.srv.rule(r'/parts/ar-words', spoil); t.go(); got = t.search(q); eq(got[0], 'results'); assert rule['n'] == 1; clean = new(port=1); eq(got, clean.go().search(q), 'النتائج'); clean.close()
    names = [x for x in t.saved() if '/parts/' in x]; bad = t.p.evaluate("""async names=>{const c=await caches.open('wt-data'),out=[];for(const n of names){const b=await (await c.match('/'+n)).arrayBuffer(),h=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].slice(0,5).map(x=>x.toString(16).padStart(2,'0')).join('');if(!n.includes(h))out.push(n)}return out}""", names); eq(bad, [], 'محفوظ لا يطابق اسمه'); t.close()
    t = new(); rule.update(n=0, max=10 ** 6); t.srv.rule(r'/parts/ar-words', spoil); t.go(); eq(t.search(q)[0], 'data-load-failed'); assert not [x for x in t.saved() if '-words-' in x], 'حُفظ ملف تالف'; t.close()

@test('نسخة محفوظة تلفت في الجهاز: تُستبدل من الخادم')
def rotten(new):
    t = new().go(); q = probe('ar')['first']; want = t.search(q); t.filled()
    t.p.evaluate("""async()=>{const c=await caches.open('wt-data');for(const r of await c.keys())if(/-words-|-docs-/.test(r.url))await c.put(r,new Response('{"w":"a","p":"b","docs":[]}'))}"""); t.go(wait='.hadday'); eq(t.search(q), want); t.close()

# ما تعرضه صفحة مفتوحة من نسختي البيانات. وفيه ما يميّزهما: عبارة من حديث أُضيف في الثانية، وكلمة شائعة يزيد عدد نتائجها، وأعداد الأبواب، وحديث عُدِّل شرحه
def common(): return probe('ar')['queries'][-4]
def shown(t):
    j = json.load(open(os.path.join(data(2), json.load(open(os.path.join(data(2), 'manifest.json'), encoding='utf-8'))['files']['ar']['file']), encoding='utf-8'))['docs']; o = {}
    hits = lambda: [*t.result(), t.text('#hadOut .hadrh small') if t.p.locator('#hadOut .hadrh small').count() else '']
    t.nav('#browse', '#hadVBrowse .hadcats .hadcat'); o['الأبواب'] = t.text('#hadVBrowse')
    for k in (37, 40):
        t.nav(f'#h/{j[k]["id"]}/all', f'.hadread[data-id="{j[k]["id"]}"]'); t.p.locator('.hadread details summary').nth(1).click(); t.p.wait_for_function("(d=>d.textContent.length>d.querySelector('summary').textContent.length+20&&!/…$/.test(d.textContent.trim()))(document.querySelectorAll('.hadread details')[1])"); o[f'قراءة {k}'] = t.text('.hadread')
    t.nav('#search', '#hadOut[data-state]'); o['نتائج معروضة من قبل'] = hits()   # بحث أُجري قبل التحديث ولم يُعَد
    for q in probe('ar')['queries'][:6] + [' '.join(j[-1]['title'].split()[:4]), common()]: t.search(q); o['بحث ' + q] = hits()
    return o
REF = {}
def refs(new):
    for rev in (1, 2):
        if rev not in REF: t = new(port=1, root=data_site(rev), init=NOSW).go(); t.search(common()); REF[rev] = shown(t); t.close()
    one, two = REF[1], REF[2]; same = [k for k in one if one[k] == two[k]]; assert not {'الأبواب', 'قراءة 37', 'نتائج معروضة من قبل'} & set(same) and len([k for k in one if k.startswith('بحث') and k not in same]) >= 2, f'لا يميّز النسختين: {same}'
    return one, two
def gone(t, n): return [e['path'] for e in t.srv.log[n:] if e['status'] == 404]
def same(got, want, other, what):
    bad = [k for k in want if got[k] != want[k]]; assert not bad, f'{what}: ' + '، '.join(k + (' (من النسخة الأخرى)' if got[k] == other[k] else '') for k in bad) + f' — {str(got[bad[0]])[:200]} ≠ {str(want[bad[0]])[:200]}'

@test('تحديث البيانات والصفحة مفتوحة وبعض أجزائها لم يُحفظ: يُعاد المعروض كله من البيانات الجديدة وحدها')
def update_open(new):
    one, two = refs(new); t = new(init=SAVER).go(); t.search(common())   # توفير البيانات: لا يُكمل الخلفيةُ شيئًا، فملف الأبواب لم يصل قطعًا
    t.srv.root = data_site(2); n = len(t.srv.log); got = shown(t); assert gone(t, n), 'لم يُطلب جزء محذوف، فلم يُختبر شيء'; same(got, two, one, 'بعد التحديث'); eq(t.errors, []); t.close()

@test('تحديث البيانات والصفحة مفتوحة وكل أجزائها محفوظة: تبقى كلها على نسختها، والزيارة التالية كلها من الجديدة')
def update_saved(new):
    one, two = refs(new); t = new().go(); t.search(common()); same(shown(t), one, two, 'قبل التحديث'); t.nav('#search', '#hadOut[data-state]'); t.filled(more=True); t.search(common())
    t.srv.root = data_site(2); n = len(t.srv.log); same(shown(t), one, two, 'الصفحة المفتوحة'); eq(gone(t, n), [], 'أجزاء طُلبت من الخادم'); t.go(); t.search(common()); same(shown(t), two, one, 'الزيارة التالية'); eq(t.errors, []); t.close()

@test('تحديث البيانات بين زيارتين: لا يُطلب إلا ما تغيّر، وتخرج الأجزاء السابقة بعد اكتمال الجديدة')
def update_next(new):
    t = new(root=data_site(1)).go(); t.filled(); one = t.parts(); t.srv.root = data_site(3); two = t.parts(); n = len(t.srv.log); time.sleep(.2); t.go(); t.search(probe('ar')['first']); t.filled()
    got = [x for x in t.asked(n) if x != 'manifest.json']; eq(sorted(got), sorted(two - one), 'المطلوب بعد التحديث'); print(f'    تغيّر {len(two - one)} من {len(two)}'); time.sleep(.5)
    eq({x.split('/')[-1] for x in t.saved() if '/parts/ar' in x}, two, 'المحفوظ بعد التحديث'); t.close()

@test('تحديث لم يكتمل ثم انقطعت الشبكة: تعمل النسخة المكتملة السابقة كاملة')
def update_cut(new):
    t = new(root=data_site(1)).twice(); Q = probe('ar')['queries'][:12]; on = [t.search(q) for q in Q]; t.filled(); t.srv.root = data_site(2); t.srv.rule(r'/parts/', lambda p: 'drop'); t.twice('.hadday, .hadtop .hint'); time.sleep(4); t.srv.down = True
    t.go(); eq([t.search(q) for q in Q], on, 'النتائج بعد القطع'); t.close()

@test('توفير البيانات: لا يُحفظ في الخلفية شيء، ويبقى ما فُتح')
def saver(new):
    t = new(init=SAVER).twice(); t.search(probe('ar')['first']); time.sleep(9); n = len(t.srv.log); time.sleep(3); eq(t.asked(n), []); s = {x.split('/')[-1] for x in t.saved() if '/parts/' in x}; assert 0 < len(s) < len(t.parts()) and s <= set(t.asked()), s
    t.srv.down = True; t.go(); eq(t.search(probe('ar')['first'])[0], 'results', 'ما فُتح يعمل بلا إنترنت'); t.close()

@test('مكتبة أكبر من الحد: لا تُحفظ كاملة، ويبقى ما فُتح')
def huge(new):
    r = os.path.join(tmp, 'site-huge'); shutil.rmtree(r, ignore_errors=True); shutil.copytree(data_site(1), r); f = os.path.join(r, 'hadith', 'manifest.json'); m = json.load(open(f, encoding='utf-8'))
    for l in m['parts']['langs'].values(): l['whole'] = False
    json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False); t = new(root=r).go(); t.go(); t.search(probe('ar')['first']); time.sleep(9); n = len(t.srv.log); time.sleep(3); eq(t.asked(n), []); assert 0 < len([x for x in t.saved() if '/parts/' in x]) < len(t.parts()); t.close()

@test('بلا Worker، وبلا عامل خدمة، وبلا مساحة حفظ: البحث يعمل')
def bare(new):
    want = None
    for init in ('', 'delete window.Worker;', NOSW):
        t = new(init=init).go(); r = t.search(probe('ar')['first']); want = want or r; eq(r, want, init); eq(t.errors, []); t.close()
    t = new(); cdp = t.c.new_cdp_session(t.p); t.p.goto(t.srv.url + 'privacy.html'); cdp.send('Storage.overrideQuotaForOrigin', {'origin': t.srv.url.rstrip('/'), 'quotaSize': 200000}); t.go(); t.go(); eq(t.search(probe('ar')['first']), want, 'مساحة ممتلئة'); t.close()

@test('البيان من النسخة السابقة (الخادم لم يكتمل تحديثه): رسالة، ثم يعمل عند إعادة المحاولة')
def lagging(new):
    r = data_site(1); old = json.load(open(os.path.join(r, 'hadith', 'manifest.json'), encoding='utf-8')); del old['parts']; rule = {'on': True}
    t = new(); t.srv.rule(r'hadith/manifest\.json', lambda p: (200, json.dumps(old).encode()) if rule['on'] else None); t.p.goto(t.url()); t.p.wait_for_selector('#hadOut[data-state=data-load-failed]'); rule['on'] = False; t.p.click('#hadOut button'); t.p.wait_for_selector('.hadday'); eq(t.search(probe('ar')['first'])[0], 'results'); t.close()

@test('يوم النشر: هاتف عنده النسخة السابقة كاملة', old=True)
def release(new):
    was = data_site(0); P = probe('ar'); q = P['first']; t = new(root=was).go(); want = t.search(q); day = t.text('.hadday')
    t.p.locator('#hadOut .hadfav').nth(1).click(); fav = json.loads(t.p.evaluate("localStorage.getItem('had.fav.ar')")); t.p.locator('#hadOut .hadopen').nth(2).click(); t.p.wait_for_selector('.hadread'); last = t.p.evaluate("localStorage.getItem('had.last.ar')")
    t.go(); assert [x for x in t.saved() if 'hadith-ar.v' in x], 'النسخة السابقة لم تحفظ ملفها'; t.srv.root = data_site(1)
    # صفحة بقيت مفتوحة من النسخة السابقة: تبحث وتفتح «الفوائد» من ملفها القديم المنشور
    eq(t.search(q), want); t.p.locator('#hadOut .hadcard-r details summary').nth(1).click(); t.p.wait_for_function("!/…/.test(document.querySelectorAll('#hadOut .hadcard-r details')[1].textContent)")
    seen = []
    for k in range(6):   # يفتح الباحث مرة بعد مرة كما يفعل القارئ، إلى أن تتولى النسخة الجديدة
        t.go(); r = t.search(q); eq(r, want, f'الفتح {k + 1} بعد النشر'); eq(t.text('.hadday') if t.p.locator('.hadday').is_visible() else day, day); v = t.p.evaluate("[...document.scripts].some(s=>/hadith-parts\\.js/.test(s.src))"); seen.append('جديدة' if v else 'سابقة'); time.sleep(1.5)
        if v: break
    print('    ', ' ← '.join(seen)); eq(seen[-1], 'جديدة'); t.filled(); time.sleep(.5); assert not [x for x in t.saved() if 'hadith-ar.v' in x or 'hadith-cats' in x], 'بقي الملف القديم'
    eq(json.loads(t.p.evaluate("localStorage.getItem('had.fav.ar')")), fav); eq(t.p.evaluate("localStorage.getItem('had.last.ar')"), last); t.srv.down = True; t.go('#fav', '#hadVFav .hadrow'); t.go(); assert t.p.locator('.hadcont').count(), '«تابع القراءة»'; eq(t.search(q), want, 'بلا إنترنت بعد الترقية'); t.close()

@test('يوم النشر: صفحة جديدة وعامل خدمة سابق', old=True)
def new_page_old_worker(new):
    t = new(root=data_site(0)); t.p.goto(t.srv.url + 'index.html'); t.p.wait_for_function("navigator.serviceWorker.controller||navigator.serviceWorker.ready"); time.sleep(1.5); t.p.reload(); t.srv.root = data_site(1); t.srv.rule(r'^/sw\.js$', lambda p: (500, b'x'))
    t.go(); assert t.p.evaluate("[...document.scripts].some(s=>/hadith-parts\\.js/.test(s.src))"), 'لم تُفتح الصفحة الجديدة'; eq(t.search(probe('ar')['first'])[0], 'results'); t.go(f'#h/{probe("ar")["ids"][0]}/all', '.hadread'); assert not [x for x in t.saved() if '/parts/' in x]; eq(t.errors, []); t.close()


SITES = {}
def data_site(k):   # 0: الموقع قبل التقسيم، 1 و2: نسختان من البيانات، 3: الأولى وقد تغيّر فيها حديث واحد
    if k in SITES: return SITES[k]
    if k == 0: r = site('site-old', '--ref', A.old, '--data', data(1))
    elif k == 3:
        d = os.path.join(tmp, 'data-r3')
        if not os.path.exists(d):
            shutil.copytree(data(1), d); m = json.load(open(os.path.join(d, 'manifest.json'), encoding='utf-8')); f = os.path.join(d, m['files']['ar']['file']); j = json.load(open(f, encoding='utf-8')); x = j['docs'][700]; x['hadith_text'] = x['hadith_text'] + ' ' + x['hadith_text'].split()[0]
            b = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode(); open(f, 'wb').write(b); import hashlib; m['files']['ar']['sha256'] = hashlib.sha256(b).hexdigest(); m['files']['ar']['bytes'] = len(b); json.dump(m, open(os.path.join(d, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        r = site('site-r3', '--data', d)
    else: r = site(f'site-r{k}', '--data', data(k))
    SITES[k] = r; return r


def main():
    only = A.only.split(',') if A.only else None; run = [x for x in TESTS if not only or x[1].__name__ in only]
    if A.list: [print(f.__name__, '—', n) for n, f, _ in run]; return 0
    bad = 0; t0 = time.time()
    with sync_playwright() as pw:
        for name, fn, old in run:
            if old and not A.old: print('○ لم يُجرَّب (يحتاج --old):', name); continue
            made, t1 = [], time.time()
            def new(root=None, port=0, **k):
                A.port += port; t = T(pw, root or data_site(1), **k); A.port -= port; made.append(t)
                if fn in (first, slow): t.go()
                return t
            try: fn(new); print(f'✓ {name} ({time.time() - t1:.0f} ث)', flush=True)
            except Exception as e:
                bad += 1; at = [f'{x.lineno}: {x.line[:110]}' for x in traceback.extract_tb(e.__traceback__) if x.filename.endswith('browser_parts.py')][1:]
                print(f'✗ {name}\n    ', str(e).splitlines()[0][:400] if str(e) else type(e).__name__, '\n    السطر', '\n          '.join(at), flush=True)
                for t in made:
                    try: print('    المعروض:', t.p.url[-60:], '|', re.sub(r'\s+', ' ', t.p.locator('#main, main').first.inner_text(timeout=2000))[:400], '|', t.errors[:2], flush=True)
                    except Exception: pass
            for t in made:
                try: t.close()
                except Exception: pass
    print(f'{len(run) - bad} من {len(run)} في {time.time() - t0:.0f} ث'); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
