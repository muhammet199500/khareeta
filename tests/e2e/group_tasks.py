# -*- coding: utf-8 -*-
"""الواجبات بأسابيع مصطنعة (نصوص تجريبية لا علاقة لها بالواجب الحقيقي) وساعة مثبَّتة: أسبوع اليوم وتبويبات الأيام و«أنهيتُ» والتراجع،
وما قبل الأسبوع وما بعده، ولا أسبوع، والاسم وملف PDF، والسؤال الخاص لا يدخل الملف، والتنبيه، وانقطاع الشبكة."""
import base64, json, re
from lib import case, eq, ls, main, ok, until

L = lambda ar, tr: {'ar': ar, 'tr': tr}
def day(d, i): return {'date': d, 'segment': L(f'مقطع تجريبي {i}', f'Deneme bölümü {i}'), 'amal': L(f'عمل تجريبي {i}', f'Deneme ameli {i}'), 'ilm': L(f'علم تجريبي {i}', f'Deneme ilmi {i}')}


WEEK = {'title': L('أسبوع تجريبي', 'Deneme haftası'), 'sub': L('وصف تجريبي', 'Deneme açıklaması'), 'track': True,
        'days': [day(f'2027-03-0{i}', i) for i in range(1, 6)],
        'final': {'date': '2027-03-05', 'title': L('مراجعة تجريبية', 'Deneme muhasebesi'), 'q1': L('سؤال أول؟', 'Birinci soru?'), 'q1opts': {'ar': ['نعم', 'بعضه', 'لا'], 'tr': ['Evet', 'Kısmen', 'Hayır']},
                  'q2': L('سؤال خاص تجريبي؟', 'Özel deneme sorusu?'), 'q3': L('سؤال عام تجريبي؟', 'Genel deneme sorusu?'), 'pledge': L('تعهد تجريبي', 'Deneme taahhüdü'), 'private': ['q2']}}
NEXT = {'title': L('الأسبوع التالي', 'Sonraki hafta'), 'sub': L('وصف التالي', 'Sonraki açıklama'), 'days': [day('2027-03-08', 8), day('2027-03-09', 9)]}
NOTE = dict(WEEK, notice={'title': L('تنبيه تجريبي', 'Deneme uyarısı'), 'ar': 'نص التنبيه', 'tr': 'Uyarı metni', 'ok': L('فهمت', 'Anladım')})


def at(d): return f'2027-{d}T10:00:00+03:00'


def start(t, now, weeks=(WEEK, NEXT), page='tasks.html', **kw):
    """يفتح صفحة الواجبات في تاريخ معيّن وبأسابيع معيّنة."""
    c = t.ctx(now=at(now), **kw)
    c.route('**/tasks.json', lambda r: r.fulfill(json={'weeks': list(weeks)}))
    pg = c.new_page(); pg.goto(t.url(page))
    if page == 'tasks.html': pg.wait_for_selector('.daytabs, #taskEmpty:not([hidden])')
    return pg


def shown(pg): return pg.locator('#taskList > .tday, #wkFinal > section').evaluate_all('l => l.findIndex(p => !p.hidden)')
def txt(pg, k): return json.loads(pg.get_attribute('[data-ts]', 'data-ts'))[k]


@case('أسبوع اليوم: تُفتح الصفحة على واجب اليوم وحده، ولكل يوم زره، واليوم مميَّز')
def current_week(t):
    pg = start(t, '03-03')
    eq(pg.locator('.daytabs [role=tab]').count(), 7, 'خمسة أيام ومراجعة وإرسال')
    eq(shown(pg), 2, 'اليوم المعروض')
    ok(t.ar('عمل تجريبي 3', 'Deneme ameli 3') in pg.inner_text('.tday:visible'), 'نص واجب اليوم')
    eq(pg.locator('.daytabs .today').get_attribute('data-date'), '2027-03-03', 'زر اليوم')
    eq(pg.locator('.daytabs [aria-selected=true]').get_attribute('data-date'), '2027-03-03', 'الزر المختار')
    pg.locator('.daytabs [role=tab]').nth(0).click()
    eq(shown(pg), 0, 'اليوم الأول بعد الضغط على زره')
    r = pg.evaluate("(() => { const b = document.querySelector('.daytabs').getBoundingClientRect(), x = document.querySelector('.daytabs [aria-selected=true]').getBoundingClientRect(); return x.left >= b.left - 2 && x.right <= b.right + 2; })()")
    until(lambda: r, 'زر اليوم المختار ظاهر كاملًا في الشريط')


