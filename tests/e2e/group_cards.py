# -*- coding: utf-8 -*-
"""بطاقات الحفظ: المستحق اليوم، و«أذكرها» و«لم أذكرها»، ومواعيد الصناديق على أيام متتابعة (الساعة مثبَّتة)،
وشاشات النهاية، والمراجعة قبل الموعد، وتبديل اللغة، ولوحة المفاتيح، وبطاقة المراجعة في الرئيسية."""
import datetime, json, re
from lib import case, eq, ls, main, ok, press, tab_to, until

KEY = 'wt.cards.v1'
DAY0 = datetime.date(2026, 12, 22)
FAR = '2027-12-31'


def at(day): return f'{DAY0 + datetime.timedelta(days=day)}T10:00:00+03:00'
def date(day): return str(DAY0 + datetime.timedelta(days=day))


def ids(pg):
    """كل بطاقات الصفحة: أسئلة المراجعة، والعبارة الجامعة لكل درس منشور (j ورقم الدرس)."""
    return pg.evaluate("""() => { const d = JSON.parse(document.querySelector('#cardData').textContent);
      return [...new Set(d.cards.map(c => c.id).concat(Object.keys(d.lessons).map(n => 'j' + n)))]; }""")


def only(t, *due, day=0, others=(5, FAR)):
    """جهاز كل بطاقاته مؤجلة إلا المذكورة، فتبدأ الجولة بها وحدها. due: (المعرّف، [الصندوق، الموعد]) أو معرّف بطاقة جديدة"""
    pg = t.open('cards.html', now=at(day))
    st = {i: list(others) for i in ids(pg)}
    for d in due:
        if isinstance(d, str): st.pop(d)
        else: st[d[0]] = d[1]
    pg.evaluate('([k, v]) => localStorage.setItem(k, v)', [KEY, json.dumps(st)]); pg.reload()
    return pg


def know(pg, yes=True):
    press(pg, '#cShow'); press(pg, '#cOk' if yes else '#cAgain')


@case('أول زيارة: كل البطاقات مستحقة، والجواب مخفي حتى يُطلب، والعدّاد والشريط يتقدمان')
def first_visit(t):
    pg = t.open('cards.html', now=at(0))
    n = len(ids(pg))
    ok(n > 50, f'عدد البطاقات {n}')
    eq(pg.inner_text('#cProg'), f'1 / {n}', 'العدّاد')
    ok(not pg.is_visible('#cA') and not pg.is_visible('#cOk'), 'الجواب مخفي')
    pg.click('#cShow')
    ok(pg.inner_text('#cA').strip() and pg.is_visible('#cOk') and pg.is_visible('#cAgain') and not pg.is_visible('#cShow'), 'الجواب وزرّاه')
    pg.click('#cOk')
    eq(pg.inner_text('#cProg'), f'2 / {n}', 'العدّاد بعد بطاقة')
    ok(str(n - 1) in pg.inner_text('#cLeft'), 'الباقي')
    eq(list(ls(pg, KEY).values()), [[1, date(1)]], 'المحفوظ بعد «أذكرها»: غدًا')


@case('بطاقة يعرفها الطالب كل مرة: تعود بعد 1 ثم 3 ثم 7 ثم 16 ثم 35 يومًا، ولا تظهر قبل موعدها')
def schedule(t):
    pg = only(t, 'q1-0')
    day, c = 0, pg.context
    for box, gap in ((1, 1), (2, 3), (3, 7), (4, 16), (5, 35), (5, 35)):
        eq(pg.inner_text('#cProg'), '1 / 1', f'البطاقة وحدها مستحقة في اليوم {day}')
        know(pg)
        eq(ls(pg, KEY)['q1-0'], [box, date(day + gap)], f'الصندوق والموعد في اليوم {day}')
        ok(pg.is_visible('#cDone') and not pg.is_visible('#cBox'), 'شاشة النهاية')
        if gap > 1:
            c.clock.set_fixed_time(at(day + gap - 1)); pg.reload()
            ok(pg.is_visible('#cDone'), f'لا تظهر قبل موعدها بيوم (اليوم {day + gap - 1})')
        day += gap
        c.clock.set_fixed_time(at(day)); pg.reload()


@case('بطاقة قديمة نسيها: ترجع إلى أول الطريق، وتعود في آخر الجولة نفسها')
def forgotten_old(t):
    pg = only(t, ('q1-0', [4, date(0)]), ('q1-1', [4, date(0)]))
    first = pg.inner_text('#cQ')
    know(pg, False)
    ok(pg.inner_text('#cQ') != first, 'البطاقة الثانية')
    know(pg)
    eq(pg.inner_text('#cQ'), first, 'المنسية تعود في آخر الجولة')
    know(pg)
    rec = ls(pg, KEY)
    boxes = sorted([rec['q1-0'], rec['q1-1']])
    eq(boxes[1], [5, date(35)], 'التي ذكرها')
    ok(boxes[0][1] <= date(3), f'المنسية تعود قريبًا: {boxes[0]}')


