# -*- coding: utf-8 -*-
"""العمل بلا اتصال والتثبيت على الهاتف: ما يُحفظ ومتى، وصفحة «لا اتصال»، وانقطاع الشبكة وبطؤها وخطأ الخادم،
ووصول نسخة جديدة من الموقع من غير أن تختلط بالقديمة. الانقطاع هنا: خادم لا يردّ."""
import json, re, struct, urllib.parse, urllib.request
from lib import case, eq, main, ok, until

SAVED = """async () => (await (await caches.open('wt-files')).keys()).map(r => decodeURIComponent(new URL(r.url).pathname.slice(1)))"""


def device(t, **kw):
    """هاتف فُتح فيه الموقع أول مرة، وصار الحفظ للعمل بلا اتصال جاهزًا."""
    pg = t.open(kw.pop('path', ''), sw=True, **kw)
    pg.wait_for_function('navigator.serviceWorker.controller', timeout=20000)
    return pg


def saved(pg, *paths):
    until(lambda: set(paths) <= set(pg.evaluate(SAVED)), f'حفظ {paths}', timeout=15)


def go(pg, url):
    """يفتح صفحة وقد لا يكون اتصال: صفحة «لا اتصال» ليست خطأ في الاختبار."""
    r = pg.goto(url); return r.status if r else None


def update(pg, url):
    """يفتح الصفحة، وينتظر حتى يجد المتصفح النسخة الجديدة (يسأل عنها بعد كل فتح بنحو ثانية) وينتهي منها: activated أو redundant (رُفضت)."""
    go(pg, url)
    pg.evaluate("""async () => { const r = await navigator.serviceWorker.getRegistration(), see = w => w && w.addEventListener('statechange', () => { if (/activated|redundant/.test(w.state)) window.__sw = w.state; });
      see(r.installing); r.addEventListener('updatefound', () => see(r.installing)); }""")
    pg.wait_for_function('window.__sw', timeout=30000); return pg.evaluate('window.__sw')


MARK_PAGE = lambda s: s.replace('</head>', '<meta name="e2e-v" content="2"></head>', 1)
MARK_CSS = lambda s: s + '\n:root{--e2e-v:2}\n'
WHICH = """() => [(document.querySelector('meta[name=e2e-v]') || { content: '1' }).content, getComputedStyle(document.documentElement).getPropertyValue('--e2e-v').trim() || '1']"""


@case('التثبيت على الهاتف: ملف التطبيق سليم بلغة الصفحة، وأيقوناته بمقاسها، والمتصفح لا يرى مانعًا من التثبيت')
def manifest(t):
    pg = device(t)
    url = pg.evaluate("document.querySelector('link[rel=manifest]').href"); m = json.load(urllib.request.urlopen(url))
    eq((m['lang'], m['dir'], m['display']), (t.lang, t.ar('rtl', 'ltr'), 'standalone'), 'اللغة والاتجاه وطريقة العرض')
    ok(len(m['name']) > 5 and 3 < len(m['short_name']) < 20 and m['theme_color'] and m['background_color'], f'الاسم والألوان {m}')
    start = urllib.parse.urljoin(url, m['start_url']); scope = urllib.parse.urljoin(url, m['scope'])
    ok(start.startswith(scope) and urllib.request.urlopen(start).status == 200, 'صفحة البداية'); eq(start, t.url(''), 'البداية بلغة التطبيق')
    kinds = set()
    for i in m['icons']:
        b = urllib.request.urlopen(urllib.parse.urljoin(url, i['src'])).read()
        eq('%dx%d' % struct.unpack('>II', b[16:24]), i['sizes'], i['src']); kinds.add((i['sizes'], i.get('purpose', 'any')))
    ok({('192x192', 'any'), ('512x512', 'any')} <= kinds and any('maskable' in k[1] for k in kinds), f'المقاسات {kinds}')
    ok(urllib.request.urlopen(pg.evaluate("document.querySelector('link[rel=apple-touch-icon]').href")).status == 200, 'أيقونة iPhone')
    cdp = pg.context.new_cdp_session(pg)
    eq([e for e in cdp.send('Page.getAppManifest')['errors']], [], 'أخطاء ملف التطبيق')
    eq([e['errorId'] for e in cdp.send('Page.getInstallabilityErrors')['installabilityErrors'] if e['errorId'] != 'in-incognito'], [], 'موانع التثبيت')