@case('«أنهيتُ» والتراجع: يُحفظ ليومه، ويبقى بعد إعادة التحميل، ويتفق مع بطاقة اليوم في الرئيسية')
def done_undo(t):
    pg = start(t, '03-03')
    b = pg.locator('.tday:visible .donebtn')
    b.click()
    eq((b.inner_text(), ls(pg, 'wt.tasks.v1')), (txt(pg, 'doneOn'), {'2027-03-03': 1}), 'بعد الضغط')
    until(lambda: 'done' in pg.locator('.daytabs .today').get_attribute('class'), 'علامة على زر اليوم', timeout=2)          # تُرسم بعد الضغط بلحظة
    pg.reload(); pg.wait_for_selector('.daytabs')
    eq(b.get_attribute('aria-pressed'), 'true', 'بعد إعادة التحميل')
    pg.goto(t.url()); pg.wait_for_selector('#todayBand:visible')
    eq(pg.get_attribute('#todayDone', 'aria-pressed'), 'true', 'زر الرئيسية')
    ok(t.ar('عمل تجريبي 3', 'Deneme ameli 3') in pg.inner_text('#todayText'), 'نص واجب اليوم في الرئيسية')
    pg.click('#todayDone')
    eq(ls(pg, 'wt.tasks.v1'), {}, 'التراجع')
    pg.click('#todayText'); pg.wait_for_url('**/tasks.html'); pg.wait_for_selector('.daytabs')
    eq(b.get_attribute('aria-pressed'), 'false', 'التراجع يظهر في صفحة الواجبات')


@case('أيام فاتت بلا تسجيل: تنبيه في واجب اليوم، وزره يفتح ذلك اليوم، ويختفي بعد تسجيله')
def missed_days(t):
    pg = start(t, '03-03', store={'wt.tasks.v1': {'2027-03-01': 1}})
    eq(pg.locator('.tday:visible .missed p').count(), 1, 'يوم واحد فات')
    ok('missed' in pg.locator('.daytabs [data-date="2027-03-02"]').get_attribute('class'), 'علامة على زر اليوم الفائت')
    pg.click('.tday:visible .missed .linkbtn')
    eq(shown(pg), 1, 'فُتح اليوم الفائت')
    pg.locator('.tday:visible .donebtn').click()
    pg.locator('.daytabs .today').click()
    ok(not pg.is_visible('.tday .missed'), 'التنبيه يختفي')


@case('متابعة اليوم: نعم ولا، وسبب الإخفاق يظهر عند «لا»، والمراجعة الختامية والتعهد تُحفظ كلها')
def tracking(t):
    pg = start(t, '03-03')
    d = pg.locator('.tday:visible')
    ok(not d.locator('.track .tnote').is_visible(), 'لا سؤال عن السبب قبل الجواب')
    d.locator('.yn').nth(0).locator('.ynb').nth(0).click()
    d.locator('.yn').nth(1).locator('.ynb').nth(1).click()
    d.locator('.track textarea').fill('سبب تجريبي')
    pg.click('.daytabs .fin')
    f = pg.locator('#wkFinal .final')
    f.locator('.fq .ynb').nth(1).click()
    f.locator('textarea').nth(0).fill('جواب خاص'); f.locator('textarea').nth(1).fill('جواب عام')
    ok(txt(pg, 'privQ') in f.inner_text(), 'تنبيه أن السؤال الخاص لا يُرسل')
    f.locator('.pledge .donebtn').click()
    want = {'2027-03-03': {'seg': 1, 'kept': 0, 'why': 'سبب تجريبي'}, 'final:2027-03-05': {'q1': 1, 'q2': 'جواب خاص', 'q3': 'جواب عام', 'pledge': True}}
    eq(ls(pg, 'wt.tasklog.v1'), want, 'المحفوظ')
    pg.reload(); pg.wait_for_selector('.daytabs')
    eq(d.locator('.track textarea').input_value(), 'سبب تجريبي', 'السبب بعد إعادة التحميل')
    eq(f.locator('textarea').nth(1).input_value(), 'جواب عام', 'جواب المراجعة بعد إعادة التحميل')


