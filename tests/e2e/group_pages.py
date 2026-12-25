# -*- coding: utf-8 -*-
"""كل صفحة في الموقع المولَّد، من الهاتف الصغير إلى الحاسوب: بلا أخطاء، ولا ملف ناقص، ولا تجاوز أفقي،
ولغتها واتجاهها صحيحان، وعنوان رئيس واحد، وروابطها كلها تصل، وزر اللغة يفتح الصفحة نفسها باللغة الأخرى."""
import os, re, urllib.parse, urllib.request
from lib import arabic, case, eq, main, ok

WIDTHS = (320, 360, 390, 412, 768, 1366)
# صفحة من كل نوع
KINDS = ('', 'la-ilaha.html', 'fiqh-muyassar.html', 'tasks.html', 'hadith.html', 'cards.html', 'quiz-all.html', 'map.html', 'privacy.html',
         'l1/', 'l1/text.html', 'l1/qa.html', 'l1/quiz.html', 'l1/summary.html', 'l1/slides.html', 'f1/sharh.html')
IDS = {}   # الملف ← معرّفات أقسامه


def pages(t):
    """صفحات اللغة من الموقع المولَّد نفسه، لا من قائمة مكتوبة باليد."""
    if t.run.server:
        root, out = t.run.a.site, []
        for dp, _, fs in os.walk(root):
            out += [os.path.relpath(os.path.join(dp, f), root).replace(os.sep, '/') for f in fs if f.endswith('.html') and not f.startswith('_')]
    else:
        out = listed(t) + ['404.html']
    return sorted(p for p in out if p.startswith('tr/') == (t.lang == 'tr'))


def listed(t):
    """ما في خريطة الموقع sitemap.xml."""
    xml = urllib.request.urlopen(t.base + 'sitemap.xml').read().decode()
    out = [urllib.parse.urlsplit(u).path.lstrip('/') for u in re.findall(r'<loc>([^<]+)</loc>', xml)]
    return [p + 'index.html' if p == '' or p.endswith('/') else p for p in out]


def ids(t, path):
    if path not in IDS:
        with urllib.request.urlopen(t.base + path) as r: s = r.read().decode()
        IDS[path] = set(re.findall(r'\sid="([^"]+)"', s)) | set(re.findall(r'\sdata-v="([^"]+)"', s))   # data-v: أقسام صفحة الحديث
    return IDS[path]


LOOK = '''() => {
  const me = document.documentElement.lang, al = {};
  document.querySelectorAll('link[rel=alternate][hreflang]').forEach(l => al[l.hreflang] = new URL(l.href).pathname);
  return { lang: me, dir: getComputedStyle(document.documentElement).direction, title: document.title, al,
    h1: [...document.querySelectorAll('h1')].filter(e => !e.closest('#gate')).map(e => e.textContent.trim()),
    tongue: [...document.querySelectorAll('a[lang]')].filter(a => a.lang !== me).map(a => a.href),
    links: [...document.querySelectorAll('a[href]')].map(a => a.href),
    imgs: [...document.images].filter(i => i.complete && !i.naturalWidth && i.currentSrc).map(i => i.currentSrc) };
}'''
# التجاوز يُقاس بعرض الشاشة المطلوب لا بـ innerWidth: على الهاتف يكبر innerWidth مع المحتوى فيختفي العيب
WIDE = '''w => {
  const over = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - w;
  if (over <= 1) return null;
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\\s+/).join('.') : '');
  return over + 'px ' + [...document.body.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > w + 1 || r.left < -1); }).slice(0, 3).map(name).join(' ، ');
}'''


