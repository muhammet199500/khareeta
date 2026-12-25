# -*- coding: utf-8 -*-
"""تقدّم الطالب المحفوظ على جهازه: «أنهيتُ»، وعلامات الأدوات، ومحطات الدرس والسلسلة، و«تابع من حيث وقفت»، والمسح،
وبقاؤه بعد إعادة التحميل وبين اللغتين، وسلامة الصفحات حين تفسد الذاكرة أو تمتلئ أو تُمنع."""
import json, re
from lib import case, eq, ls, main, ok, until

KEY = 'wt.progress.v1'
TOOLS = ('text', 'slides', 'map', 'qa', 'quiz')
FULL = {k: 1 for k in TOOLS}


def pressed(pg, sel): return pg.get_attribute(sel, 'aria-pressed') == 'true'


@case('«أنهيتُ» في الدرس المكتوب: يُحفظ، ويبقى بعد إعادة التحميل، ويظهر في صفحة الدرس والسلسلة وباللغة الأخرى، والضغطة الثانية تتراجع عنه')
def done_button(t):
    c = t.ctx()
    pg = t.open('l1/text.html', c)
    b = '.donebtn[data-done="1:text"]'
    ok(not pressed(pg, b), 'الزر غير مضغوط أول مرة')
    pg.click(b)
    eq(pg.inner_text(b), pg.get_attribute(b, 'data-on'), 'نص الزر بعد الضغط')
    pg.reload()
    ok(pressed(pg, b), 'الزر يبقى مضغوطًا بعد إعادة التحميل')
    eq(ls(pg, KEY), {'1': {'text': 1}}, 'المحفوظ')
    for lang in ('ar', 'tr'):
        pg.goto(t.url('l1/', lang))
        eq(pg.locator('a.tool.done').evaluate_all('a => a.map(x => x.getAttribute("href"))'), ['text.html'], f'الأدوات المنجزة في صفحة الدرس {lang}')
        pg.goto(t.url('la-ilaha.html', lang))
        ok(pg.is_visible('.lprog[data-lesson="1"]') and '1' in pg.inner_text('.lprog[data-lesson="1"]'), f'شريط الدرس في صفحة السلسلة {lang}')
        ok(not pg.is_visible('.lprog[data-lesson="2"]'), 'لا شريط لدرس لم يبدأ')
    pg.goto(t.url('l1/text.html')); pg.click(b)
    pg.goto(t.url('l1/'))
    eq(pg.locator('a.tool.done').count(), 0, 'لا علامة بعد التراجع')


@case('كل صفحة أداة تحفظ لدرسها هي: رقم الدرس واسم الأداة في زر «أنهيتُ» صحيحان')
def done_numbers(t):
    import urllib.request
    bad = []
    for slug, n in t.lessons().items():
        for page, k in (('index', 'lesson'), ('text', 'text'), ('slides', 'slides'), ('qa', 'qa')):
            with urllib.request.urlopen(t.url(f'{slug}/{page}.html')) as r: s = r.read().decode()
            got = set(re.findall(r'data-done="(\d+:\w+)"', s))
            if got != {f'{n}:{k}'}: bad.append(f'{slug}/{page}: {sorted(got)}')
        with urllib.request.urlopen(t.url(f'{slug}/quiz.html')) as r: s = r.read().decode()
        if re.findall(r'id="quiz"[^>]*data-lesson="(\d+)"', s) != [str(n)]: bad.append(f'{slug}/quiz')
    eq(bad, [], 'أزرار تحفظ لغير درسها')


