# -*- coding: utf-8 -*-
"""الخرائط: كل خطوات كل درس في اللغتين، والفروع والبطاقات، والتكبير والسحب، والقائمة على الهاتف، ولوحة المفاتيح، واختبار الخريطة، وخريطة الحفظ.
والملخصات: ملف PDF والصورة، والطباعة في ورقة واحدة."""
import re, urllib.request
from lib import arabic, case, eq, ls, main, ok, tab_to, until

SHOWN = "() => document.querySelectorAll('.node.on').length"


def scale(pg): return pg.evaluate("() => +(/scale\\(([\\d.]+)\\)/.exec(document.querySelector('#world').style.transform) || [0, 0])[1]")
def cam(pg): return pg.evaluate("() => document.querySelector('#world').style.transform")
def settle(pg):
    """ينتظر حتى تستقر الخريطة في مكانها."""
    pg.evaluate("""async () => { await document.fonts.ready; let last = '', same = 0; while (same < 5) { await new Promise(requestAnimationFrame); const now = document.querySelector('#world').style.transform; same = now === last ? same + 1 : 0; last = now; } }""")
def explore(pg):
    pg.click('#explore'); until(lambda: pg.evaluate(SHOWN) == pg.locator('.node').count(), 'ظهور كل الفروع'); settle(pg)
def press_node(pg, sel):
    """يضغط الفرع في وسطه بالفأرة أو الإصبع."""
    settle(pg); b = pg.locator(sel).bounding_box()
    x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
    (pg.touchscreen.tap if pg.evaluate('navigator.maxTouchPoints') else pg.mouse.click)(x, y)


@case('كل خريطة: خطواتها كلها من أولها إلى الخاتمة بلا خطأ، وهي واحدة في اللغتين', langs=None)
def every_map(t):
    bad = []
    for l, n in t.lessons().items():
        seen = {}
        for lang in ('ar', 'tr'):
            pg = t.open(f'map.html#l{n}', lang=lang)
            title = pg.evaluate('n => LESSONS.find(x => x.n === n).title', n)
            if title not in pg.title() or pg.inner_text('#introH1').strip() == '': bad.append(f'{lang}/{l}: العنوان {pg.title()}')
            pg.click('#start')
            seen[lang] = pg.evaluate('''() => { const T = +document.querySelector('#count').textContent.split('/')[1], $ = s => document.querySelector(s); let cards = 0, empty = 0, all = '';
              for (let i = 1; i < T; i++) { $('#next').click(); if ($('#card').classList.contains('open')) { cards++; all += $('#cardBody').innerHTML; if ($('#cardBody').textContent.trim().length < 3) empty++; } }
              $('#cardBody').innerHTML = all;
              return { steps: T, nodes: document.querySelectorAll('.node').length, shown: document.querySelectorAll('.node.on').length, cards, empty, end: $('#close').classList.contains('show') }; }''')
            s = seen[lang]
            if not s['end'] or s['shown'] != s['nodes'] or s['empty'] or s['cards'] < 3: bad.append(f'{lang}/{l}: {s}')
            bad += [f'{lang}/{l}: {x}' for x in arabic(pg)]        # كل البطاقات معًا
            QUIZ = 'n => LESSONS.find((x, i) => (x.n || i + 1) === n).quiz.map(q => [q.q, q.o, q.a, q.x])'
            mine = pg.evaluate(QUIZ, n); pg.goto(t.url(l + '/quiz.html', lang))
            if mine != pg.evaluate(QUIZ, n): bad.append(f'{lang}/{l}: أسئلة الخريطة غير أسئلة صفحة الاختبار')
            pg.context.close()
        if seen['ar'] != seen['tr']: bad.append(f'{l}: مختلفة بين اللغتين {seen}')
    eq(bad, [], 'الخرائط')