@case('كل صفحة سليمة: بلا أخطاء، ولغتها واتجاهها وعنوانها صحيحة، ولا تجاوز أفقي من 320 إلى 1366، وروابطها تصل، ولها نظير باللغة الأخرى')
def every_page(t):
    todo, bad, titles = pages(t), [], {}
    ok(len(todo) > 60, f'عدد الصفحات أقل من المتوقع: {len(todo)}')
    pg = t.ctx(motion=True).new_page()
    for path in todo:
        no = lambda what: bad.append(f'{path}: {what}')
        t.errors.clear()
        pg.set_viewport_size({'width': 390, 'height': 844})
        r = pg.goto(t.base + path)
        if r.status != 200: no(f'رد الخادم {r.status}')
        x = pg.evaluate(LOOK)
        if (x['lang'], x['dir']) != (t.lang, t.ar('rtl', 'ltr')): no(f"اللغة {x['lang']} والاتجاه {x['dir']}")
        if len(x['h1']) != 1 or not x['h1'][0]: no(f"العنوان الرئيس يجب أن يكون واحدًا: {x['h1']}")
        if not x['title'].strip(): no('بلا عنوان في شريط المتصفح')
        titles.setdefault(x['title'], []).append(path)
        if x['imgs']: no(f"صورة لا تظهر: {x['imgs'][:3]}")
        for s in arabic(pg): no(s)
        if path != '404.html':
            twin = path[3:] if t.lang == 'tr' else 'tr/' + path
            tongue = twin + ('#1' if path.endswith('slides.html') else '')          # الشرائح: الشريحة نفسها باللغة الأخرى
            if not x['tongue'] or set(x['tongue']) != {t.base + tongue}: no(f"زر اللغة يفتح {x['tongue']} بدل {tongue}")
            if x['al'] and x['al'] != {t.ar('tr', 'ar'): '/' + twin}: no(f"النسخة الأخرى المعلنة لمحركات البحث: {x['al']}")
            try: ids(t, twin)
            except Exception: no(f'لا نظير لها باللغة الأخرى: {twin}')
        for w in WIDTHS:
            pg.set_viewport_size({'width': w, 'height': 844 if w < 900 else 768})
            over = pg.evaluate(WIDE, w)
            if over: no(f'تجاوز أفقي عند العرض {w}: {over}')
        for h in {h for h in x['links'] if h.startswith(t.base)}:
            p, _, frag = urllib.parse.unquote(h[len(t.base):]).partition('#')
            p = p.split('?')[0]
            if p == '' or p.endswith('/'): p += 'index.html'
            try: there = ids(t, p) if p.endswith('.html') else urllib.request.urlopen(urllib.request.Request(t.base + urllib.parse.quote(p), method='HEAD')) and None
            except Exception as e: no(f'رابط لا يصل: {p} ({e})'); continue
            if frag and there is not None and frag not in there and not (p.endswith('map.html') and re.fullmatch(r'l\d+', frag) or p.endswith('slides.html') and frag.isdecimal()): no(f'رابط إلى قسم غير موجود: {p}#{frag}')
        for e in dict.fromkeys(t.left()): no(e)
    t.errors.clear()
    bad += [f'عنوان واحد «{ti}» لصفحات مختلفة: {ps}' for ti, ps in titles.items() if len(ps) > 1]
    out = {urllib.parse.urlsplit(u).netloc for u in t.outside} - {'static.cloudflareinsights.com'}
    if out: bad.append(f'الصفحات تطلب خدمة خارجية جديدة: {sorted(out)}')
    ok(not bad, f'{len(bad)} ملاحظة في {len(todo)} صفحة:\n      ' + '\n      '.join(bad[:60]))


@case('خريطة الموقع sitemap.xml فيها كل الصفحات المنشورة ولا غيرها')
def sitemap(t):
    t.srv
    want = {p for p in pages(t) if p != '404.html'}
    have = {p for p in listed(t) if p.startswith('tr/') == (t.lang == 'tr')}
    eq(sorted(want ^ have), [], 'الفرق بين خريطة الموقع والصفحات')


@case('زر اللغة في كل نوع من الصفحات: يفتح الصفحة نفسها باللغة الأخرى، ثم يعود إليها')
def language_button(t):
    pg = t.ctx().new_page()
    pg.add_locator_handler(pg.locator('dialog.wknote[open]'), lambda d: d.locator('button').click())   # تنبيه الواجبات: يُغلق كما يغلقه الطالب
    for path in KINDS:
        phone = path not in ('l1/text.html', 'f1/sharh.html')   # صفحتا القراءة على الهاتف بلا شريط علوي (تصميم معتمد)
        pg.set_viewport_size({'width': 390, 'height': 844} if phone else {'width': 1366, 'height': 768})
        pg.goto(t.url(path))
        first = pg.url
        for want in (t.ar('tr', 'ar'), t.lang):
            with pg.expect_navigation(): pg.locator('#intro a[lang]' if path == 'map.html' else 'a[lang]:visible').first.click()
            eq(pg.evaluate('document.documentElement.lang'), want, f'لغة الصفحة بعد الضغط في {path or "الرئيسية"}')
        eq(pg.url.replace('index.html', ''), first.replace('index.html', ''), f'الرجوع إلى الصفحة الأولى من {path or "الرئيسية"}')


