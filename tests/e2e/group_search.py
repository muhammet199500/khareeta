# -*- coding: utf-8 -*-
"""البحث في الرئيسية: كلمة بالتشكيل أو بدونه، والهمزات والتاء المربوطة، وحروف التركية (İ وı)، وكلمات عدة، ولا نتيجة، والأقسام،
والرجوع إلى النتائج نفسها، والاتصال الضعيف."""
import re
from lib import case, eq, main, ok, until

FLAT = r"""s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u064b-\u065f\u0670\u0640’'ʿ‘]/g, '').replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ı/g, 'i').replace(/\s+/g, ' ')"""


def home(t):
    """الرئيسية وقد وصل نص الدروس (يُحمَّل عند أول بحث)."""
    pg = t.open('')
    pg.fill('#libQ', t.ar('الاعتقاد', 'itikad')); pg.wait_for_selector('#inBand:not([hidden])'); pg.fill('#libQ', '')
    return pg


def search(pg, text):
    """يكتب في خانة البحث وينتظر النتيجة، ويرجع روابط كل ما وُجد داخل الدروس."""
    pg.fill('#libQ', text)
    until(lambda: pg.is_visible('#inBand') or pg.is_visible('#noResult'), f'نتيجة البحث عن «{text}»')
    while pg.is_visible('#inMore'): pg.click('#inMore')
    found = pg.eval_on_selector_all('#inHits a', 'l => l.map(a => a.getAttribute("href"))') if pg.is_visible('#inBand') else []
    if found: eq(int(re.search(r'\d+', pg.inner_text('#inCount')).group()), len(found), 'العدد المكتوب فوق النتائج')
    return found


@case('الكلمة نفسها كيفما كُتبت: بالتشكيل وبدونه، وبالهمزة وبدونها، وبالحروف الكبيرة والصغيرة')
def spelling(t):
    pg = home(t)
    for group in t.ar((('الطاغوت', 'الطَّاغُوت', 'الطـاغوت'), ('الاعتقاد', 'الإعتقاد', 'الِاعتقاد'), ('الطهارة', 'الطهاره', 'الطَّهارةِ'), ('معنى', 'معني')),
                      (('itikad', 'İtikad', 'İTİKAD', 'ıtıkad'), ('sığınma', 'siginma', 'SIĞINMA'), ("Allah'tan", 'Allah’tan', 'allahtan'), ('bâtıl', 'batıl', 'BATIL'))):
        found = [search(pg, w) for w in group]
        ok(len(found[0]) > 0 or group[0] == 'sığınma', f'«{group[0]}» بلا نتيجة')
        for w, f in zip(group, found): eq(f, found[0], f'«{w}» مثل «{group[0]}»')


@case('كلمات عدة: كلها في كل نتيجة بأي ترتيب، ومميَّزة في النص المعروض')
def several_words(t):
    pg = home(t)
    a, b = t.ar(('الاعتقاد', 'القلب'), ('itikad', 'kalp'))
    both = search(pg, f'{a} {b}')
    ok(both and set(both) <= set(search(pg, a)) and set(both) <= set(search(pg, b)), 'نتائج الكلمتين من نتائج كل كلمة')
    eq(search(pg, f'  {b}   {a} '), both, 'الترتيب والفراغات لا تغيّر')
    marks = pg.evaluate("f => [...new Set([...document.querySelectorAll('#inHits mark')].map(m => eval(f)(m.textContent)))]", FLAT)
    want = pg.evaluate('([f, l]) => l.map(eval(f))', [FLAT, [a, b]])
    eq(sorted(marks), sorted(want), 'الكلمات المميَّزة')
    eq(pg.evaluate("[...document.querySelectorAll('#inHits .hit')].filter(h => !h.querySelector('mark') || h.querySelector('.hw').textContent.trim().length < 4).length"), 0, 'كل نتيجة فيها الكلمة ومكانها')


@case('النتيجة تفتح الموضع الذي فيه الكلمة، والرجوع يعيد الكلمة والنتائج ومكان الصفحة')
def open_and_back(t):
    pg = home(t)
    word = t.ar('الاعتقاد', 'itikad')
    found = search(pg, word)
    link = pg.locator('#inHits a').nth(5); href = link.get_attribute('href'); link.scroll_into_view_if_needed()
    until(lambda: pg.evaluate('(history.state || {}).libq') == word, 'حفظ الكلمة في سجل المتصفح (بعد ربع ثانية من آخر حرف)')
    y = pg.evaluate('scrollY'); link.click(); pg.wait_for_url('**/' + href)
    got = pg.evaluate("""([f, w]) => { const flat = eval(f), id = decodeURIComponent(location.hash.slice(1)), e = id && document.getElementById(id);
      if (id && !e) return 'لا موضع بهذا الاسم'; let text = e ? e.textContent : document.querySelector('main, article').textContent;
      for (let n = e && e.nextElementSibling; n && n.tagName !== e.tagName; n = n.nextElementSibling) text += ' ' + n.textContent;
      return flat(text).includes(flat(w)); }""", [FLAT, word])
    eq(got, True, f'الكلمة في موضعها {href}')
    pg.go_back(); pg.wait_for_selector('#inHits a')
    eq(pg.input_value('#libQ'), word, 'الكلمة في الخانة'); ok(pg.is_visible('#inBand') and pg.inner_text('#inCount').startswith(str(len(found))), 'النتائج نفسها')
    until(lambda: abs(pg.evaluate('scrollY') - y) < 200 or pg.locator('#inHits a').count() < len(found), f'مكان الصفحة {y}')
    pg.reload(); pg.wait_for_selector('#inHits a'); eq(pg.input_value('#libQ'), word, 'بعد إعادة التحميل')


