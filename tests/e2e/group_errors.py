# -*- coding: utf-8 -*-
"""الأخطاء: ماذا يرى الطالب إذا طلب صفحة غير موجودة، أو وصله ملف تالف، أو لم يصل ملف البرمجة أو الصور.
وما سواها في مجموعاته: الذاكرة الفاسدة والممتلئة والممنوعة (progress)، وانقطاع الاتصال وخطأ الخادم (offline وtasks وsearch)، وتعطل الصوت والفيديو (media)."""
import re
from lib import case, eq, ls, main, ok, tab_to, until

READ = ('', 'la-ilaha.html', 'l1/', 'l1/text.html', 'l1/qa.html', 'l1/summary.html', 'privacy.html', 'credits.html')
# صفحة لا تعمل بلا ملفها، والملف، وعلامة أنها عملت
TOOLS = (('l1/quiz.html', 'site', '.qopt'), ('quiz-all.html', 'site', '.qopt'), ('cards.html', 'site', '#cShow'), ('tasks.html', 'site', '.daytabs, #taskEmpty:not([hidden])'),
         ('l1/slides.html', 'slides', '#svCnt:has-text("/")'), ('map.html#l1', 'map', '#intro.show'), ('hadith.html', 'hadith', 'a.hadday'))
OFF = {'ar': ('لا يوجد اتصال بالإنترنت', 'حاول مرة أخرى'), 'tr': ('İnternet bağlantısı yok', 'Tekrar dene')}   # كلام صفحة «لا اتصال» نفسه


# ما في الرسالة مما لا يُقرأ على خلفيته، والزر الذي لا يبدو زرًا
CLEAR = """() => { const lum = s => { const [r, g, b] = s.match(/[\\d.]+/g).map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; }, far = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
  const box = document.querySelector('#mapoff'), bg = getComputedStyle(box).backgroundColor; return [...box.children].filter(e => { const s = getComputedStyle(e), own = e.tagName === 'BUTTON' ? s.backgroundColor : bg; return own === 'rgba(0, 0, 0, 0)' || far(s.color, own) < 4.5 || (own !== bg && far(own, bg) < 1.5); }).map(e => e.outerHTML); }"""


@case('صفحة غير موجودة داخل مجلد: زر الوضع الليلي يعمل ويبقى، و«تخطَّ إلى المحتوى» يبقى فيها ولا يذهب إلى الرئيسية', langs=None)
def missing_page(t):
    t.allow(r'^404 ')
    pg = t.ctx(1366, 800).new_page(); url = t.srv.base + 'l1/old/no-such-page.html'; pg.goto(url)
    tab_to(pg, '.skip', 3); pg.keyboard.press('Enter'); until(lambda: pg.evaluate("document.activeElement.id === 'main'"), 'المؤشر على المحتوى')
    eq(pg.url.split('#')[0], url, 'بقي في الصفحة نفسها')
    pg.click('#themeBtn'); eq((pg.evaluate('document.documentElement.dataset.theme'), ls(pg, 'wt.theme')), ('dark', 'dark'), 'الوضع الليلي')


@case('لم يصل ملف البرمجة، أو أُوقفت البرمجة في المتصفح: صفحات القراءة تُقرأ كاملة، وروابطها تعمل')
def reading_without_scripts(t):
    t.allow(r'site\.js', 'ERR_')
    words = lambda pg: len(re.findall(r'\w{2,}', pg.inner_text('main')))
    pg, full = t.ctx().new_page(), {}
    for p in READ: pg.goto(t.url(p)); full[p] = words(pg)
    t.srv.rule(r'/site\.js$', cut=1)
    for how in ({}, {'java_script_enabled': False}):
        pg = t.ctx(**how).new_page()
        for p in READ:
            pg.goto(t.url(p)); n = words(pg)
            ok(n >= full[p] * .6 and n > 20, f'{p or "الرئيسية"} {how}: بقي {n} كلمة من {full[p]}')   # واجب اليوم في الرئيسية يأتي بالبرمجة
        pg.goto(t.url('la-ilaha.html')); pg.click('#taghut a[href*="l1/"] >> visible=true >> nth=0'); pg.wait_for_url(re.compile(r'/l1/')); ok(words(pg) > 20, 'الدرس من صفحة السلسلة')