@case('زيارة أولى ثم انقطاع: ما فُتح يعمل، وما لم يُفتح تظهر له صفحة «لا اتصال» بلغته، وزرها يفتح الصفحة إذا عاد الاتصال')
def first_visit(t):
    t.allow('503 /', 'ERR_')
    pg = device(t); go(pg, t.url('l1/text.html')); saved(pg, t.pre + 'l1/text.html')
    t.srv.down = True
    eq(go(pg, t.url('l1/text.html')), 200, 'صفحة فُتحت من قبل'); ok(pg.is_visible('.prose h2') and pg.evaluate("getComputedStyle(document.querySelector('.prose')).fontFamily") != '', 'الدرس')
    eq(pg.evaluate("[...document.styleSheets].length > 0 && !!document.querySelector('.rd-back, .bar')"), True, 'بتنسيقه')
    eq(go(pg, t.url('')), 200, 'الرئيسية')
    eq(go(pg, t.url('l3/qa.html')), 503, 'صفحة لم تُفتح')
    eq(pg.evaluate("[document.documentElement.lang, document.documentElement.dir, document.title.length > 5, document.images[0].naturalWidth > 0]"), [t.lang, t.ar('rtl', 'ltr'), True, True], 'صفحة «لا اتصال»')
    ok(re.search(t.ar('لا يوجد اتصال', 'bağlantısı yok'), pg.inner_text('h1')), pg.inner_text('h1'))
    eq(pg.get_attribute('a', 'href'), t.url('index.html'), 'رابط الرئيسية بلغتها')
    pg.click('button'); pg.wait_for_load_state(); ok(pg.is_visible('h1') and not pg.locator('.qcard').count(), 'ما زال مقطوعًا')
    t.srv.down = False; pg.click('button'); pg.wait_for_selector('.qcard')
    ok('l3/qa.html' in pg.url, 'الصفحة نفسها بعد عودة الاتصال')


@case('بعد الحفظ في الخلفية تعمل كل صفحات اللغة بلا اتصال، بلا ملف ناقص، والفيديو والصوت لا يُحفظان')
def everything(t):
    pg = device(t)
    pg.evaluate("l => navigator.serviceWorker.controller.postMessage({ type: 'warm', lang: l, first: [] })", t.lang)
    with urllib.request.urlopen(t.base + 'sitemap.xml') as r: every = re.findall(r'<loc>https?://[^/]+/(.*?)</loc>', r.read().decode())
    mine = [p + 'index.html' if p == '' or p.endswith('/') else p for p in every if p.startswith('tr/') == (t.lang == 'tr')]
    ok(len(mine) > 70, f'صفحات اللغة {len(mine)}')
    count = lambda: len(pg.evaluate(SAVED)); n = [0, 0]
    def settled():
        now = count(); n[1] = n[1] + 1 if now == n[0] else 0; n[0] = now
        return set(mine) <= set(pg.evaluate(SAVED)) and n[1] >= 8
    until(settled, 'حفظ كل الصفحات', timeout=100, step=.4)
    big = [p for p in pg.evaluate("async () => { const l = []; for (const n of await caches.keys()) for (const r of await (await caches.open(n)).keys()) l.push(r.url); return l; }") if re.search(r'\.(mp3|mp4|webm)(\?|$)', p)]
    eq(big, [], 'فيديو أو صوت محفوظ')
    t.srv.down = True
    bad = pg.evaluate("async l => { const bad = []; for (const u of l) { const r = await fetch('/' + u).catch(() => null); if (!r || !r.ok) bad.push(u); } return bad; }", mine)
    eq(bad, [], 'صفحات لا تعمل بلا اتصال')
    for p in ('', 'l1/', 'l1/text.html', 'l2/quiz.html', 'f3/quiz.html', 'l3/slides.html', 'map.html#l2', 'map.html#l105', 'cards.html', 'quiz-all.html', 'f4/qa.html', 'f7/summary.html', 'tasks.html', 'la-ilaha.html', 'privacy.html'):
        pg.goto('about:blank'); eq(go(pg, t.url(p)), 200, p)
        if 'map' in p: ok(len(pg.inner_text('#introH1')) > 3 and pg.locator('.node').count() > 20, f'الخريطة {p}')
        if 'quiz' in p: ok(len(pg.inner_text('#qtext')) > 5, f'الاختبار {p}')
        if 'cards' in p: ok(len(pg.inner_text('#cQ')) > 5, 'البطاقات')
    t.allow(r'/media/[\w-]+\.mp4')   # الفيديو لا يُحفظ
    ok(not t.left(), 'ملفات ناقصة: ' + ' | '.join(dict.fromkeys(t.left()))[:600])


