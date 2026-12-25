#!/usr/bin/env python3
"""فحص وظائف الصفحات التي غيّرتها أعمال الأداء، في متصفح حقيقي: البحث، والاختبار وزر لغته، والبطاقات، والخريطة لكل درس،
وبطاقة واجب اليوم، والحفظ بلا إنترنت، وتوافق النسخة المحفوظة في هاتف الطالب مع نشر جديد.

    python3 src/build.py /tmp/site && python3 tests/perf/pages_check.py --site /tmp/site
    python3 tests/perf/pages_check.py --site /tmp/site --old docs          # مع النشر السابق: صفحة قديمة وملفات جديدة، والعكس

يخرج بخطأ إن فشل فحص واحد. لا طلب يخرج من الجهاز، والواجبات التي يفحصها مصنوعة هنا.
"""
import argparse, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from server import Server                                                # noqa: E402
from measure import Lab, REPO, wait_version                                  # noqa: E402

bad = []
def ok(name, cond, detail=''):
    print(('  ✓ ' if cond else '  ✗ ') + name + (f'  ← {detail}' if detail and not cond else ''), flush=True)
    if not cond: bad.append(name)

def fresh(lab, srv, sw=True, **kw):
    """متصفح طالب جديد"""
    ctx = lab.context(srv) if sw else lab.browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, timezone_id='Europe/Istanbul', service_workers='block')
    if not sw: ctx.add_init_script(lab.probe)
    page, cdp = lab.page(ctx, 1); page.bad = []
    # الفيديوهات تُرفع إلى docs/media/ مباشرة ولا يصنعها البناء: غيابها عن موقع مبني في مجلد مؤقت ليس خطأ
    page.on('response', lambda r: page.bad.append(f'{r.status} {r.url}') if r.status >= 400 and not re.search(r'/media/[^/]+\.mp4$', r.url) else None)
    return ctx, page

def clean(page): return not page.errors and not page.bad
def loaded(page):
    """الملفات التي طلبتها الصفحة، ولو جاءت من ذاكرة المتصفح"""
    return page.evaluate('performance.getEntriesByType("resource").map(e => new URL(e.name).pathname.slice(1))')

# ------------------------------------------------------------------ البحث
def inside_only(srv, path, idx, letters):
    """كلمة في نصوص دروس كثيرة وليست في عنوان: لا تُعرف نتائجها إلا من الفهرس"""
    titles = ' '.join(re.findall(r'data-q="([^"]*)"', srv.body(path).decode())); n = {}
    for row in json.loads(srv.body(idx)):
        for w in set(re.findall(rf'(?<!\S)[{letters}]{{6,9}}(?!\S)', row[3])): n[w] = n.get(w, 0) + 1
    return max((k, w) for w, k in n.items() if w not in titles)[1]

def check_search(lab, srv):
    print('البحث في الرئيسية')
    for path, idx, letters in (('index.html', 'search.json', 'ابتثجحخدذرزسشصضطظعغفقكلمنهوي'), ('tr/index.html', 'tr/search.json', 'a-z')):
        word = inside_only(srv, path, idx, letters)
        ctx, page = fresh(lab, srv, sw=False); held = []
        page.route('**/search.json', lambda r: held.append(r)); page.goto(srv.url + path)
        page.focus('#libQ')
        for ch in word: page.keyboard.type(ch); page.wait_for_timeout(40)            # حرفًا حرفًا والفهرس في الطريق
        page.wait_for_timeout(200)
        ok(f'{path}: لا يقول «لا نتائج» والفهرس لم يصل بعد', held and page.locator('#noResult').is_hidden(), word)
        for r in held: r.continue_()
        try: page.wait_for_selector('#inBand:not([hidden]) .hit mark', timeout=5000); seen = True
        except Exception: seen = False
        ok(f'{path}: تظهر مواضع الدروس حين يصل الفهرس بلا ضغطة أخرى', seen)
        n = page.locator('#inHits .hit').count(); more = page.locator('#inMore')
        if more.is_visible(): more.click(); ok(f'{path}: «عرض المزيد»', page.locator('#inHits .hit').count() > n)
        page.fill('#libQ', 'ظظظظ'); page.wait_for_timeout(200)
        ok(f'{path}: كلمة لا وجود لها ← «لا نتائج»', page.locator('#noResult').is_visible() and page.locator('#inBand').is_hidden())
        page.fill('#libQ', ''); page.wait_for_timeout(100); ok(f'{path}: مسح البحث يعيد الصفحة، بلا أخطاء', page.locator('#latest').is_visible() and clean(page), page.errors + page.bad); ctx.close()