@case('محطات الدرس: «ابدأ» ثم «تابع» إلى أول أداة لم تُنه، ثم اكتمال المحطات، ثم «أنهيتُ هذا الدرس» يظهر في السلسلة')
def lesson_journey(t):
    c = t.ctx()
    pg = t.open('l1/', c)
    go = lambda: pg.get_attribute('.hxgo', 'href').replace(t.base, '')
    states = lambda: pg.locator('.hxj li').evaluate_all('l => l.map(x => x.dataset.state)')
    eq((states(), go()), (['here', 'todo', 'todo', 'todo'], t.pre + 'l1/text.html'), 'أول زيارة')
    g0, g1, g2 = (pg.get_attribute('.hxgo', f'data-g{i}') for i in range(3))
    ok(pg.inner_text('.hxgo').startswith(g0), 'كلمة «ابدأ»')
    # كل أداة تُنهى يتقدّم معها زر «تابع» إلى التي بعدها
    order = pg.locator('.hxst a.tool').evaluate_all('l => l.map(a => a.getAttribute("href"))')
    names = {'text.html': 'text', 'slides.html': 'slides', '../map.html#l1': 'map', 'qa.html': 'qa', 'quiz.html': 'quiz'}
    eq(sorted(order), sorted(names), 'أدوات الدرس')
    have = {}
    for i, h in enumerate(order[:-1]):
        have[names[h]] = 1
        pg.evaluate('([k, v]) => localStorage.setItem(k, v)', [KEY, json.dumps({'1': have})]); pg.reload()
        want = order[i + 1].replace('../', '') if '..' in order[i + 1] else 'l1/' + order[i + 1]
        eq(go(), t.pre + want, f'«تابع» بعد إنهاء {h}')
        ok(pg.inner_text('.hxgo').startswith(g1), 'كلمة «تابع»')
    have[names[order[-1]]] = 1
    pg.evaluate('([k, v]) => localStorage.setItem(k, v)', [KEY, json.dumps({'1': have})]); pg.reload()
    eq(states(), ['done'] * 4, 'المحطات كلها منجزة')
    ok(pg.inner_text('.hxgo').startswith(g2), 'كلمة «راجع» بعد الاكتمال')
    pg.click('.donebtn[data-done="1:lesson"]')
    pg.goto(t.url('la-ilaha.html'))
    eq(pg.locator('.hxsj li[data-lesson]').evaluate_all('l => l.map(x => x.dataset.state)'), ['done', 'here', 'todo'], 'دروس السلسلة')
    eq(go(), t.pre + 'l2/index.html', '«تابع» في السلسلة إلى الدرس الثاني')
    ok(pg.is_visible('.lprog[data-lesson="1"] .lesson-ok'), 'علامة الدرس المكتمل')
    pg.goto(t.url())
    card = pg.locator('.sprog[data-lessons]:visible')
    eq(card.count(), 1, 'بطاقة السلسلة في الرئيسية تعرض التقدّم')
    ok('1' in card.first.inner_text(), 'عدد الدروس المكتملة في بطاقة السلسلة')


@case('السلسلة كلها مكتملة: كل الدروس منجزة وزر «راجع»، في السلسلتين')
def series_complete(t):
    for page, first in (('la-ilaha.html', 'l'), ('fiqh-muyassar.html', 'f')):
        nums = [n for s, n in t.lessons().items() if s[0] == first]
        pg = t.open(page, store={KEY: {str(n): dict(FULL, lesson=1) for n in nums}})
        eq(set(pg.locator('.hxsj li[data-lesson]').evaluate_all('l => l.map(x => x.dataset.state)')), {'done'}, f'دروس {page}')
        eq(pg.locator('.hxsj li[data-lesson]').count(), len(nums), 'عدد الدروس')
        ok(pg.inner_text('.hxgo').startswith(pg.get_attribute('.hxsj', 'data-g2')), 'زر «راجع»')


@case('«تابع من حيث وقفت» في الرئيسية: يفتح آخر صفحة درس قرأها الطالب بلغته')
def continue_band(t):
    c = t.ctx()
    pg = t.open('', c)
    ok(not pg.is_visible('#contBand'), 'لا يظهر لمن لم يبدأ')
    pg.goto(t.url('f2/')); pg.goto(t.url('l2/qa.html')); pg.goto(t.url())
    ok(pg.is_visible('#contBand'), 'يظهر بعد فتح درس')
    pg.click('#contA'); pg.wait_for_load_state()
    eq(pg.url.replace(t.base, ''), t.pre + 'l2/qa.html', 'الصفحة التي فُتحت')
    pg.goto(t.url('', 'ar' if t.lang == 'tr' else 'tr'))
    ok(not pg.is_visible('#contBand'), 'لكل لغة موضعها')


@case('ما حفظه هاتف الطالب من قبل يُقرأ كما هو: «تابع من حيث توقفت»، وحجم الخط، والوضع الليلي')
def yesterday(t):
    # القيم مكتوبة هنا كما تكتبها النسخة المنشورة، لا كما يكتبها كود اليوم: من غيّر اسمًا منها أضاع على الطلاب ما حفظوه
    pg = t.open(store={f'wt.last.{t.lang}': {'n': '2', 'p': 'l2/qa.html'}, 'wt.fs': 3, 'wt.theme': 'dark'}); ok(pg.is_visible('#contBand'), 'بطاقة «تابع»'); eq(pg.evaluate('document.documentElement.dataset.theme'), 'dark', 'الوضع الليلي')
    pg.click('#contA'); pg.wait_for_load_state(); eq(pg.url.replace(t.base, ''), t.pre + 'l2/qa.html', 'الصفحة التي توقف عندها')
    size = "parseFloat(getComputedStyle(document.querySelector('.prose')).fontSize)"; pg.goto(t.url('l1/text.html')); big = pg.evaluate(size)
    pg.evaluate("localStorage.removeItem('wt.fs')"); pg.reload(); ok(big > pg.evaluate(size), 'حجم الخط الكبير')