@case('هاتف لا مساحة فيه: الصفحات تُفتح، ولا تُنزَّل المكتبة من جديد مع كل صفحة، ويكتمل الحفظ حين تتسع المساحة')
def no_room(t):
    pg = device(t); cdp = pg.context.new_cdp_session(pg); origin = t.base.rstrip('/'); pg.wait_for_timeout(800)
    cdp.send('Storage.overrideQuotaForOrigin', {'origin': origin, 'quotaSize': pg.evaluate('navigator.storage.estimate().then(e => e.usage)') + 1000})
    ask = lambda: pg.evaluate("l => navigator.serviceWorker.controller.postMessage({ type: 'warm', lang: l, first: [] })", t.lang)
    for p in ('l1/', 'l2/text.html'):
        eq(go(pg, t.url(p)), 200, p); ok(len(pg.inner_text('main')) > 100, f'الصفحة {p}'); pg.wait_for_timeout(500); t.srv.log.clear(); ask(); pg.wait_for_timeout(9000)   # الحفظ يتنحى أربع ثوانٍ بعد فتح الصفحة
        got = [x[1] for x in t.srv.log if x[1] != '/sw.js']; ok(len(got) <= 2, f'في الخلفية وأنت في {p} طُلب {len(got)} ملفًا لا مكان لها')   # ملف لطلب الصفحة وملف لطلبنا
    cdp.send('Storage.overrideQuotaForOrigin', {'origin': origin}); before = len(pg.evaluate(SAVED)); ask(); until(lambda: len(pg.evaluate(SAVED)) > before + 20, 'يكمل الحفظ بعد أن اتسع المكان', timeout=30)


@case('الصفحة تطلب الحفظ في الخلفية بعد ثوانٍ من فتحها، إلا مع «توفير البيانات»')
def background(t):
    for save_data in (False, True):
        c = t.ctx(sw=True); c.clock.install()
        c.add_init_script("Object.defineProperty(navigator, 'connection', { value: { saveData: %s, effectiveType: '4g', addEventListener() {} } }); const sw = (window.ServiceWorker || { prototype: {} }).prototype, post = sw.postMessage; sw.postMessage = function (m, ...a) { (window.__asked = window.__asked || []).push(m); return post.call(this, m, ...a); };" % str(save_data).lower())
        pg = t.open('l2/', c); pg.wait_for_function('navigator.serviceWorker.controller', timeout=20000)
        for _ in range(8): pg.clock.run_for(1000); pg.evaluate('navigator.serviceWorker.ready.then(() => 1)')
        asked = [m for m in pg.evaluate('window.__asked || []') if m.get('type') == 'warm']
        eq([m['lang'] for m in asked[:1]], [] if save_data else [t.lang], f'طلب الحفظ (توفير البيانات: {save_data})')
        c.close()