@case('الوضع الداكن: يُحفظ ويبقى في كل نوع من الصفحات')
def dark_theme(t):
    c = t.ctx()
    pg = c.new_page()
    pg.goto(t.url('la-ilaha.html'))
    light = pg.evaluate('getComputedStyle(document.body).backgroundColor')
    pg.click('#themeBtn')
    ok(pg.evaluate('getComputedStyle(document.body).backgroundColor') != light, 'لون الخلفية لم يتغير بعد الضغط')
    for path in KINDS:
        if path.endswith('slides.html'): continue   # للشرائح ألوانها الثابتة
        pg.goto(t.url(path))
        eq(pg.evaluate('document.documentElement.dataset.theme'), 'dark', f'الوضع في {path or "الرئيسية"}')
    pg.goto(t.url('la-ilaha.html')); pg.click('#themeBtn'); pg.reload()
    eq(pg.evaluate('getComputedStyle(document.body).backgroundColor'), light, 'لون الخلفية بعد الرجوع إلى الوضع الفاتح')


@case('الهاتف: أزرار الشريط العلوي (الوضع الليلي، واللغة، وسهم الرجوع) لا يغطي أحدها الآخر، وزر الوضع الليلي يعمل في كل نوع من الصفحات')
def phone_buttons(t):
    c, bad = t.ctx(), []
    c.add_init_script('HTMLDialogElement.prototype.showModal = () => {}')   # تنبيه الواجبات يفتح بعد التحميل فيغطي الصفحة كلها، وله اختباره
    pg = c.new_page()
    for path in KINDS:
        if path in ('l1/text.html', 'f1/sharh.html', 'l1/slides.html', 'map.html'): continue   # بلا شريط علوي على الهاتف (تصميم معتمد)
        pg.goto(t.url(path)); name = path or 'الرئيسية'
        for w in (320, 390, 412, 760):
            pg.set_viewport_size({'width': w, 'height': 844})
            bad += [f'{name} ({w}): {x}' for x in pg.evaluate("""() => [['زر الوضع الليلي', '#themeBtn'], ['زر اللغة', '.bar nav a.lang'], ['سهم الرجوع', '.hxback']].filter(([n, s]) => {
              const e = document.querySelector(s); if (!e || !e.checkVisibility()) return s === '#themeBtn';
              const r = e.getBoundingClientRect(); return [.2, .5, .8].some(x => !e.contains(document.elementFromPoint(r.x + r.width * x, r.y + r.height / 2))); }).map(([n]) => n)""")]
        was = pg.evaluate('document.documentElement.dataset.theme')
        if not bad: pg.click('#themeBtn'); eq(pg.evaluate('document.documentElement.dataset.theme'), 'light' if was == 'dark' else 'dark', f'الوضع بعد الضغط في {name}')
    eq(bad, [], 'أزرار لا تُرى أو يغطيها غيرها')


@case('عنوان غير موجود: صفحة «غير موجودة» باللغتين، وفيها طريق إلى الرئيسية')
def not_found(t):
    t.allow(r'^404 ')
    pg = t.ctx().new_page()
    for path in ('no-such-page.html', 'l1/no-such-page.html'):
        eq(pg.goto(t.url(path)).status, 404, 'رد الخادم')
        text = pg.inner_text('main')
        ok('الصفحة غير موجودة' in text and 'Sayfa bulunamadı' in text, 'النص باللغتين')
    pg.click(f'main a[href="{t.ar("index.html", "tr/index.html")}"]')
    pg.wait_for_selector('#libQ')
    eq(pg.evaluate('document.documentElement.lang'), t.lang, 'لغة الصفحة الرئيسية')


if __name__ == '__main__': main(__file__)
