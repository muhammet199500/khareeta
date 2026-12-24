# -*- coding: utf-8 -*-
"""الشرائح: السير فيها إلى آخرها ورجوعًا، والأجوبة المخفية، ولوحة المفاتيح في الاتجاهين، واللمس والسحب،
وعرض كل الشرائح، وتدوير الهاتف، والرابط إلى شريحة بعينها، وبقاء النص داخل إطار الشريحة في كل درس."""
from lib import case, eq, ls, main, ok, tab_to, until

INFO = "() => [document.querySelectorAll('#svCanvas > section').length, document.querySelectorAll('#svCanvas .fragment').length]"


def at(pg): return int(pg.inner_text('#svCnt').split('/')[0])
@case('السير بزر «التالي» من أول شريحة إلى آخرها ثم رجوعًا: كل جواب مخفي يظهر في خطوة، والأزرار تتوقف عند الطرفين')
def walk(t):
    pg = t.open('l1/slides.html')
    n, frags = pg.evaluate(INFO)
    ok(pg.is_disabled('#svPrev') and at(pg) == 1, 'البداية')
    steps = 0
    while pg.is_enabled('#svNext'):
        ok(not pg.is_visible('.sv-done'), 'زر «أنهيتُ الشرائح» قبل آخر شريحة')
        hidden = pg.is_visible('#svFrag')
        eq(hidden, pg.locator('section.cur .fragment:not(.visible)').count() > 0, 'تنبيه «لإظهار الجواب»')
        pg.click('#svNext'); steps += 1
        ok(steps < 200, 'لا نهاية للشرائح')
    eq((at(pg), steps), (n, n - 1 + frags), 'آخر شريحة وعدد الخطوات')
    ok(pg.is_visible('.sv-done'), 'زر «أنهيتُ الشرائح» في آخر شريحة')
    while pg.is_enabled('#svPrev'): pg.click('#svPrev'); steps -= 1
    eq((at(pg), steps), (1, 0), 'الرجوع إلى البداية')


@case('كل الدروس: عدد الشرائح والأجوبة واحد في اللغتين، ولا نص يخرج من إطار شريحته', langs=None)
def every_deck(t):
    bad = []
    for l in t.lessons():
        seen = {}
        for lang in ('ar', 'tr'):
            pg = t.open(l + '/slides.html', lang=lang, w=1366, h=768)
            pg.evaluate('document.fonts.ready')
            seen[lang] = pg.evaluate(INFO)
            bad += [f'{lang}/{l} شريحة {x}' for x in pg.evaluate('''() => { const out = [], S = [...document.querySelectorAll('#svCanvas > section')];
              S.forEach((s, i) => { S.forEach((x, k) => x.classList.toggle('cur', k === i)); s.querySelectorAll('.fragment').forEach(f => f.classList.add('visible'));
                const b = s.getBoundingClientRect(), z = b.width / 1920, w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let n;
                while (n = w.nextNode()) { if (!n.textContent.trim()) continue; const g = document.createRange(); g.selectNodeContents(n);
                  if ([...g.getClientRects()].some(q => q.width > 1 && Math.max(b.left - q.left, q.right - b.right, b.top - q.top, q.bottom - b.bottom) / z > 4)) { out.push((i + 1) + ': ' + n.textContent.trim().slice(0, 40)); break; } } });
              return out; }''')]
            pg.context.close()
        if seen['ar'] != seen['tr']: bad.append(f'{l}: العدد مختلف بين اللغتين {seen}')
    eq(bad, [], 'الشرائح')


@case('لوحة المفاتيح: السهم نحو جهة القراءة يتقدم وعكسه يرجع، والمسافة وHome وEnd')
def keyboard(t):
    pg = t.open('f1/slides.html', w=1366, h=768)
    n = pg.evaluate(INFO)[0]
    fwd, back = t.ar(('ArrowLeft', 'ArrowRight'), ('ArrowRight', 'ArrowLeft'))
    for key, want in ((fwd, 2), (fwd, 3), (back, 2), (back, 1), (back, 1), ('Space', 2), ('PageDown', 3), ('ArrowUp', 2), ('End', n), (fwd, n), ('Home', 1)):
        pg.keyboard.press(key); eq(at(pg), want, f'بعد {key}')


@case('أزرار الشرائح لمن يستعمل لوحة المفاتيح: Enter والمسافة يعملان على الزر الذي وصل إليه بـ Tab')
def keyboard_buttons(t):
    pg = t.open('l1/slides.html', w=1366, h=768)
    tab_to(pg, '#svGridBtn'); pg.keyboard.press('Enter')
    ok(pg.is_visible('#svGrid') and at(pg) == 1, 'Enter على «كل الشرائح» يفتحها ولا يقلب الشريحة')
    pg.keyboard.press('Escape'); ok(not pg.is_visible('#svGrid'), 'Esc يغلقها')
    pg.keyboard.press('End')
    tab_to(pg, '.sv-done'); pg.keyboard.press('Space')
    eq(ls(pg, 'wt.progress.v1'), {'1': {'slides': 1}}, 'المسافة على «أنهيتُ الشرائح» تحفظها')
    # من ضغط زرًا بالفأرة ثم أكمل العرض بالمسافة: الشريحة تتقدم ولا يُضغط الزر مرة أخرى
    pg.keyboard.press('Home')
    pg.click('#svGridBtn'); pg.click('#svGrid button >> nth=2'); eq(at(pg), 3, 'اختيار الشريحة 3')
    pg.click('#svGridBtn'); pg.keyboard.press('Escape'); pg.keyboard.press('Space')
    ok(at(pg) == 4 and not pg.is_visible('#svGrid'), 'المسافة بعد ضغطة الفأرة تُقدّم الشريحة')