# ------------------------------------------------------------------ الاختبار
def check_quiz(lab, srv):
    print('الاختبار')
    for path, count in (('l1/quiz.html', None), ('tr/f1/quiz.html', None), ('quiz-all.html', 15), ('tr/quiz-all.html', 15)):
        ctx, page = fresh(lab, srv, sw=False); page.goto(srv.url + path, wait_until='load'); page.wait_for_timeout(150)
        files = set(loaded(page))
        ok(f'{path}: لا يحمّل ملف كل الدروس', not files & {'data.js', 'tr/data_tr.js'}, files)
        q = lambda: page.inner_text('#qtext'); ar = lambda s: bool(re.search('[ء-ي]{3}', s)) and not re.search('[a-zğışçö]{4}', s)
        a = q(); page.context.set_offline(True); page.click('#qlang'); page.wait_for_timeout(150); b = q()
        ok(f'{path}: زر اللغة يبدّل السؤال نفسه، ولو بلا إنترنت', a and b and a != b and ar(a) != ar(b), (a, b))
        page.click('#qlang'); page.wait_for_timeout(100); ok(f'{path}: ويعود', q() == a); page.context.set_offline(False)
        n = 0
        while page.locator('#qcard').is_visible() and n < 60:
            page.locator('#qopts .qopt').first.click(); page.click('#qnext'); n += 1
        ok(f'{path}: يكتمل الاختبار وتظهر النتيجة', page.locator('#qres').is_visible() and (count is None or n == count) and n >= 5, n)
        best = page.evaluate('JSON.parse(localStorage.getItem("wt.progress.v1") || "{}")')
        ok(f'{path}: أفضل نتيجة تُحفظ بالصيغة نفسها، بلا أخطاء', any(isinstance(v.get('best'), list) and len(v['best']) == 2 for v in best.values()) and clean(page), (best, page.errors, page.bad)); ctx.close()

# ------------------------------------------------------------------ البطاقات
def check_cards(lab, srv):
    print('البطاقات')
    for path in ('cards.html', 'tr/cards.html'):
        ctx, page = fresh(lab, srv, sw=False); page.goto(srv.url + path, wait_until='load'); page.wait_for_timeout(200)
        D = page.evaluate('JSON.parse(document.getElementById("cardData").textContent)')
        ok(f'{path}: لكل درس عبارته الجامعة', {c['n'] for c in D['cards'] if c.get('j')} == {int(n) for n in D['lessons']}, sorted(D['lessons']))
        lb = page.locator('#cards .qlang button'); before = page.inner_text('#cards'); lb.click(); page.wait_for_timeout(700); after = page.inner_text('#cards')
        ok(f'{path}: زر اللغة يبدّل البطاقات في مكانها، بلا أخطاء', before != after and page.url.endswith(path) and clean(page), (page.url, page.errors, page.bad)); ctx.close()