SPY = '''const F = CanvasRenderingContext2D.prototype.fillText; window.__drawn = [];
CanvasRenderingContext2D.prototype.fillText = function (s) { window.__drawn.push(String(s)); return F.apply(this, arguments); };'''
LOG = {'wt.tasks.v1': {'2027-03-01': 1}, 'wt.tasklog.v1': {'2027-03-01': {'seg': 1, 'kept': 0, 'why': 'سبب تجريبي'}, 'final:2027-03-05': {'q1': 0, 'q2': 'سرٌّ لا يُرسل', 'q3': 'جواب عام', 'pledge': True}}}


def pdf_ok(t, pg, b, name):
    """بنية ملف PDF سليمة: الفهرس يشير إلى مواضعه، والصورة التي فيه تُفتح بالمقاس المكتوب."""
    ok(b.startswith(b'%PDF-1.4') and b.rstrip().endswith(b'%%EOF'), 'بداية الملف ونهايته')
    xref = int(re.search(rb'startxref\n(\d+)', b).group(1))
    ok(b[xref:xref + 4] == b'xref', 'موضع الفهرس')
    for n, off in enumerate(re.findall(rb'(\d{10}) 00000 n', b), 1): ok(b[int(off):].startswith(b'%d 0 obj' % n), f'موضع القسم {n}')
    m = re.search(rb'/Width (\d+) /Height (\d+) .*?/Length (\d+) >>\nstream\n', b)
    w, h, size = map(int, m.groups())
    got = pg.evaluate("async s => { const i = new Image(); i.src = 'data:image/jpeg;base64,' + s; await i.decode(); return [i.naturalWidth, i.naturalHeight]; }", base64.b64encode(b[m.end():m.end() + size]).decode())
    eq(got, [w, h], 'مقاس الصورة داخل الملف')


@case('إرسال الواجب: يطلب الاسم أولًا، ثم ينزل ملف PDF سليم باسم الطالب، وليس فيه السؤال الخاص ولا جوابه')
def send_pdf(t):
    c = t.ctx(w=1366, h=768, now=at('03-05'), store=LOG)
    c.add_init_script(SPY + "Object.defineProperty(Navigator.prototype, 'share', { value: undefined, configurable: true });")
    c.route('**/tasks.json', lambda r: r.fulfill(json={'weeks': [WEEK]}))
    pg = c.new_page(); pg.goto(t.url('tasks.html')); pg.wait_for_selector('.daytabs')
    pg.click('.daytabs .send')
    box = pg.locator('.sendbox')
    box.locator('button.btn').first.click()
    eq(box.locator('.sendmsg').inner_text(), txt(pg, 'noName'), 'بلا اسم')
    box.locator('input').fill('طالب تجريبي')
    with pg.expect_download() as d: box.locator('button.btn').first.click()
    f = d.value
    ok(f.suggested_filename.endswith('طالب-تجريبي.pdf'), f'اسم الملف: {f.suggested_filename}')
    pdf_ok(t, pg, open(f.path(), 'rb').read(), 'طالب تجريبي')
    drawn = ' '.join(pg.evaluate('window.__drawn'))
    for w in ('طالب تجريبي', 'سبب تجريبي', 'جواب عام', t.ar('سؤال عام تجريبي؟', 'Genel deneme sorusu?'), t.ar('تعهد تجريبي', 'Deneme taahhüdü')): ok(w in drawn, f'غائب عن الملف: {w}')
    for w in ('سرٌّ لا يُرسل', t.ar('سؤال خاص تجريبي؟', 'Özel deneme sorusu?')): ok(w not in drawn, f'السؤال الخاص دخل الملف: {w}')
    eq(box.locator('.sendmsg').inner_text(), txt(pg, 'dlDone'), 'الرسالة بعد التنزيل')
    pg.reload(); pg.wait_for_selector('.daytabs'); pg.click('.daytabs .send')
    eq(box.locator('input').input_value(), 'طالب تجريبي', 'الاسم محفوظ')