@case('واجبات الأسبوع بلا اتصال: آخر نسخة وصلت تظهر، و«أنهيتُ» يُحفظ')
def homework(t):
    t.allow('ERR_', '503', '500 /')
    both = lambda s: {'ar': s, 'tr': s}
    week = {'title': both('E2E'), 'sub': both('e2e'), 'days': [{'date': f'2027-03-0{i}', 'segment': both(f'E2E {i}'), 'amal': both(f'amal {i}'), 'ilm': both(f'ilm {i}')} for i in range(1, 6)]}
    t.publish({'tasks.json': lambda s: json.dumps({'weeks': [week]})})
    pg = device(t, path='tasks.html', now='2027-03-03T10:00:00+03:00'); pg.reload(); pg.wait_for_selector('.daytabs'); saved(pg, 'tasks.json', t.pre + 'tasks.html')
    text = pg.inner_text('main'); t.srv.down = True; pg.reload(); pg.wait_for_selector('.daytabs')
    eq(pg.inner_text('main'), text, 'الواجبات بلا اتصال')
    ok('amal 3' in text, 'واجب اليوم'); pg.click('.tday:visible .donebtn'); pg.reload(); pg.wait_for_selector('.daytabs'); ok('done' in pg.locator('.daytabs .today').get_attribute('class'), 'علامة «أنهيتُ» بعد إعادة الفتح بلا اتصال')
    t.srv.down = False; t.srv.rule('.*', status=500); pg.reload(); pg.wait_for_selector('.daytabs'); ok('amal 3' in pg.inner_text('main'), 'الواجبات والخادم يردّ بخطأ')


@case('نسخة جديدة من الموقع: تصل وحدها، ولا تجتمع صفحة قديمة وتنسيق جديد، ولا يُنزَّل إلا ما تغيّر')
def new_version(t):
    page = t.pre + 'l1/text.html'
    pg = device(t); go(pg, t.url('l1/text.html')); saved(pg, page); go(pg, t.url('l1/')); saved(pg, t.pre + 'l1/index.html'); eq(pg.evaluate(WHICH), ['1', '1'], 'قبل النشر')
    until(lambda: pg.evaluate("async () => (await navigator.serviceWorker.getRegistration()).active.state") == 'activated', 'النسخة الأولى')
    t.publish({page: MARK_PAGE, 'assets/site.css': MARK_CSS}); t.srv.log.clear()
    eq(update(pg, t.url('l1/text.html')), 'activated', 'النسخة الجديدة')
    eq(pg.evaluate(WHICH), ['1', '1'], 'أول فتح بعد النشر: النسخة المحفوظة كاملة، ولا تتبدل والطالب يقرأ')
    go(pg, t.url('l1/text.html')); eq(pg.evaluate(WHICH), ['2', '2'], 'الفتح التالي: النسخة الجديدة كاملة')
    eq(t.srv.hits(r'^/(assets/site\.js|tr/index\.html|index\.html|l1/index\.html|tr/l1/index\.html)$'), [], 'ملفات لم تتغير نُزّلت من جديد')
    t.srv.down = True; go(pg, t.url('l1/text.html')); eq(pg.evaluate(WHICH), ['2', '2'], 'الجديدة بلا اتصال')
    eq(go(pg, t.url('l1/')), 200, 'صفحة لم تتغير ما زالت محفوظة')