@case('كل آية أو متن في بيانات الخريطة يظهر في بطاقته، في اللغتين', langs=None, known='م-٣٥: الخرائط التركية لا تعرض ٦٨ نصًّا موجودًا في ملفها (الدرس الثالث ودروس الفقه). الإصلاح جاهز، وينتظر قرار صاحب المشروع لأنه محتوى علمي')
def every_verse(t):
    bad = []
    for l, n in t.lessons().items():
        for lang in ('ar', 'tr'):
            pg = t.open(f'map.html#l{n}', lang=lang); pg.click('#start')
            bad += [f'{lang}/{l}: {x}' for x in pg.evaluate('''n => { const T = +document.querySelector('#count').textContent.split('/')[1], $ = s => document.querySelector(s), seen = [];
              for (let i = 1; i < T; i++) { $('#next').click(); if ($('#card').classList.contains('open')) seen.push($('#cardBody').textContent.replace(/\\s+/g, ' ')); }
              const plain = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\\s+/g, ' ').trim(); }, want = [];
              (function walk(x) { if (Array.isArray(x)) return x.forEach(walk); if (!x || typeof x !== 'object') return; if (x.card) for (const k of ['ar', 'verse', 'big']) if (x.card[k]) want.push([x.id, plain(x.card[k])]); Object.values(x).forEach(walk); })(LESSONS.find((x, i) => (x.n || i + 1) === n));
              return want.filter(([, w]) => !seen.some(c => c.includes(w))).map(([id, w]) => id + ' «' + w.slice(0, 40) + '»'); }''', n)]
            pg.context.close()
    ok(not bad, f'نصوص لا تظهر: {len(bad)}: ' + ' | '.join(bad[:5]))


@case('السير في الخريطة: «ابدأ» ثم التالي والسابق، والبطاقة تُفتح وتُغلق، والموضع الظاهر داخل الشاشة')
def walk(t):
    for w, h in ((360, 640), (1366, 768)):
        pg = t.open('map.html#l1', w=w, h=h)
        ok(pg.is_visible('#intro'), 'شاشة البداية')
        pg.click('#start')
        ok(not pg.is_visible('#intro') and pg.is_disabled('#prev'), 'الخطوة الأولى')
        for i in range(12):
            pg.click('#next')
            if not pg.is_visible('#card.open'): continue
            settle(pg)
            r = pg.evaluate('''() => { const f = document.querySelector('.node.foc').getBoundingClientRect(), c = document.querySelector('#card').getBoundingClientRect(), x = f.x + f.width / 2, y = f.y + f.height / 2;
              return { in: f.left >= -1 && f.right <= innerWidth + 1 && f.top >= 0 && f.bottom <= innerHeight, over: x > c.left && x < c.right && y > c.top && y < c.bottom, wide: c.right <= innerWidth + 1 && c.left >= -1 }; }''')
            eq(r, {'in': True, 'over': False, 'wide': True}, f'الفرع وبطاقته في الخطوة {i + 2} على {w}×{h}')
        before = pg.inner_text('#count'); pg.click('#next'); pg.click('#prev')
        eq(pg.inner_text('#count'), before, 'السابق يرجع خطوة')
        pg.context.close()


@case('الفروع: الضغط يفتح ما تحت الفرع وضغطة ثانية تطويه، وفرع عليه بطاقة يفتحها، وزرها يغلقها')
def fold(t):
    pg = t.open('map.html#l1')
    pg.click('#start'); pg.click('#next')
    n0 = pg.evaluate(SHOWN)
    pg.evaluate("[...document.querySelectorAll('.node.d1.on')].filter(e => !e.classList.contains('hascard'))[0].id = 'tb'")
    press_node(pg, '#tb'); until(lambda: pg.evaluate(SHOWN) > n0, 'فتح الفرع')
    press_node(pg, '#tb'); until(lambda: pg.evaluate(SHOWN) == n0, 'طي الفرع')
    pg.goto('about:blank'); pg.goto(t.url('map.html#l1')); explore(pg)
    pg.evaluate("document.querySelectorAll('.node.hascard')[1].click()")
    ok(pg.is_visible('#card.open') and len(pg.inner_text('#cardBody')) > 10, 'بطاقة الشرح')
    pg.click('#cardX'); ok(not pg.locator('#card.open').count(), 'إغلاق البطاقة')


