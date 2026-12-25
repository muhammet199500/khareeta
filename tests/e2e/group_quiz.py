# -*- coding: utf-8 -*-
"""الاختبارات: الجواب الذي تعدّه الصفحة صحيحًا هو المعلَّم في بيانات الدرس، والنتيجة وأفضل نتيجة، والإعادة، وتبديل اللغة في وسط الاختبار،
واختبار القسم الجامع. هذه فحوص اتساق فقط: لا تحكم على المحتوى العلمي ولا تعدّله."""
from lib import case, eq, ls, main, ok, until

KEY = 'wt.progress.v1'


def data(pg):
    """ما تحمله صفحة الاختبار المفتوحة من الأسئلة والأجوبة المعلَّمة: {رقم الدرس: ...}"""
    return {x['n']: x for x in pg.evaluate("() => window.LESSONS.map((x, i) => ({ n: x.n || i + 1, series: x.series || 'taghut', quiz: x.quiz || [] }))")}


def play(pg, quiz, pick):
    """يحلّ الاختبار بالضغط كما يفعل الطالب، ويرجع عدد ما عدّته الصفحة صحيحًا. pick(رقم السؤال، الجواب المعلَّم، عدد الخيارات)"""
    right = 0
    for i, q in enumerate(quiz):
        eq(pg.inner_text('#qtext'), q['q'], f'نص السؤال {i + 1}')
        k = pick(i, q['a'], len(q['o']))
        pg.click(f'#qopts .qopt[data-i="{k}"]')
        cls = pg.locator('#qopts .qopt').evaluate_all('l => l.map(b => ["right", "bad"].filter(c => b.classList.contains(c)).join())')
        want = ['right' if j == q['a'] else 'bad' if j == k else '' for j in range(len(q['o']))]
        eq(cls, want, f'تلوين خيارات السؤال {i + 1}')
        right += k == q['a']
        eq(pg.locator('#qfb p').first.get_attribute('class'), 'ok' if k == q['a'] else 'no', f'حكم السؤال {i + 1}')
        ok(pg.locator('#qfb p').nth(1).inner_text().strip(), f'علّة السؤال {i + 1}')
        pg.click('#qnext')
    ok(pg.is_visible('#qres') and not pg.is_visible('#qcard'), 'شاشة النتيجة بعد آخر سؤال')
    return right


RIGHT = lambda i, a, n: a
WRONG = lambda i, a, n: (a + 1) % n
MIXED = lambda i, a, n: a if i % 3 else (a + 1) % n


@case('بيانات الاختبارات متسقة: الجواب المعلَّم واحد في اللغتين، والخيارات مختلفة، ولكل سؤال علّة', langs=None)
def same_answers(t):
    c, bad = t.ctx(), []
    pg = c.new_page()
    def quiz(slug, n, lang): pg.goto(t.url(f'{slug}/quiz.html', lang)); return data(pg)[n]['quiz']
    for slug, n in t.lessons().items():
        A, B = quiz(slug, n, 'ar'), quiz(slug, n, 'tr')
        if len(A) != len(B) or len(A) < 5: bad.append(f'الدرس {n}: {len(A)} و{len(B)} سؤالًا'); continue
        for i, (a, b) in enumerate(zip(A, B)):
            if a['a'] != b['a']: bad.append(f'الدرس {n} السؤال {i + 1}: المعلَّم {a["a"]} في العربية و{b["a"]} في التركية')
            if len(a['o']) != len(b['o']): bad.append(f'الدرس {n} السؤال {i + 1}: عدد الخيارات مختلف')
            for q in (a, b):
                if not 0 <= q['a'] < len(q['o']) or len(set(q['o'])) != len(q['o']) or not q['x'].strip() or not q['q'].strip(): bad.append(f'الدرس {n} السؤال {i + 1}: ناقص أو مكرر')
    eq(bad, [], 'أسئلة غير متسقة')


@case('اختبار كل درس بأجوبة صحيحة كلها: الصفحة تعدّ المعلَّم صحيحًا، والنتيجة كاملة، وتظهر في صفحة الدرس')
def all_right(t):
    c = t.ctx()
    pg = c.new_page()
    for slug, n in t.lessons().items():
        pg.goto(t.url(f'{slug}/quiz.html'))
        q = data(pg)[n]['quiz']
        eq(play(pg, q, RIGHT), len(q), f'الصحيح في {slug}')
        ok(pg.inner_text('#qscore').count(str(len(q))) == 2, f'نص النتيجة في {slug}: {pg.inner_text("#qscore")}')
        ok(not pg.is_visible('#qwrongT') and not pg.locator('#qwrong li').count(), 'لا أسئلة للمراجعة')
        ok('100' in pg.locator('#qring text').text_content(), 'دائرة النتيجة 100')
        eq(ls(pg, KEY)[str(n)]['best'], [len(q), len(q)], f'أفضل نتيجة محفوظة لـ {slug}')
    pg.goto(t.url('l1/'))
    ok(pg.is_visible('a.tool .best') and '15' in pg.inner_text('a.tool .best'), 'أفضل نتيجة في صفحة الدرس')