@case('لا نتيجة: رسالة واضحة، ومسح الخانة يعيد الصفحة كما كانت، والرموز لا تكسر شيئًا')
def nothing(t):
    pg = home(t)
    look = "() => ['.scard', '#latest .lrow'].map(s => [...document.querySelectorAll(s)].filter(e => e.getClientRects().length).length)"
    before = pg.evaluate(look)
    for w in ('قسطنطينبلوري', 'zzqxw', '<img src=x onerror=alert(1)>', '(((', '\\', '&amp;'):
        eq(search(pg, w), [], w); ok(pg.is_visible('#noResult'), f'رسالة «لا نتائج» عند {w}')
    pg.fill('#libQ', '')
    ok(not pg.is_visible('#noResult') and not pg.is_visible('#inBand'), 'بعد المسح'); eq(pg.evaluate(look), before, 'السلاسل والدروس كما كانت')


@case('الأقسام: العدد المكتوب على القسم هو عدد ما يظهر، ويعمل مع البحث')
def categories(t):
    pg = home(t)
    seen = "() => [...document.querySelectorAll('.scard')].filter(e => e.getClientRects().length).length"
    for b in pg.locator('.cats button').all():
        b.click(); eq(pg.evaluate(seen), int(re.search(r'\d+', b.inner_text()).group()), b.inner_text().replace('\n', ' '))
    pg.locator('.cats button[data-cat=fiqh]').click(); search(pg, t.ar('الفقه', 'Fıkhu'))
    eq(pg.evaluate("[...document.querySelectorAll('.scard')].filter(e => !e.hidden).every(e => e.dataset.cat === 'fiqh')"), True, 'القسم المختار وحده')
    pg.locator('.cats button').first.click(); pg.fill('#libQ', ''); ok(pg.evaluate(seen) > 3, 'الكل')


@case('والنتائج في الطريق (اتصال بطيء) لا يقال «لا نتائج»')
def slow_index(t):
    t.srv.rule(r'search\.json$', delay=1.2)
    pg = t.open('')
    pg.evaluate("() => { window.__no = 0; new MutationObserver(() => { if (!document.querySelector('#noResult').hidden) window.__no++; }).observe(document.querySelector('#noResult'), { attributes: true }); }")
    pg.fill('#libQ', t.ar('الاستنجاء', 'istincâ')); pg.wait_for_selector('#inBand:not([hidden])')
    eq(pg.evaluate('window.__no'), 0, 'ظهرت «لا نتائج» لكلمة موجودة')


@case('لم يصل نص الدروس: يُقال إن السبب الاتصال لا «لا نتائج»، والبحث يعمل إذا عاد الاتصال من غير إعادة فتح الصفحة')
def failed_index(t):
    t.allow('search.json', 'ERR_')
    t.srv.rule(r'search\.json$', cut=1)
    pg = t.open('')
    word = t.ar('الاستنجاء', 'istincâ')
    none = pg.evaluate("document.querySelector('#noResult').textContent")
    pg.fill('#libQ', word); pg.wait_for_selector('#noResult:not([hidden])')
    said = pg.inner_text('#noResult'); ok(said != none and re.search(t.ar('الاتصال', 'bağlantı'), said), f'الرسالة: {said}')
    n = len(t.srv.hits(r'search\.json$')); pg.wait_for_timeout(700); ok(len(t.srv.hits(r'search\.json$')) == n, 'لا يُعاد الطلب بلا توقف')
    t.srv.rules.clear(); pg.evaluate("dispatchEvent(new Event('online'))")          # عاد الاتصال والكلمة مكتوبة
    pg.wait_for_selector('#inBand:not([hidden])', timeout=3000); ok(not pg.is_visible('#noResult'), 'زالت الرسالة')
    pg.fill('#libQ', 'zzqxw'); pg.wait_for_selector('#noResult:not([hidden])'); eq(pg.inner_text('#noResult'), none, 'كلمة لا وجود لها: «لا نتائج» كما كانت')


@case('لم يصل نص الدروس ثم كتب الطالب كلمة أخرى وقد عاد الاتصال: تُطلب الدروس من جديد')
def failed_then_typed(t):
    t.allow('search.json', 'ERR_'); t.srv.rule(r'search\.json$', cut=1)
    pg = t.open(''); pg.fill('#libQ', t.ar('الوضوء', 'abdest')); pg.wait_for_selector('#noResult:not([hidden])'); t.srv.rules.clear()
    pg.fill('#libQ', t.ar('الاستنجاء', 'istincâ')); pg.wait_for_selector('#inBand:not([hidden])', timeout=3000)


if __name__ == '__main__': main(__file__)