@case('بطاقة جديدة نسيها ثم ذكرها في الجولة نفسها: تعود غدًا كالتي ذكرها من أول مرة، ولو نسيها مرارًا أو أغلق الصفحة بينهما')
def forgotten_new(t):
    learning = lambda pg: int(re.findall(r'\d+', pg.inner_text('#cStat'))[1])
    for forgets, leave in ((1, False), (3, False), (1, True)):
        pg, how = only(t, 'q1-0'), f'نسيها {forgets}' + (' ثم أغلق الصفحة وعاد' if leave else '')
        for _ in range(forgets): know(pg, False)
        eq(learning(pg), 1, f'المنسية تُعدّ «قيد الحفظ» لا جديدة ({how})')
        if leave: pg.reload(); eq((pg.inner_text('#cProg'), learning(pg)), ('1 / 1', 1), 'بعد العودة: ما زالت مستحقة اليوم، وقيد الحفظ')
        know(pg)
        eq(ls(pg, KEY)['q1-0'], [1, date(1)], f'الصندوق والموعد ({how})')
        ok(pg.is_visible('#cDone'), 'نهاية الجولة'); pg.context.close()


@case('المنسية التي لم تكن جديدة: موعدها كما كان، ومن نسي بطاقة جديدة ولم يعد إلا بعد أيام بدأها من أولها')
def forgotten_others(t):
    pg = only(t, ('q1-0', [4, date(0)])); know(pg, False)
    eq(ls(pg, KEY)['q1-0'], [1, date(0)], 'القديمة بعد نسيانها')
    know(pg); eq(ls(pg, KEY)['q1-0'], [2, date(3)], 'القديمة بعد تذكّرها')
    pg = only(t, 'q1-0'); know(pg, False)
    pg.context.clock.set_fixed_time(at(4)); pg.reload(); know(pg)
    eq(ls(pg, KEY)['q1-0'], [1, date(5)], 'الجديدة المنسية بعد أربعة أيام')


@case('نهاية الجولة، ثم «لا بطاقات مستحقة» عند العودة في اليوم نفسه، ثم المراجعة قبل الموعد')
def end_screens(t):
    pg = only(t, 'q1-0', 'q1-1')
    know(pg); know(pg)
    done = pg.inner_text('#cDoneT')
    ok(done.strip() and pg.is_visible('#cAhead'), 'شاشة «انتهت بطاقات اليوم»')
    pg.reload()
    ok(pg.is_visible('#cDone') and pg.inner_text('#cDoneT') != done, 'شاشة «لا بطاقات مستحقة»')
    pg.click('#cAhead')
    ok(pg.is_visible('#cBox') and pg.inner_text('#cProg') == f'1 / {len(ids(pg))}', 'المراجعة قبل الموعد تفتح كل البطاقات')


@case('الإحصاء: جديدة وقيد الحفظ وراسخة، والمجموع كل البطاقات')
def stats(t):
    pg = only(t, 'q1-0', ('q1-1', [1, date(0)]), ('q1-2', [2, date(5)]), ('q1-3', [3, date(5)]))
    known, learn, new = map(int, re.findall(r'\d+', pg.inner_text('#cStat')))
    eq((known, learn, new), (len(ids(pg)) - 3, 2, 1), 'راسخة، قيد الحفظ، جديدة')


@case('تبديل اللغة: البطاقة نفسها ومكانها نفسه، والجواب يبقى ظاهرًا إن كان ظاهرًا، والمحفوظ واحد للغتين')
def language(t):
    pg = only(t, 'q1-0', 'j1')
    other = 'tr' if t.lang == 'ar' else 'ar'
    q = pg.inner_text('#cQ')
    pg.click('#cShow'); pg.click('.qlang button')
    until(lambda: pg.get_attribute('#cards', 'lang') == other, 'تبديل اللغة')
    ok(pg.inner_text('#cQ') != q and pg.is_visible('#cA') and pg.is_visible('#cOk'), 'البطاقة باللغة الأخرى والجواب ظاهر')
    eq(pg.inner_text('#cProg'), '1 / 2', 'المكان')
    press(pg, '#cOk'); know(pg)
    ok(pg.is_visible('#cDone'), 'النهاية')
    pg.goto(t.url('cards.html', other))
    ok(pg.is_visible('#cDone'), 'لا مستحق في صفحة اللغة الأخرى أيضًا')
    eq([ls(pg, KEY)[k] for k in ('q1-0', 'j1')], [[1, date(1)]] * 2, 'المحفوظ')