@case('أجوبة خاطئة كلها ثم مختلطة: النتيجة صحيحة، وقائمة المراجعة فيها ما أخطأ فيه وحده، والإعادة تبدأ من الصفر')
def wrong_and_mixed(t):
    pg = t.open('l2/quiz.html')
    q = data(pg)[2]['quiz']
    eq(play(pg, q, WRONG), 0, 'الصحيح')
    eq(pg.locator('#qwrong li').count(), len(q), 'أسئلة المراجعة')
    ok(q[0]['o'][q[0]['a']] in pg.locator('#qwrong li .ans').first.inner_text(), 'الجواب الصحيح في قائمة المراجعة')
    eq(ls(pg, KEY)['2']['best'], [0, len(q)], 'أفضل نتيجة')
    pg.click('#qretry')
    ok(pg.is_visible('#qcard') and not pg.is_visible('#qres'), 'الإعادة تفتح السؤال الأول')
    ok(pg.inner_text('#qscoreNow').endswith(' 0'), 'العدّاد من الصفر')
    n = play(pg, q, MIXED)
    eq(pg.locator('#qwrong li').count(), len(q) - n, 'أسئلة المراجعة بعد أجوبة مختلطة')
    pg.click('.donebtn[data-done="2:quiz"]')
    eq(ls(pg, KEY)['2'], {'best': [n, len(q)], 'quiz': 1}, 'المحفوظ')


@case('أفضل نتيجة لا تنقص أبدًا، وترتفع إذا تحسّن الطالب')
def best_never_lower(t):
    pg = t.open('l2/quiz.html', store={KEY: {'2': {'best': [9, 13], 'text': 1}}})
    q = data(pg)[2]['quiz']
    play(pg, q, WRONG)
    eq(ls(pg, KEY)['2'], {'best': [9, 13], 'text': 1}, 'بعد نتيجة أقل')
    pg.click('#qretry'); play(pg, q, RIGHT)
    eq(ls(pg, KEY)['2']['best'], [13, 13], 'بعد نتيجة أعلى')
    pg.click('#qretry'); play(pg, q, MIXED)
    eq(ls(pg, KEY)['2']['best'], [13, 13], 'بعد نتيجة أقل مرة أخرى')


@case('تبديل لغة الاختبار في وسطه: السؤال نفسه والنتيجة نفسها، والجواب المختار يبقى، وشاشة النتيجة تتبدل')
def switch_language(t):
    other = 'tr' if t.lang == 'ar' else 'ar'
    pg = t.open('l1/quiz.html', lang=other)
    ot = data(pg)[1]['quiz']
    pg.goto(t.url('l1/quiz.html')); me = data(pg)[1]['quiz']
    for i in range(3):
        pg.click(f'.qopt[data-i="{me[i]["a"] if i else (me[0]["a"] + 1) % 4}"]')
        if i < 2: pg.click('#qnext')
    # السؤال الثالث مُجاب ولم يُنتقل بعد
    pg.click('#qlang')
    until(lambda: pg.get_attribute('#quiz', 'lang') == other, 'تبديل اللغة')
    eq(pg.inner_text('#qtext'), ot[2]['q'], 'السؤال نفسه باللغة الأخرى')
    eq(pg.get_attribute('#quiz', 'dir'), 'ltr' if other == 'tr' else 'rtl', 'اتجاه الاختبار')
    ok(pg.inner_text('#qscoreNow').endswith(' 2'), 'العدّاد يبقى 2')
    ok(pg.is_visible('#qnext') and pg.locator('.qopt.right').count() == 1, 'الجواب المختار يبقى ظاهرًا')
    pg.click('#qnext')
    eq(play(pg, ot[3:], RIGHT), len(ot) - 3, 'بقية الأسئلة باللغة الأخرى')
    s = str(len(ot) - 1)
    ok(s in pg.inner_text('#qscore'), 'النتيجة تجمع ما قبل التبديل وما بعده')
    eq(pg.locator('#qwrong li').count(), 1, 'سؤال واحد للمراجعة')
    pg.click('#qlang')
    ok(me[0]['q'] in pg.inner_text('#qwrong li') and s in pg.inner_text('#qscore'), 'شاشة النتيجة بلغة الصفحة')
    eq(ls(pg, KEY)['1']['best'], [len(me) - 1, len(me)], 'المحفوظ مرة واحدة')