@case('التكبير والسحب بالفأرة، وأزرار + و− والملاءمة')
def zoom_mouse(t):
    pg = t.open('map.html#l1', w=1366, h=768); explore(pg)
    z0 = scale(pg)
    pg.click('#zin'); z1 = scale(pg); ok(z1 > z0, 'زر التكبير')
    pg.click('#zout'); ok(abs(scale(pg) - z0) < .01, 'زر التصغير')
    pg.mouse.move(700, 400); pg.mouse.wheel(0, -300); until(lambda: scale(pg) > z0 * 1.2, 'عجلة الفأرة')
    c = cam(pg); pg.mouse.down(); pg.mouse.move(900, 480, steps=5); pg.mouse.up()
    ok(cam(pg) != c, 'السحب'); ok(not pg.locator('#card.open').count(), 'السحب ليس ضغطة')
    pg.click('#fitb')
    until(lambda: pg.evaluate("() => [...document.querySelectorAll('.node.on')].every(e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight; })"), 'الملاءمة تُظهر كل الفروع')


@case('الهاتف: التكبير بإصبعين والسحب بإصبع، والأزرار التي في قائمة «المزيد»')
def phone(t):
    pg = t.open('map.html#l1', w=360, h=640); explore(pg)
    z0, cdp = scale(pg), pg.context.new_cdp_session(pg)
    def fingers(kind, *pts): cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    fingers('touchStart', (160, 300)); fingers('touchStart', (160, 300), (200, 340))
    for k in range(1, 9): fingers('touchMove', (160 - 8 * k, 300 - 8 * k), (200 + 8 * k, 340 + 8 * k))
    fingers('touchEnd')
    z1 = scale(pg); ok(z1 > z0 * 2, f'التكبير بإصبعين: {z0} ← {z1}')
    c = cam(pg); fingers('touchStart', (180, 400))
    for k in range(1, 6): fingers('touchMove', (180, 400 - 15 * k)); pg.wait_for_timeout(20)
    pg.wait_for_timeout(120); fingers('touchMove', (180, 324)); fingers('touchEnd')   # إصبع يتوقف قبل أن يرتفع، وإلا ابتلع المتصفح الضغطة التالية ليوقف الانزلاق
    ok(cam(pg) != c and abs(scale(pg) - z1) < .001, 'السحب بإصبع')
    pg.click('#more'); ok(pg.is_visible('#moreMenu') and pg.get_attribute('#more', 'aria-expanded') == 'true', 'قائمة المزيد')
    pg.touchscreen.tap(20, 100); ok(not pg.is_visible('#moreMenu'), 'تُغلق بالضغط خارجها')
    pg.click('#more'); pg.evaluate("document.querySelector('.node.d1').click()"); ok(not pg.is_visible('#moreMenu'), 'تُغلق بالضغط على فرع')
    pg.click('#more'); pg.click('#moreMenu [data-m=reset]'); ok(pg.is_visible('#intro'), 'من البداية')
    explore(pg); pg.click('#more'); pg.click('#moreMenu [data-m=quizb]'); ok(pg.is_visible('#quiz #qcard'), 'اختبر فهمك')


@case('لوحة المفاتيح: السهم نحو جهة القراءة يتقدم، وEsc يغلق البطاقة، و+ و− للتكبير')
def keyboard(t):
    pg = t.open('map.html#l1', w=1366, h=768)
    fwd, back = t.ar(('ArrowLeft', 'ArrowRight'), ('ArrowRight', 'ArrowLeft'))
    at = lambda: int(pg.inner_text('#count').split('/')[0])
    pg.keyboard.press('Space'); ok(not pg.is_visible('#intro') and at() == 1, 'المسافة تبدأ')
    for key, want in ((fwd, 2), ('Space', 3), ('Enter', 4), (back, 3), ('Backspace', 2), ('PageDown', 3)):
        pg.keyboard.press(key); eq(at(), want, f'بعد {key}')
    for _ in range(10):
        if pg.locator('#card.open').count(): break
        pg.keyboard.press(fwd)
    pg.keyboard.press('Escape'); ok(not pg.locator('#card.open').count(), 'Esc يغلق البطاقة')
    settle(pg); z = scale(pg); pg.keyboard.press('+'); ok(scale(pg) > z, '+ تكبّر')


@case('روابط الخريطة لمن يستعمل لوحة المفاتيح: Enter على «صفحة السلسلة» يفتحها ولا يبدأ الدرس')
def keyboard_links(t):
    pg = t.open('map.html#l1', w=1366, h=768)
    tab_to(pg, '#intro a.home'); pg.keyboard.press('Enter')
    until(lambda: 'map.html' not in pg.url, 'فتح صفحة السلسلة', timeout=4)