@case('لوحة المفاتيح: المسافة أو Enter تُظهر الجواب، و2 «أذكرها»، و1 «لم أذكرها»')
def keyboard(t):
    pg = only(t, 'q1-0', 'q1-1')
    pg.keyboard.press('Space')
    ok(pg.is_visible('#cA'), 'المسافة تُظهر الجواب')
    pg.keyboard.press('2'); pg.keyboard.press('Enter')
    ok(pg.is_visible('#cA'), 'Enter يُظهر الجواب')
    pg.keyboard.press('1')
    eq(sorted(v for k, v in ls(pg, KEY).items() if k in ('q1-0', 'q1-1')), [[0, date(0)], [1, date(1)]], 'المنسية مستحقة اليوم، والتي ذكرها غدًا')
    ok(pg.is_visible('#cBox'), 'المنسية عادت في الجولة')


@case('لوحة المفاتيح لا تخطف أزرار الصفحة: Enter على زر الوضع الداكن أو على رابط يعمل عمله هو')
def keyboard_other_controls(t):
    pg = only(t, 'q1-0', 'q1-1')
    pg.set_viewport_size({'width': 1366, 'height': 768}); pg.reload()
    tab_to(pg, '#themeBtn'); pg.keyboard.press('Enter')
    eq(pg.evaluate('document.documentElement.dataset.theme'), 'dark', 'زر الوضع الداكن')
    ok(not pg.is_visible('#cA'), 'الجواب لم يُكشف')
    tab_to(pg, 'header .brand'); pg.keyboard.press('Enter')
    until(lambda: 'cards.html' not in pg.url, 'رابط الرئيسية من لوحة المفاتيح')


@case('أزرار البطاقة كاملة على الشاشة بعد كل ضغطة: لا تحت الشريط السفلي ولا تحت رأس الصفحة، والهاتف قائم أو نائم')
def buttons_in_view(t):
    hid = []
    for w, h in ((320, 568), (360, 640), (390, 844), (640, 360)):
        pg = t.open('cards.html', now=at(0), w=w, h=h)
        pg.evaluate('document.fonts.ready')
        hid += pg.evaluate('''size => { const $ = s => document.querySelector(s), out = [], seen = b => { const r = b.getBoundingClientRect(), on = y => b.contains(document.elementFromPoint(r.x + r.width / 2, y)); return on(r.top + 6) && on(r.bottom - 6); };
          for (let i = 0; i < 60; i++) { if (i && !seen($('#cShow'))) out.push(size + ' أظهر الجواب'); $('#cShow').click(); for (const b of ['#cOk', '#cAgain']) if (!seen($(b))) out.push(size + ' ' + b); $('#cOk').click(); }
          return out; }''', f'{w}×{h}')
        pg.context.close()
    eq({x: hid.count(x) for x in hid}, {}, 'بطاقات غُطّي فيها الزر، من 60')


@case('ضغطة مزدوجة على «أظهر الجواب» لا تحكم على البطاقة')
def double_tap(t):
    for w, h in ((360, 640), (390, 844)):
        pg = t.open('cards.html', now=at(0), w=w, h=h)
        for i in range(6):
            pg.locator('#cShow').scroll_into_view_if_needed()
            x, y = pg.evaluate('''() => { const b = document.querySelector('#cShow'); let r = b.getBoundingClientRect(); if (r.bottom > innerHeight - 90) { scrollBy(0, r.bottom - innerHeight + 100); r = b.getBoundingClientRect(); } return [r.x + r.width / 2, r.y + r.height / 2]; }''')
            pg.touchscreen.tap(x, y); pg.wait_for_timeout(150); pg.touchscreen.tap(x, y); pg.wait_for_timeout(80)
            ok('cards.html' in pg.url, f'الضغطة الثانية فتحت صفحة أخرى: {t.rel(pg.url)}')
            eq(len(ls(pg, KEY) or {}), i, f'بطاقات حُكم عليها بعد {i + 1} ضغطة مزدوجة ({w}×{h})')
            pg.evaluate("document.querySelector('#cOk').click()")


@case('بطاقة المراجعة في الرئيسية: لا تظهر لمن لم يبدأ، ثم تعدّ المستحق اليوم')
def home_band(t):
    pg = t.open('', now=at(0))
    ok(not pg.is_visible('#cardBand'), 'لا تظهر لمن لم يبدأ')
    pg.evaluate('([k, v]) => localStorage.setItem(k, v)', [KEY, json.dumps({'q1-0': [1, date(0)], 'q1-1': [2, date(-1)], 'q1-2': [2, date(4)]})]); pg.reload()
    ok('2' in pg.inner_text('#cardMsg'), f'المستحق: {pg.inner_text("#cardMsg")}')


if __name__ == '__main__': main(__file__)