# ------------------------------------------------------------------ الخريطة
def check_map(lab, srv):
    print('الخريطة')
    for pre in ('', 'tr/'):
        ctx, page = fresh(lab, srv, sw=False); titles = {}
        for h, part in (('', 'l1'), ('#l1', 'l1'), ('#l2', 'l2'), ('#l101', 'f1'), ('#l999', 'l1')):
            page.goto('about:blank'); page.goto(srv.url + pre + 'map.html' + h, wait_until='load'); page.wait_for_timeout(120)
            got = [x for x in loaded(page) if x.endswith(('map.js', 'data.js', 'data_tr.js'))]
            titles[h] = page.inner_text('#brandT') if page.locator('#brandT').count() else ''
            ok(f'{pre}map.html{h or " بلا رقم"}: ملف درسها وحده، وفروعها مرسومة', got == [f'{pre}{part}/map.js'] and page.locator('.node').count() > 8, (got, page.locator('.node').count()))
        ok(f'{pre}map.html: لكل درس عنوانه، والرقم المجهول يفتح الدرس الأول', titles[''] == titles['#l1'] == titles['#l999'] and len({titles['#l1'], titles['#l2'], titles['#l101']}) == 3, titles)
        page.evaluate('location.hash = "#l102"'); page.wait_for_timeout(900)
        ok(f'{pre}map.html: تغيير الرقم في العنوان يفتح خريطة الدرس الآخر، بلا أخطاء', page.inner_text('#brandT') not in titles.values() and clean(page), (page.errors, page.bad))
        ok(f'{pre}map.html: معاني الكلمات في البطاقات', page.evaluate('JSON.stringify(window.LESSONS || "").includes("class=\\\\\\"gl")') or page.evaluate('!!document.getElementById("glData")'))
        page.route('**/map.js', lambda r: r.abort()); page.goto('about:blank'); page.goto(srv.url + pre + 'map.html#l2', wait_until='load')
        ok(f'{pre}map.html: إن تعذّر ملف الدرس ظهرت رسالة «لا اتصال» لا صفحة فارغة', page.locator('#mapoff').is_visible() and page.locator('#mapoff button').is_visible()); ctx.close()

# ------------------------------------------------------------------ أغلفة السلاسل والدروس
def drawn(page, sel):
    """يمرّ القارئ على الأغلفة كلها: كم غلافًا، وكم صورة ظهرت فعلًا"""
    for k in range(page.locator(sel).count()): page.locator(sel).nth(k).scroll_into_view_if_needed(); page.wait_for_timeout(60)
    page.wait_for_timeout(300); return page.evaluate('s => { const c = [...document.querySelectorAll(s)]; return [c.length, c.filter(i => i.complete && i.naturalWidth > 0).length]; }', sel)

def check_covers(lab, srv):
    print('أغلفة السلاسل والدروس')
    for path, sel in (('index.html', '.hxcov img'), ('tr/index.html', '.hxcov img'), ('fiqh-muyassar.html', '.lth .lcov img'), ('tr/fiqh-muyassar.html', '.lth .lcov img')):
        ctx, page = fresh(lab, srv, sw=False); page.goto(srv.url + path, wait_until='load'); page.wait_for_timeout(300)
        n = page.locator(sel).count(); lazy = page.locator(sel + '[loading=lazy]').count(); eager = page.locator('.sgrid [style*="--img"], .hxlist [style*="--img"]').count()
        ok(f'{path}: لا تُنزَّل الأغلفة البعيدة عند الفتح', n >= 7 and lazy == n and not eager, (n, lazy, eager))
        a = drawn(page, sel); ok(f'{path}: وتظهر كلها حين يصل إليها القارئ، بلا أخطاء', a == [n, n] and clean(page), (a, page.errors, page.bad)); ctx.close()