@case('اختبار القسم الجامع: 15 سؤالًا مختلفًا من كل دروس القسم، وكل إعادة سحب جديد، وله أفضل نتيجة')
def whole_section(t):
    pg = t.open('quiz-all.html')
    D = data(pg)
    by = {(q['q'], *q['o']): (n, q) for n, x in D.items() if x['series'] == 'taghut' for q in x['quiz']}
    rounds = []
    for r in range(3):
        seen = []
        for i in range(15):
            text = (pg.inner_text('#qtext'), *pg.locator('.qopt span:nth-child(2)').all_inner_texts())
            ok(text in by, f'سؤال ليس من القسم: {text[0][:60]}')
            seen.append(text)
            pg.click(f'.qopt[data-i="{by[text][1]["a"]}"]'); pg.click('#qnext')
        ok(pg.is_visible('#qres'), 'النتيجة بعد 15 سؤالًا')
        eq(len(set(seen)), 15, 'أسئلة لا تتكرر')
        rounds.append(seen); pg.click('#qretry')
    ok(rounds[0] != rounds[1] or rounds[1] != rounds[2], 'الإعادة تسحب أسئلة جديدة')
    eq(sorted({by[q][0] for r in rounds for q in r}), sorted(n for n, x in D.items() if x['series'] == 'taghut'), 'الدروس التي سُحب منها')
    eq(ls(pg, KEY), {'all': {'best': [15, 15]}}, 'أفضل نتيجة للقسم')


@case('ضغطة مزدوجة على الخيار لا تُحسب مرتين، وعلى «التالي» لا تجيب عن السؤال الذي بعده ولا تفتح صفحة أخرى')
def double_tap(t):
    for w, h in ((360, 640), (390, 844)):
        pg = t.open('l1/quiz.html', w=w, h=h)
        for i in range(8):
            pg.locator('.qopt').nth(i % 4).dblclick()
            x, y = pg.evaluate('''() => { const b = document.querySelector('#qnext'); let r = b.getBoundingClientRect();
              if (r.bottom > innerHeight - 90) { scrollBy(0, r.bottom - innerHeight + 100); r = b.getBoundingClientRect(); } return [r.x + r.width / 2, r.y + r.height / 2]; }''')
            pg.touchscreen.tap(x, y); pg.wait_for_timeout(150); pg.touchscreen.tap(x, y); pg.wait_for_timeout(80)
            ok('quiz.html' in pg.url, f'الضغطة الثانية فتحت صفحة أخرى: {t.rel(pg.url)}')
            ok(str(i + 2) in pg.inner_text('#qprog') and not pg.is_visible('#qnext'), f'السؤال {i + 2} أُجيب عنه بالضغطة الثانية ({w}×{h})')


@case('بعد الجواب يظهر زر «السؤال التالي» كاملًا على الشاشة، لا تحت الشريط السفلي')
def next_in_view(t):
    for w, h in ((320, 568), (360, 640), (390, 844), (640, 360)):
        pg = t.open('f1/quiz.html', w=w, h=h)
        hid = []
        for i in range(15):
            pg.locator('.qopt').nth(i % 3).tap()
            r = pg.evaluate('''() => { const b = document.querySelector('#qnext'), r = b.getBoundingClientRect(), top = y => b.contains(document.elementFromPoint(r.x + r.width / 2, y)); return top(r.top + 6) && top(r.bottom - 6); }''')
            if not r: hid.append(i + 1)
            pg.evaluate("document.querySelector('#qnext').click()")
        eq(hid, [], f'أسئلة غُطّي فيها زر التالي على شاشة {w}×{h}')



@case('السؤال ظاهر كله تحت الشريط العلوي بعد «التالي» وبعد «أعد الاختبار»، ولو كانت قائمة المراجعة طويلة')
def retry_in_view(t):
    def shown(pg, what):
        q, bar, end = pg.evaluate("() => { const r = s => document.querySelector(s).getBoundingClientRect(), q = r('#qtext'); return [[Math.round(q.top), Math.round(q.bottom)], Math.round(r('.bar').bottom), innerHeight]; }")
        ok(bar <= q[0] and q[1] <= end, f'السؤال {what}: من {q[0]} إلى {q[1]}، والشريط ينتهي عند {bar} والشاشة عند {end}')
    for w, h in ((360, 640), (390, 844), (1280, 800)):
        pg = t.open('l2/quiz.html', w=w, h=h, mobile=w < 1000)
        play(pg, data(pg)[2]['quiz'], WRONG)
        pg.click('#qretry'); shown(pg, f'الأول بعد الإعادة على {w}×{h}')
        for i in range(4):
            pg.locator('.qopt').first.click(); pg.click('#qnext'); shown(pg, f'{i + 2} بعد «التالي» على {w}×{h}')

if __name__ == '__main__': main(__file__)