@case('إرسال الواجب من الهاتف: يفتح قائمة المشاركة بملف PDF، وإغلاقها ليس خطأ، وانتهاء مهلة الضغطة يظهر له زر')
def send_share(t):
    c = t.ctx(now=at('03-05'), store=dict(LOG, **{'wt.name': '"طالب"'}))
    c.add_init_script("""window.__shared = []; window.__fail = null; Navigator.prototype.canShare = () => true;
      Navigator.prototype.share = async d => { window.__shared.push([d.files[0].name, d.files[0].type, d.files[0].size]); if (window.__fail) throw new DOMException('x', window.__fail); };""")
    c.route('**/tasks.json', lambda r: r.fulfill(json={'weeks': [WEEK]}))
    pg = c.new_page(); pg.goto(t.url('tasks.html')); pg.wait_for_selector('.daytabs'); pg.click('.daytabs .send')
    btn, again, msg = pg.locator('.sendrow button').nth(0), pg.locator('.sendrow button').nth(1), pg.locator('.sendmsg')
    n = lambda k: until(lambda: len(pg.evaluate('window.__shared')) == k and btn.is_enabled(), f'المشاركة رقم {k}')
    btn.click(); n(1)
    name, kind, size = pg.evaluate('window.__shared[0]')
    ok(kind == 'application/pdf' and name.endswith('.pdf') and size > 10000, f'الملف المشارَك {name} {size}')
    eq(msg.inner_text(), '', 'لا رسالة بعد النجاح')
    pg.evaluate("window.__fail = 'AbortError'"); btn.click(); n(2)
    eq(msg.inner_text(), '', 'إغلاق القائمة ليس خطأ')
    pg.evaluate("window.__fail = 'NotAllowedError'"); btn.click(); n(3)
    ok(again.is_visible(), 'زر «الملف جاهز»')
    pg.evaluate("window.__fail = 'DataError'"); again.click(); n(4)
    eq(msg.inner_text(), txt(pg, 'shareErr'), 'رسالة الخطأ')
    ok(pg.is_visible('.sendrow a'), 'رابط حفظ الملف')