def check_teaser(lab, srv):
    print('المقطع التعريفي أسفل الرئيسية')
    f = f'{REPO}/docs/media/teaser.mp4'; real = os.path.exists(f); asked = lambda i: [x for x in srv.log[i:] if 'teaser.mp4' in x['path']]
    if real: srv.overlay['media/teaser.mp4'] = open(f, 'rb').read()
    for path in ('index.html', 'tr/index.html'):
        ctx, page = fresh(lab, srv, sw=False); i = srv.mark(); page.goto(srv.url + path, wait_until='load'); page.wait_for_timeout(1200)
        ok(f'{path}: لا يُنزَّل منه شيء عند الفتح', not asked(i) and page.locator('.teaser video').get_attribute('poster'), asked(i))
        page.locator('.teaser video').scroll_into_view_if_needed(); page.wait_for_timeout(1500); v = page.evaluate('() => { const v = document.querySelector(".teaser video"); return [v.readyState, v.duration || 0, !!document.querySelector(".teaser .soon")]; }')
        if real: ok(f'{path}: وتظهر مدته حين يصل إليه القارئ، وهو جاهز للتشغيل', v[0] >= 1 and v[1] > 10 and not v[2] and clean(page), (v, page.errors))
        else: ok(f'{path}: والملف غير موجود: تظهر عبارة «قريبًا»', v[2], v)
        ctx.close()
    srv.overlay.pop('media/teaser.mp4', None)

# ------------------------------------------------------------------ واجب اليوم
def week(start, t, days=5):
    from datetime import date, timedelta
    d0 = date.fromisoformat(start)
    return dict(title={'ar': f'أسبوع {t}', 'tr': f'Hafta {t}'}, sub={'ar': f'وصف {t}', 'tr': f'Tanım {t}'},
                days=[dict(date=str(d0 + timedelta(i)), segment={'ar': f'عنوان {t}{i + 1}', 'tr': f'Başlık {t}{i + 1}'}, ilm={'ar': f'علم {t}{i + 1}', 'tr': f'ilim {t}{i + 1}'}) for i in range(days)])