@case('لم يصل ملف الاختبار أو البطاقات أو الواجب أو الشرائح أو الخريطة أو الموسوعة: يُقال ذلك بلغة الصفحة، وزره يفتحها إذا عاد الاتصال')
def tool_without_script(t):
    t.allow('ERR_', r'\.js', "reading 'n'")   # الخريطة بلا بياناتها: الرسالة فوقها
    for p, js, alive in TOOLS:
        pg = t.ctx().new_page(); t.srv.rule(rf'/{js}\.js$', cut=1); pg.goto(t.url(p)); pg.wait_for_selector('#mapoff')
        said, retry = OFF[t.lang]; text = pg.inner_text('#mapoff'); ok(said in text and retry in text, f'{p}: {text}')
        eq(pg.evaluate(CLEAR), [], f'{p}: كلام الرسالة وزرها')
        t.srv.rules.clear(); pg.click('#mapoff button'); pg.wait_for_selector(alive); eq(pg.locator('#mapoff').count(), 0, f'{p}: زالت الرسالة')


@case('فهرس البحث أو بيانات الموسوعة تالفة: رسالة للطالب لا صفحة معطلة')
def broken_data(t):
    t.allow('.*')
    t.srv.rule(r'/search\.json$', body='[{"n": 1, "t": ', type='application/json')
    pg = t.open(''); none = pg.evaluate("document.querySelector('#noResult').textContent")
    pg.fill('#libQ', t.ar('الاستنجاء', 'istincâ')); pg.wait_for_selector('#noResult:not([hidden])'); ok(pg.inner_text('#noResult') != none, 'قيل «لا نتائج» والسبب ملف تالف')
    t.srv.rules.clear(); t.srv.rule(r'/hadith/.*\.json', body='{"v": ', type='application/json')
    pg = t.open('hadith.html'); pg.fill('#hadQ', t.ar('إنما الأعمال بالنيات', 'ameller niyetlere göre')); pg.keyboard.press('Enter')
    said = lambda: (pg.inner_text('#hadStatus') + ' ' + pg.inner_text('#hadOut')).strip()
    until(lambda: re.search(t.ar('اتصال|تعذّر|تعذر', 'bağlantı|yüklen'), said()) and not pg.evaluate("document.querySelector('#hadStatus').className.includes('load')"), 'رسالة الموسوعة', timeout=20)


@case('الصفحة الأخرى للبطاقات تالفة عند تبديل اللغة: البطاقة تبقى كما هي وتكمل')
def broken_twin(t):
    t.allow('.*')
    pg = t.open('cards.html'); pg.wait_for_selector('#cShow'); was = pg.inner_text('#cQ')
    t.srv.rule(r'/cards\.html$', body='<!doctype html><p>', type='text/html')
    pg.click('#cards .qlang button'); until(lambda: not pg.evaluate("document.querySelector('#cards .qlang button').disabled"), 'انتهى الطلب')
    eq(pg.inner_text('#cQ'), was, 'البطاقة نفسها'); pg.click('#cShow'); ok(pg.is_visible('#cOk'), 'تكمل')


@case('لم تصل الصور: أسماء السلاسل والدروس تبقى مقروءة، والصفحة داخل الشاشة')
def images_lost(t):
    t.allow(r'media/', 'ERR_', r'\.(webp|jpg|png|avif)')
    pg = t.ctx().new_page()
    see = "() => [document.documentElement.scrollWidth - document.documentElement.clientWidth, [...document.querySelectorAll('main h1, main h2, main h3, main a')].filter(e => e.getClientRects().length && !e.closest('[aria-hidden=true]')).map(e => e.innerText.trim()).filter(Boolean).join('|')]"
    for p in ('', 'la-ilaha.html', 'l1/'):
        t.srv.rules.clear(); pg.goto(t.url(p)); full = pg.evaluate(see)
        t.srv.rule(r'\.(webp|jpe?g|png|avif)$', cut=1); pg.goto('about:blank'); pg.goto(t.url(p)); eq(pg.evaluate(see), full, f'{p or "الرئيسية"} بلا صور')


if __name__ == '__main__': main(__file__)