@case('إرسال الواجب من iPhone بلا مشاركة ملفات: تظهر صورة الواجب ليحفظها، لا رابط لا يعمل')
def send_iphone(t):
    c = t.ctx(now=at('03-05'), store=dict(LOG, **{'wt.name': '"طالب"'}),
              user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1')
    c.add_init_script("Object.defineProperty(Navigator.prototype, 'share', { value: undefined, configurable: true });")
    c.route('**/tasks.json', lambda r: r.fulfill(json={'weeks': [WEEK]}))
    pg = c.new_page(); pg.goto(t.url('tasks.html')); pg.wait_for_selector('.daytabs'); pg.click('.daytabs .send')
    pg.locator('.sendrow button').first.click()
    pg.wait_for_selector('.sendpic:visible')
    ok(pg.evaluate("document.querySelector('.sendpic').src.startsWith('data:image/jpeg') && document.querySelector('.sendpic').naturalWidth") == 1080, 'صورة الواجب')
    eq(pg.inner_text('.sendmsg'), txt(pg, 'picHelp'), 'الشرح')


@case('قبل بداية الأسبوع، وبين أسبوعين، وبعد آخر أسبوع: الصفحة تعرض أقرب أسبوع، والرئيسية تدل عليه')
def around_the_week(t):
    pg = start(t, '02-27')
    eq((shown(pg), pg.locator('.daytabs .today').count()), (0, 0), 'قبل الأسبوع: أول يوم')
    pg.goto(t.url()); pg.wait_for_selector('#todayBand:visible')
    eq((pg.inner_text('#todayWhere'), pg.is_visible('#todayDone')), (txt(pg, 'week'), False), 'الرئيسية قبل الأسبوع: «واجب الأسبوع» بلا زر أنهيتُ')
    pg = start(t, '03-06')
    ok(t.ar('أسبوع تجريبي', 'Deneme haftası') in pg.inner_text('#wkIntro') and pg.is_visible('#wkFinal .final'), 'بين أسبوعين: الأسبوع المنتهي على مراجعته، ليرسله من لم يرسله')
    pg.goto(t.url()); pg.wait_for_selector('#todayBand:visible')
    eq(pg.inner_text('#todaySeg'), t.ar('الأسبوع التالي', 'Sonraki hafta'), 'الرئيسية بين أسبوعين')
    pg = start(t, '04-01')
    ok(t.ar('الأسبوع التالي', 'Sonraki hafta') in pg.inner_text('#wkIntro'), 'بعد كل الأسابيع: آخر أسبوع')
    eq(shown(pg), 1, 'آخر يوم في أسبوع بلا مراجعة')
    pg.goto(t.url()); pg.wait_for_load_state('networkidle')
    ok(not pg.is_visible('#todayBand'), 'الرئيسية بلا بطاقة واجب')


@case('لا أسبوع منشور: رسالة واضحة بدل صفحة فارغة')
def no_week(t):
    pg = start(t, '03-03', weeks=[])
    eq(pg.inner_text('#taskEmpty').strip(), txt(pg, 'empty'), 'الرسالة')
    ok(not pg.is_visible('#wkSk'), 'هيكل التحميل اختفى')


@case('انقطاع الشبكة أو خطأ الخادم عند جلب الواجب: يُقال إن السبب الاتصال لا إن الواجب لم يُنشر، ويظهر الواجب وحده إذا عاد الاتصال')
def load_failure(t):
    t.allow(r'^500 ', r'ERR_', r'Failed to load')
    for how in ('abort', '500', 'html'):
        c, on = t.ctx(now=at('03-03')), [True]
        def answer(r):
            if not on[0]: r.fulfill(json={'weeks': [WEEK]})
            elif how == 'abort': r.abort()
            else: r.fulfill(status=500 if how == '500' else 200, body='<h1>error</h1>', content_type='text/html')
        c.route('**/tasks.json', answer)
        pg = c.new_page(); pg.goto(t.url('tasks.html')); pg.wait_for_selector('#taskEmpty:not([hidden])')
        said = pg.inner_text('#taskEmpty'); ok(said != txt(pg, 'empty') and re.search(t.ar('الاتصال', 'bağlantı'), said), f'{how}: {said}')
        on[0] = False; pg.evaluate("dispatchEvent(new Event('online'))"); pg.wait_for_selector('.daytabs', timeout=4000)
        ok(not pg.is_visible('#taskEmpty') and pg.locator('.daytabs').count() == 1, f'{how}: الواجب بعد عودة الاتصال')


@case('تنبيه الأسبوع: يظهر مرة في اليوم، ويُغلق بزره وبـ Esc')
def notice(t):
    pg = start(t, '03-02', weeks=[NOTE])
    ok(pg.is_visible('dialog.wknote[open]') and t.ar('نص التنبيه', 'Uyarı metni') in pg.inner_text('dialog.wknote'), 'التنبيه يظهر')
    pg.click('dialog.wknote button')
    ok(not pg.is_visible('dialog.wknote'), 'يُغلق بزره')
    pg.reload(); pg.wait_for_selector('.daytabs')
    ok(not pg.is_visible('dialog.wknote'), 'لا يتكرر في اليوم نفسه')
    pg.context.clock.set_fixed_time(at('03-03')); pg.reload(); pg.wait_for_selector('.daytabs')
    ok(pg.is_visible('dialog.wknote'), 'يظهر في اليوم التالي')
    pg.keyboard.press('Escape')
    ok(not pg.is_visible('dialog.wknote'), 'يُغلق بـ Esc')


@case('ملف الواجبات المنشور: كل نص بالعربية والتركية، والتواريخ متتابعة بلا تكرار', langs=None)
def real_file(t):
    import urllib.request
    with urllib.request.urlopen(t.base + 'tasks.json') as r: weeks = json.load(r)['weeks']
    bad, dates = [], []
    def both(x, where):
        if not isinstance(x, dict) or not x.get('ar') or not x.get('tr'): bad.append(f'{where}: ليس باللغتين')
        elif isinstance(x['ar'], list) and len(x['ar']) != len(x['tr']): bad.append(f'{where}: العدد مختلف بين اللغتين')
    for w in weeks:
        ds = [d['date'] for d in w['days']]; dates += ds
        for k in ('title', 'sub', 'intro', 'remember', 'goal', 'steps'):
            if k in w: both(w[k], f'{ds[0]} {k}')
        for k, v in (w.get('labels') or {}).items(): both(v, f'{ds[0]} labels.{k}')
        for d in w['days']:
            for k in ('segment', 'amal', 'ilm', 'tatbiq', 'read'):
                if k in d: both(d[k], f"{d['date']} {k}")
        F = w.get('final') or {}
        for k in ('title', 'q1', 'q1opts', 'q2', 'q3', 'pledge'):
            if k in F: both(F[k], f'{ds[0]} final.{k}')
        for k in F.get('private', []):
            if k not in F: bad.append(f'{ds[0]}: سؤال خاص غير موجود {k}')
        if F and F['date'] not in ds: bad.append(f'{ds[0]}: تاريخ المراجعة خارج الأسبوع')
        if 'notice' in w: both(w['notice'], f'{ds[0]} notice')
    if dates != sorted(set(dates)): bad.append(f'التواريخ غير مرتبة أو مكررة: {dates}')
    eq(bad, [], 'ملف الواجبات')


if __name__ == '__main__': main(__file__)