def check_homework(lab, srv):
    print('واجب اليوم')
    for path in ('index.html', 'tr/index.html'):
        ctx, page = fresh(lab, srv, sw=False); held = []
        page.route('**/tasks.json', lambda r: held.append(r)); page.goto(srv.url + path, wait_until='load'); page.wait_for_timeout(300)
        look = lambda: page.evaluate('''() => { const b = document.querySelector('#todayBand'), r = b.getBoundingClientRect(), l = document.querySelector('#latest').getBoundingClientRect(); return [b.hidden, b.innerText, Math.round(r.height), Math.round(l.top)]; }''')
        a = look(); ok(f'{path}: البطاقة كاملة قبل أن يصل ملف الواجبات', held and not a[0] and len(a[1]) > 40 and page.locator('#todayBand .wkprog .dot').count() == 5, a)
        for r in held: r.continue_()
        page.unroute('**/tasks.json')
        page.wait_for_timeout(500); ok(f'{path}: ولا يتحرك شيء حين يصل', look() == a and page.evaluate('__perf.cls') < .01, (a, look(), page.evaluate('__perf.shifts')))
        t = page.evaluate('() => { const d = new Date(), p = n => String(n).padStart(2, "0"); return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate()); }')
        off = page.inner_text('#todayDone'); page.click('#todayDone'); done = lambda: page.evaluate('JSON.parse(localStorage.getItem("wt.tasks.v1") || "{}")')
        ok(f'{path}: «أنهيتُ» تُحفظ بالصيغة نفسها وتظهر في نقاط الأسبوع', done() == {t: 1} and page.inner_text('#todayDone') != off and page.locator('.wkprog .dot.done').count() == 1, done())
        page.click('#todayDone'); ok(f'{path}: وتُلغى بضغطة ثانية', done() == {} and page.inner_text('#todayDone') == off)
        page.click('#todayText'); page.wait_for_url('**/tasks.html'); page.wait_for_selector('.daytabs'); ok(f'{path}: الضغط على البطاقة يفتح صفحة الواجبات، بلا أخطاء', clean(page), (page.errors, page.bad)); ctx.close()
    # ملف أحدث مما في الصفحة، وأسابيع قادمة نُشرت دفعة واحدة فصار أسبوع الطالب في ملفه المستقل
    day = lab.day; from datetime import date, timedelta; D = date.fromisoformat(day); mon = lambda k: str(D + timedelta(7 * k - 2))
    weeks = [week(mon(-2), 'أ'), week(mon(-1), 'ب'), week(mon(0), 'ج'), week(mon(1), 'د'), week(mon(2), 'ه')]
    older = [w['days'][0]['date'] for w in weeks[:3]]; keep = dict(srv.overlay)
    srv.overlay['tasks.json'] = json.dumps(dict(weeks=weeks[3:], older=older)).encode()
    for w, s in zip(weeks[:3], older): srv.overlay[f'tasks/{s}.json'] = json.dumps(w).encode()
    ctx, page = fresh(lab, srv, sw=False); i = srv.mark(); page.goto(srv.url + 'index.html', wait_until='load'); page.wait_for_timeout(500)
    ok('أسابيع قادمة نُشرت معًا: الرئيسية تعرض واجب اليوم من ملف أسبوعه', page.inner_text('#todaySeg') == 'عنوان ج3', page.inner_text('#todaySeg'))
    ok('ولا تجلب إلا ملفه (وما بعده)', [x['path'] for x in srv.log[i:] if x['path'].startswith('tasks/')] == [f'tasks/{older[2]}.json'], [x['path'] for x in srv.log[i:] if 'tasks' in x['path']])
    page.goto(srv.url + 'tasks.html', wait_until='load'); page.wait_for_selector('.daytabs')
    ok('وصفحة الواجبات كذلك، بلا أخطاء', 'أسبوع ج' in page.inner_text('#wkIntro') and clean(page), (page.inner_text('#wkIntro'), page.errors, page.bad)); ctx.close()
    # بين أسبوعين مضيا: صفحة الواجبات على آخر أسبوع بدأ، والرئيسية تشير إلى القادم
    gap = [week(mon(-2), 'أ'), week(str(D + timedelta(3)), 'ب'), week(mon(3), 'ج'), week(mon(4), 'د')]
    srv.overlay['tasks.json'] = json.dumps(dict(weeks=gap[2:], older=[w['days'][0]['date'] for w in gap[:2]])).encode()
    for w in gap[:2]: srv.overlay[f'tasks/{w["days"][0]["date"]}.json'] = json.dumps(w).encode()
    ctx, page = fresh(lab, srv, sw=False); page.goto(srv.url + 'index.html', wait_until='load'); page.wait_for_timeout(500); a = page.inner_text('#todaySeg')
    page.goto(srv.url + 'tasks.html', wait_until='load'); page.wait_for_selector('.daytabs'); b = page.inner_text('#wkIntro')
    ok('يوم بين أسبوعين: الرئيسية تشير إلى القادم، وصفحة الواجبات على آخر أسبوع بدأ', a == 'أسبوع ب' and 'أسبوع أ' in b, (a, b)); ctx.close()
    srv.overlay = keep

# ------------------------------------------------------------------ الحفظ بلا إنترنت
def saved(page): return page.evaluate('caches.open("wt-files").then(c => c.keys()).then(k => k.map(r => decodeURIComponent(new URL(r.url).pathname.slice(1))))')