@case('اختبار الخريطة: أسئلة الدرس نفسها، والنتيجة، والإعادة، والرجوع إلى الموضع الذي كان فيه')
def quiz(t):
    pg = t.open('map.html#l102', w=1366, h=768)
    Q = pg.evaluate('LESSONS.find(x => x.n === 102).quiz')
    pg.click('#start')
    for _ in range(4): pg.click('#next')
    was = pg.inner_text('#count')
    pg.click('#quizb')
    for i, q in enumerate(Q):
        eq(pg.inner_text('#qtext'), q['q'], f'السؤال {i + 1}')
        pg.click(f'.qopt[data-i="{q["a"] if i else (q["a"] + 1) % len(q["o"])}"]')
        eq(pg.locator('.qopt.right').get_attribute('data-i'), str(q['a']), 'الجواب الصحيح مميَّز')
        pg.click('#qnext')
    ok(str(len(Q) - 1) in pg.inner_text('#qscore') and str(len(Q)) in pg.inner_text('#qscore'), f'النتيجة: {pg.inner_text("#qscore")}')
    pg.click('#qretry'); eq(pg.inner_text('#qtext'), Q[0]['q'], 'الإعادة من أول سؤال')
    pg.keyboard.press('Escape')
    ok(not pg.is_visible('#quiz'), 'Esc يغلق الاختبار'); eq(pg.inner_text('#count'), was, 'الرجوع إلى الموضع')


@case('الخاتمة: «أنهيتُ الخريطة» تُحفظ للدرس، والضغطة الثانية تتراجع، ورابط اللغة يفتح خريطة الدرس نفسه')
def done(t):
    pg = t.open('map.html#l3', w=1366, h=768)
    pg.evaluate("document.querySelector('#start').click(); for (let i = 0; i < 300 && !document.querySelector('#close').classList.contains('show'); i++) document.querySelector('#next').click()")
    b = pg.locator('#close .mapdone')
    b.click(); eq((ls(pg, 'wt.progress.v1'), b.get_attribute('aria-pressed')), ({'3': {'map': 1}}, 'true'), 'الحفظ')
    b.click(); eq((ls(pg, 'wt.progress.v1'), b.get_attribute('aria-pressed')), ({'3': {}}, 'false'), 'التراجع')
    pg.click('#close [data-go=restart]')
    title = pg.inner_text('#introH1')
    pg.click('#intro a.lang'); pg.wait_for_load_state()
    eq((pg.evaluate('document.documentElement.lang'), pg.url.split('#')[1]), ('tr' if t.lang == 'ar' else 'ar', 'l3'), 'خريطة الدرس نفسه باللغة الأخرى')
    ok(pg.inner_text('#introH1') != title, 'العنوان مترجم')


@case('شبكة بطيئة: مقدمة الخريطة تظهر مرة واحدة، ولا تومض حين تصل بيانات الدرس')
def steady(t):
    t.srv.rule(r'l1/map\.js', delay=1.2)
    c = t.ctx(motion=True); c.add_init_script("window.__shows = 0; document.addEventListener('animationstart', e => { if (e.target.id === 'intro') window.__shows++; }, true)")
    pg = t.open('map.html#l1', ctx=c)
    until(lambda: pg.locator('.node').count() > 20, 'وصول بيانات الدرس'); pg.wait_for_timeout(700)
    eq(pg.evaluate('window.__shows'), 1, 'مرات ظهور المقدمة')
    ok(pg.is_visible('#intro') and pg.evaluate("document.querySelector('#bar').inert"), 'المقدمة ظاهرة، وما تحتها محجوب')
    pg.click('#start'); ok(not pg.is_visible('#intro') and not pg.evaluate("document.querySelector('#bar').inert"), '«ابدأ» يفتح الخريطة')