@case('النشر لم يكتمل على الخادم بعد: يبقى القارئ على النسخة السابقة كاملة، ثم تصل الجديدة')
def half_published(t):
    page = t.pre + 'l1/text.html'
    t.allow('ERR_')
    pg = device(t); go(pg, t.url('l1/text.html')); saved(pg, page)
    new = t.publish({page: MARK_PAGE, 'assets/site.css': MARK_CSS}, late=('assets/site.css', page))
    for _ in range(2): eq((update(pg, t.url('l1/text.html')), pg.evaluate(WHICH)), ('redundant', ['1', '1']), 'أثناء النشر')
    t.srv.down = True; go(pg, t.url('l1/text.html')); eq(pg.evaluate(WHICH), ['1', '1'], 'والسابقة تعمل بلا اتصال'); t.srv.down = False
    t.srv.over = new
    eq(update(pg, t.url('l1/text.html')), 'activated', 'بعد اكتمال النشر'); go(pg, t.url('l1/text.html')); eq(pg.evaluate(WHICH), ['2', '2'], 'الفتح التالي')


@case('انقطع الاتصال في وسط تحميل صفحة: لا تُحفظ ناقصة، وتُفتح كاملة إذا عاد')
def cut_in_the_middle(t):
    t.allow('ERR_', '503')
    pg = device(t); t.srv.rule(t.pre + r'l2/text\.html$', half=1); n = len(t.srv.log)
    try: pg.goto(t.url('l2/text.html'), wait_until='commit')
    except Exception as e: ok('ERR_' in str(e), str(e)[:200])
    ok(any(x[1].endswith('l2/text.html') for x in t.srv.log[n:]), 'طُلبت الصفحة'); pg.wait_for_timeout(300)
    t.srv.rules.clear(); go(pg, t.url('')); ok(t.pre + 'l2/text.html' not in pg.evaluate(SAVED), 'حُفظت صفحة ناقصة')
    go(pg, t.url('l2/text.html')); ok(pg.is_visible('.prose h2') and pg.locator('footer').count(), 'الصفحة كاملة'); saved(pg, t.pre + 'l2/text.html')
    t.srv.rule(t.pre + r'l2/text\.html$', half=1); eq(go(pg, t.url('l2/text.html')), 200, 'المحفوظة لا تتأثر بانقطاع جديد'); ok(pg.locator('footer').count(), 'كاملة')


@case('خادم بطيء: الصفحة المحفوظة تظهر حالًا، وعند إعادة التحميل بعد ثانيتين ونصف على الأكثر لا بعد انتظار الخادم')
def slow_server(t):
    t.allow('ERR_')
    pg = device(t); go(pg, t.url('l1/')); saved(pg, t.pre + 'l1/index.html')
    t.srv.rule(r'.*', delay=7)
    ms = lambda f: pg.evaluate('0') or (lambda a: (f(), pg.evaluate('performance.now()'))[1])(0)
    took = ms(lambda: pg.goto(t.url('l1/'), wait_until='domcontentloaded')); ok(took < 1500, f'المحفوظة بعد {took:.0f} مث')
    took = ms(lambda: pg.reload(wait_until='domcontentloaded')); ok(took < 5000, f'إعادة التحميل بعد {took:.0f} مث')


@case('خطأ في الخادم (500) عند إعادة التحميل: تظهر النسخة المحفوظة لا صفحة الخطأ. أما طلب الدخول (401) فيظهر كما هو')
def server_error(t):
    t.allow('500 /', '401 /')
    pg = device(t); go(pg, t.url('l1/')); saved(pg, t.pre + 'l1/index.html')
    t.srv.rule(r'\.html$|/$', status=500)
    eq(go(pg, t.url('l1/')), 200, 'فتح صفحة محفوظة'); pg.reload(); eq(pg.locator('.hxst').count(), 4, 'محطات الدرس بعد إعادة التحميل')
    eq(go(pg, t.url('l3/qa.html')), 500, 'صفحة غير محفوظة: رد الخادم كما هو')
    t.srv.rules.clear(); t.srv.rule(r'\.html$|/$', status=401)   # يوم تصير الدروس خلف الحسابات: الخادم يردّ بصفحة الدخول
    go(pg, t.url('l1/')); pg.reload(); eq(pg.locator('.hxst').count(), 0, 'صفحة الدخول لا الدرس المحفوظ')


if __name__ == '__main__': main(__file__)