def check_offline(lab, srv):
    print('الحفظ بلا إنترنت (متصفح حقيقي)')
    ctx, page = fresh(lab, srv); page.goto(srv.url + 'index.html', wait_until='load'); page.wait_for_function('navigator.serviceWorker.controller')
    REV = json.loads(re.search(r'const REV = (\{.*?\});', srv.body('sw.js').decode(), re.S).group(1)); want = {p for p in REV if not p.startswith('tr/')}
    end = time.time() + 90
    while time.time() < end and not want <= set(saved(page)): page.wait_for_timeout(500)
    ok(f'مكتبة العربية كلها محفوظة ({len(want)} ملفًا)', want <= set(saved(page)), sorted(want - set(saved(page)))[:4])
    srv.down = True
    for p, sel in (('l2/text.html', 'main .doc'), ('f1/quiz.html', '#qtext:not(:empty)'), ('map.html#l101', '.node'), ('cards.html', '#cards'), ('quiz-all.html', '#qtext:not(:empty)'), ('index.html', '#todayBand:not([hidden])'), ('tasks.html', '.daytabs')):
        page.goto(srv.url + p); page.wait_for_timeout(400); ok(f'بلا إنترنت: {p}', page.locator(sel).count() > 0)
    for p, sel in (('index.html', '.hxcov img'), ('fiqh-muyassar.html', '.lth .lcov img')): page.goto(srv.url + p); a = drawn(page, sel); ok(f'بلا إنترنت: أغلفة {p}', a[0] == a[1] > 0, a)
    page.goto(srv.url + 'index.html'); page.fill('#libQ', 'الوضوء'); page.wait_for_timeout(700); ok('بلا إنترنت: البحث داخل الدروس', page.locator('#inHits .hit').count() > 0)
    page.goto(srv.url + 'l1/quiz.html'); page.click('#qlang'); page.wait_for_timeout(200); ok('بلا إنترنت: زر اللغة داخل الاختبار', bool(re.search('[a-zğışçö]{4}', page.inner_text('#qtext'))))
    srv.down = False
    # نشر جديد والصفحة مفتوحة: يُطلب الحفظ الهادئ من النسخة الجديدة حين تتولى، بلا فتح صفحة أخرى
    page.goto(srv.url + 'l1/index.html', wait_until='load'); page.wait_for_timeout(6500)
    ver = srv.publish({p: srv.body(p).replace(b'</body>', b'<!-- new --></body>', 1) for p in ('f7/text.html', 'f7/qa.html', 'l3/slides.html')}); i = srv.mark()
    page.evaluate('navigator.serviceWorker.getRegistration().then(g => g.update())'); took = wait_version(page, ver, 20); t0 = time.time(); got = []
    while time.time() - t0 < 15:
        got = [x['path'] for x in srv.log[i:] if x['status'] == 200 and x['sw'] and x['end'] and x['path'] != 'sw.js']
        if len(got) >= 3: break
        page.wait_for_timeout(300)
    ok('نشر جديد والصفحة مفتوحة: تُنزَّل الملفات المتغيّرة وحدها، بلا فتح صفحة أخرى', took and sorted(got) == ['f7/qa.html', 'f7/text.html', 'l3/slides.html'], (took, got))
    page.wait_for_timeout(500); srv.down = True; page.goto(srv.url + 'f7/text.html'); ok('ثم تُفتح بمحتواها الجديد بلا إنترنت', '<!-- new -->' in page.content()); ctx.close(); srv.down = False; srv.overlay = {}