@case('ضغطة مزدوجة على «التالي» في اختبار الخريطة لا تجيب عن السؤال الذي بعده')
def quiz_double_tap(t):
    pg = t.open('map.html#l1', w=360, h=640); explore(pg)
    pg.click('#more'); pg.click('#moreMenu [data-m=quizb]')
    for i in range(10):
        pg.locator('.qopt').nth(i % 4).click()
        pg.locator('#qnext').scroll_into_view_if_needed()
        b = pg.locator('#qnext').bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
        pg.touchscreen.tap(x, y); pg.wait_for_timeout(150); pg.touchscreen.tap(x, y); pg.wait_for_timeout(60)
        ok(str(i + 2) in pg.inner_text('#qprog') and not pg.is_visible('#qnext'), f'السؤال {i + 2} أُجيب عنه بالضغطة الثانية')


@case('خريطة الحفظ: رابطها يظهر للدرس الذي له ملف، ولا يظهر لغيره')
def hifz(t):
    shown = []
    for l, n in t.lessons().items():
        pg = t.open(f'map.html#l{n}')
        for i in ('hifzI', 'hifzT', 'hifzM'):
            a = pg.evaluate("i => { const a = document.getElementById(i); return a.hidden ? null : a.href; }", i)
            if a:
                shown.append(l); ok(f'hifz-{l}-{t.lang}.pdf' in a, f'{l}: ملف درس آخر {a}')
                with urllib.request.urlopen(a) as r: eq(r.read(5), b'%PDF-', a)
        pg.context.close()
    # الملفات المنشورة كلها لها رابط
    for l in t.lessons():
        try: urllib.request.urlopen(f'{t.base}media/hifz-{l}-{t.lang}.pdf'); have = True
        except urllib.error.HTTPError: have = False
        eq(l in shown, have, f'رابط خريطة الحفظ للدرس {l}')


@case('الملخص: ملف PDF والصورة موجودان وسليمان لكل درس، وزر الطباعة يطبع الورقة وحدها في صفحة واحدة')
def summaries(t):
    c = t.ctx(w=1366, h=768)
    c.add_init_script('window.print = () => { window.__printed = 1; }')
    pg = c.new_page()
    for l in t.lessons():
        pg.goto(t.url(l + '/summary.html'))
        hrefs = pg.eval_on_selector_all('.sum-tools a[download]', 'l => l.map(a => a.href)')
        eq([h.rsplit('/', 1)[1] for h in hrefs], [f'summary-{l}-{t.lang}.pdf', f'summary-{l}-{t.lang}.jpg'], f'ملفات {l}')
        with urllib.request.urlopen(hrefs[0]) as r: b = r.read()
        ok(b.startswith(b'%PDF-') and b.rstrip().endswith(b'%%EOF') and len(b) > 20000, f'ملف PDF للدرس {l}')
        eq(len(re.findall(rb'/Type\s*/Page\b(?!s)', b)), 1, f'صفحات الملف {l}')
        eq(pg.evaluate("async u => { const i = new Image(); i.src = u; await i.decode(); return i.naturalWidth > 1000 && i.naturalHeight > i.naturalWidth; }", hrefs[1]), True, f'صورة {l}')
        pg.click('.sum-tools button'); eq(pg.evaluate('window.__printed'), 1, 'زر الطباعة')
        pg.emulate_media(media='print')
        seen = pg.evaluate("() => ['header.bar', '.hxnav', 'footer', '.sum-tools', '.crumbs', 'h1'].filter(s => [...document.querySelectorAll(s)].some(e => !e.closest('#sheet') && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden'))")
        eq(seen, [], f'ما يُطبع مع الورقة في {l}')
        eq(len(re.findall(rb'/Type\s*/Page\b(?!s)', pg.pdf(prefer_css_page_size=True, print_background=True))), 1, f'أوراق الطباعة {l}')
        pg.emulate_media(media='screen')


@case('طباعة الدرس المكتوب: الدرس وحده بلا أزرار الموقع وشريطه')
def print_text(t):
    pg = t.open('l1/text.html', w=1366, h=768); pg.emulate_media(media='print')
    seen = pg.evaluate("() => ['header.bar', '.hxnav', 'footer', '.fs-ctl', '.donebtn', '.toc', '.listen', '.rd-back', '#newsFab', '.pager'].filter(s => [...document.querySelectorAll(s)].some(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden'))")
    eq(seen, [], 'ما يُطبع مع الدرس')
    ok(pg.is_visible('.prose h2[id]') and not pg.is_visible('.listen h2'), 'نص الدرس')


if __name__ == '__main__': main(__file__)