@case('مسح التقدّم: يسأل أولًا، والإلغاء لا يمسح شيئًا، والموافقة تمسح')
def reset(t):
    pg = t.open('la-ilaha.html', store={KEY: {'1': dict(FULL, lesson=1)}})
    asked = []
    pg.once('dialog', lambda d: (asked.append(d.message), d.dismiss()))
    pg.click('#progReset')
    ok(asked and asked[0].strip(), 'سؤال قبل المسح')
    ok(ls(pg, KEY), 'الإلغاء يُبقي التقدّم')
    pg.once('dialog', lambda d: d.accept())
    pg.click('#progReset')
    ok(not ls(pg, KEY), 'التقدّم مُسح')
    ok(not pg.is_visible('.lprog[data-lesson="1"]') and not pg.is_visible('#progReset'), 'الصفحة تعود كأول زيارة')


@case('حجم الخط: يكبر ويصغر ويُحفظ لكل صفحات القراءة')
def font_size(t):
    c = t.ctx()
    pg = t.open('l1/text.html', c)
    size = lambda: pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.prose')).fontSize)")
    s0 = size()
    pg.click('.fs-ctl [data-fs="1"]'); s1 = size()
    ok(s1 > s0, f'الخط لم يكبر: {s0} ← {s1}')
    pg.goto(t.url('l2/text.html'))
    eq(size(), s1, 'حجم الخط في درس آخر')
    for _ in range(4):
        if pg.is_enabled('.fs-ctl [data-fs="-1"]'): pg.click('.fs-ctl [data-fs="-1"]')
    ok(not pg.is_enabled('.fs-ctl [data-fs="-1"]') and size() < s0, 'أصغر حجم، وزر التصغير يتوقف عنده')


BAD = ('{not json', 'null', '[]', '"text"', '{"1":null}', '{"1":{"best":null,"text":1}}', '{"q1-1":null,"j1":3}')


@case('ذاكرة فاسدة في أي مفتاح: كل الصفحات تُفتح بلا خطأ برمجي')
def corrupt_storage(t):
    keys = (KEY, 'wt.cards.v1', 'wt.tasks.v1', 'wt.tasklog.v1', 'wt.last.' + t.lang, 'wt.fs', 'wt.theme', 'wt.remind.id', 'tvh_d', 'tvh_wknote', 'wt.mo.done')
    paths = ('', 'la-ilaha.html', 'l1/', 'l1/text.html', 'l1/quiz.html', 'cards.html', 'tasks.html', 'l1/slides.html', 'map.html#l1')
    found = []
    for v in BAD:
        c = t.ctx(store={k: v for k in keys}, now='2026-12-22T10:00:00+03:00')
        pg = c.new_page()
        for path in paths:
            t.errors.clear()
            pg.goto(t.url(path))
            if path == 'tasks.html': until(lambda: pg.locator('#taskList .tday').count() or t.left(), 'ظهور الواجب')
            found += [f'{v} ← {e}' for e in dict.fromkeys(t.left())]
        c.close()
    t.errors.clear()
    eq(found, [], 'أخطاء برمجية مع ذاكرة فاسدة')


@case('ذاكرة ممتلئة أو ممنوعة: الصفحات تُفتح وتعمل، وإن لم يمكن الحفظ')
def full_storage(t):
    c = t.ctx()
    pg = t.open('l1/text.html', c)
    left = pg.evaluate("""() => { let s = 'x'.repeat(1 << 20), i = 0; while (s.length) { try { localStorage.setItem('fill' + i++, s); } catch (e) { s = s.slice(0, s.length >> 1); } } return i; }""")
    ok(left > 3, 'امتلأت الذاكرة فعلًا')
    for path, act in (('l1/text.html', '.donebtn'), ('l1/', '.donebtn.big'), ('cards.html', '#cShow'), ('l1/quiz.html', '.qopt >> nth=0')):
        pg.goto(t.url(path)); pg.click(act)
    ok(pg.is_visible('#qfb') and pg.is_visible('#qnext'), 'الاختبار يعمل والذاكرة ممتلئة')
    # متصفح يمنع التخزين كله
    c = t.ctx()
    c.add_init_script("for (const k of ['localStorage', 'sessionStorage']) Object.defineProperty(window, k, { get() { throw new DOMException('denied', 'SecurityError'); } });")
    pg = c.new_page()
    for path in ('', 'la-ilaha.html', 'l1/', 'l1/text.html', 'l1/quiz.html', 'cards.html', 'tasks.html', 'l1/slides.html', 'map.html#l1', 'hadith.html'):
        pg.goto(t.url(path))


if __name__ == '__main__': main(__file__)