# ------------------------------------------------------------------ توافق نسختين
ROUND = ['index.html', 'l1/index.html', 'l1/quiz.html', 'f1/quiz.html', 'quiz-all.html', 'cards.html', 'map.html#l1', 'map.html#l102', 'tasks.html', 'l2/text.html', 'tr/index.html', 'tr/l1/quiz.html', 'tr/map.html#l2', 'tr/cards.html']
def check_versions(lab, site, old):
    """طالب محفوظة عنده النسخة السابقة ثم نُشرت الجديدة، وخليط من صفحات نسخة وملفات الأخرى (ذاكرة المتصفح حتى 10 دقائق)"""
    print('توافق النسخة السابقة مع الجديدة')
    ALIVE = {'index.html': '#todayBand:not([hidden]) #todayText:not(:empty)', 'l1/index.html': 'main a[href="text.html"]', 'quiz.html': '#qtext:not(:empty)', 'quiz-all.html': '#qtext:not(:empty)',
             'cards.html': '#cards button', 'map.html': '.node', 'tasks.html': '.daytabs', 'text.html': 'main .doc'}
    alive = lambda page, p: page.locator(next(s for k, s in sorted(ALIVE.items(), key=lambda x: -len(x[0])) if p.split('#')[0].endswith(k))).count() > 0
    def tour(page, srv, name, only=ROUND):
        wrong = []
        for p in only:
            page.errors.clear(); page.bad.clear(); page.goto('about:blank'); page.goto(srv.url + p, wait_until='load'); page.wait_for_timeout(250)
            if not clean(page) or not alive(page, p): wrong.append((p, page.errors[:1], page.bad[:1], alive(page, p)))
        ok(name, not wrong, wrong[:4])
    # 1) هاتف محفوظة فيه النسخة السابقة كاملة، ثم نُشرت الجديدة
    srv = Server(old).start(); ctx, page = fresh(lab, srv)
    page.goto(srv.url + 'index.html', wait_until='load'); page.wait_for_function('navigator.serviceWorker.controller'); page.wait_for_timeout(6500); srv.idle(3, 60); n = len(saved(page))
    page.evaluate('localStorage.setItem("wt.progress.v1", JSON.stringify({ 1: { text: 1, best: [7, 9] }, 101: { map: 1 } }))'); keep = page.evaluate('localStorage.getItem("wt.progress.v1")')
    srv.root = os.path.realpath(site); i = srv.mark(); ver = re.search(r"const VERSION = '([^']*)'", srv.body('sw.js').decode()).group(1)
    page.goto(srv.url + 'map.html#l2', wait_until='load'); ok('أول فتح بعد النشر: الصفحة القديمة المحفوظة تعمل', page.locator('.node').count() > 8 and clean(page), (page.errors, page.bad))
    ok('ثم تتولى النسخة الجديدة', wait_version(page, ver, 40)); tour(page, srv, 'وكل الصفحات تعمل بعدها بلا خطأ')
    page.goto(srv.url + 'l1/index.html', wait_until='load'); page.wait_for_timeout(6500); srv.idle(3, 90)
    full = [x['path'] for x in srv.log[i:] if x['status'] == 200 and x['path'] != 'sw.js']; same = [p for p in set(full) if os.path.exists(f'{old}/{p}') and open(f'{old}/{p}', 'rb').read() == srv.body(p) and p not in ('tasks.json',)]
    ok(f'ولا يُنزَّل ملف لم يتغيّر ({n} محفوظًا قبل، {len(full)} نزل بعد)', not same, same[:5])
    ok('وتقدّم الطالب كما هو', page.evaluate('localStorage.getItem("wt.progress.v1")') == keep); srv.down = True
    page.goto(srv.url + 'f2/quiz.html'); page.wait_for_timeout(300); ok('والمكتبة الجديدة كلها بلا إنترنت', page.locator('#qtext:not(:empty)').count() == 1); ctx.close(); srv.stop()
    # 2) صفحات جديدة مع سكربت قديم، و3) صفحات قديمة مع سكربت جديد
    for name, base, js in (('صفحات جديدة مع سكربت النسخة السابقة: لا خطأ', site, old), ('صفحات سابقة مع السكربت الجديد: لا خطأ', old, site)):
        srv = Server(base).start(); srv.overlay['assets/site.js'] = open(f'{js}/assets/site.js', 'rb').read(); srv.overlay['tasks.json'] = open(f'{site}/tasks.json', 'rb').read()
        ctx, page = fresh(lab, srv, sw=False); tour(page, srv, name); ctx.close(); srv.stop()

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--site', required=True); ap.add_argument('--old', help='موقع النشر السابق (مبنيًّا)')
    ap.add_argument('--only', default='search,quiz,cards,map,covers,teaser,homework,offline,versions'); a = ap.parse_args(); t = time.time()
    lab = Lab(a.site, 'none', cpu=1); srv = Server(a.site).start()
    try:
        for k in a.only.split(','):
            if k == 'versions':
                if a.old: check_versions(lab, a.site, a.old)
            else: globals()['check_' + k](lab, srv)
        ok('لم يخرج طلب واحد من الجهاز', not lab.leaks, lab.leaks[:3])
    finally: lab.close(); srv.stop()
    print(f'{"✗ فشل " + str(len(bad)) if bad else "✓ نجح كل شيء"} · {time.time() - t:.0f} ث'); sys.exit(1 if bad else 0)

if __name__ == '__main__': main()