@case('كل الشرائح: العدد كامل، والحالية مميَّزة وظاهرة، والضغط على شريحة يفتحها')
def grid(t):
    pg = t.open('l1/slides.html#12')
    n = pg.evaluate(INFO)[0]
    pg.click('#svGridBtn')
    eq((pg.locator('#svGrid button').count(), pg.locator('#svGrid button.on').get_attribute('data-i')), (n, '11'), 'العدد والحالية')
    r = pg.evaluate("() => { const g = document.querySelector('#svGrid').getBoundingClientRect(), b = document.querySelector('#svGrid .on').getBoundingClientRect(); return b.top >= g.top - 1 && b.bottom <= g.bottom + 1; }")
    ok(r, 'الحالية ظاهرة في القائمة')
    pg.locator('#svGrid button').nth(12).click()
    ok(not pg.is_visible('#svGrid') and at(pg) == 13, 'فُتحت الشريحة 13')


@case('اللمس: ضغطة على جهة القراءة تتقدم وعلى الجهة الأخرى ترجع، والسحب كذلك')
def touch(t):
    t.allow('Ignored attempt to cancel a touchend')   # ملاحظة من المتصفح حين يبدأ السحب تمريرًا، ولا أثر لها
    pg = t.open('f1/slides.html')
    b = pg.locator('#svStage').bounding_box()
    y = b['y'] + b['height'] / 2
    left, right = b['x'] + 30, b['x'] + b['width'] - 30
    fwd, back = t.ar((left, right), (right, left))
    pg.touchscreen.tap(fwd, y); eq(at(pg), 2, 'ضغطة إلى الأمام')
    pg.touchscreen.tap(fwd, y); eq(at(pg), 3, 'ضغطة ثانية')
    pg.touchscreen.tap(back, y); eq(at(pg), 2, 'ضغطة إلى الخلف')
    cdp = pg.context.new_cdp_session(pg)
    def swipe(x0, x1):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y}]})
        for k in range(1, 6): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * k / 5, 'y': y}]})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    mid = (left + right) / 2
    # بالعربية يُسحب إلى اليمين لتأتي التالية من اليسار، وبالتركية عكسه
    swipe(mid, mid + t.ar(120, -120)); until(lambda: at(pg) == 3, 'السحب إلى الأمام')
    swipe(mid, mid + t.ar(-120, 120)); until(lambda: at(pg) == 2, 'السحب إلى الخلف')


@case('تدوير الهاتف وتغيير حجم النافذة: الشريحة نفسها تبقى، كاملة داخل مكانها وبين الشريطين')
def rotate(t):
    pg = t.open('l1/slides.html#7')
    for w, h in ((390, 844), (844, 390), (320, 568), (568, 320), (768, 1024), (1366, 768)):
        pg.set_viewport_size({'width': w, 'height': h})
        def fits():
            r = pg.evaluate('''() => { const s = document.querySelector('section.cur').getBoundingClientRect(), g = document.querySelector('#svStage').getBoundingClientRect(), n = document.querySelector('#svNext').getBoundingClientRect();
              return s.width > 200 && s.left >= g.left - 1 && s.right <= g.right + 1 && s.top >= g.top - 1 && s.bottom <= g.bottom + 1 && Math.abs(s.width / s.height - 16 / 9) < .02 && n.bottom <= innerHeight + 1 && n.right <= innerWidth + 1 && n.left >= -1; }''')
            return r
        until(fits, f'الشريحة داخل مكانها على {w}×{h}', timeout=4)
        eq(at(pg), 7, f'الشريحة نفسها على {w}×{h}')


@case('الرابط إلى شريحة: يفتحها، وإعادة التحميل تبقيها، ورقم لا وجود له لا يكسر الصفحة')
def deep_link(t):
    pg = t.open('l1/slides.html#5')
    eq(at(pg), 5, 'الشريحة 5'); pg.click('#svNext'); pg.reload(); eq(at(pg), 6, 'بعد إعادة التحميل')
    n = pg.evaluate(INFO)[0]
    for h, want in (('#999', n), ('#0', 1), ('#abc', 1), ('#-3', 1)):
        eq(at(t.open('l1/slides.html' + h)), want, h)


@case('تبديل اللغة من شريحة في الوسط يفتح الشريحة نفسها باللغة الأخرى', known='رابط اللغة في الشرائح يفتح الشريحة الأولى دائمًا، فيضيع موضع الطالب (build.py، صفحة الشرائح)')
def language_keeps_slide(t):
    pg = t.open('l1/slides.html#9')
    other = 'tr' if t.lang == 'ar' else 'ar'
    pg.click(f'.sv-top a[lang={other}]'); pg.wait_for_load_state()
    eq(pg.evaluate('document.documentElement.lang'), other, 'اللغة')
    eq(at(pg), 9, 'رقم الشريحة')


if __name__ == '__main__': main(__file__)
