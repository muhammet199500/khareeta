# -*- coding: utf-8 -*-
"""يوم النشر ويوم الرجوع عنه: هاتف عليه النسخة المنشورة اليوم كاملة، ثم تُنشر هذه النسخة، ثم يُرجع عنها.
في كل مرحلة: تصل النسخة وحدها، ويبقى ما حفظه الطالب، وتعمل الصفحات بلا خطأ وبلا اتصال، والصفحة التي كانت مفتوحة لحظة النشر تكمل.
النسخة المنشورة تُبنى من git: ‏origin/main، فإن كانت هي هذه النسخة نفسها فالتي قبلها. ولاختيار نسخة أخرى: BEFORE=<نسخة>."""
import atexit, hashlib, json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import Skip, case, eq, ls, main, ok, press, until
from sites import ROOT, build_ref

NIYYAH = '4560'
SAVED = "async () => (await (await caches.open('wt-files')).keys()).map(r => decodeURIComponent(new URL(r.url).pathname.slice(1)))"
KEEP = ('wt.progress.v1', 'wt.cards.v1', 'wt.tasks.v1', 'had.fav.ar', 'had.fav.tr', 'tvh_w')
built = []


def before(new):
    if not built:
        rev = lambda r: subprocess.run(['git', '-C', ROOT, 'rev-parse', '-q', '--verify', r], capture_output=True, text=True).stdout
        ref = os.environ.get('BEFORE') or ('HEAD^1' if rev('origin/main') == rev('HEAD') else 'origin/main')
        d = tempfile.mkdtemp(prefix='site-before-'); atexit.register(shutil.rmtree, d, True)
        built.append(build_ref(ref, os.path.join(d, 'site')))
    if not built[0]: raise Skip('النسخة المنشورة ليست في هذا المستودع (BEFORE)')
    if open(os.path.join(built[0], 'sw.js'), 'rb').read() == open(os.path.join(new, 'sw.js'), 'rb').read(): raise Skip('لا فرق بين النسختين في الموقع، فلا نشر يُختبر')
    return built[0]


def same(root, path, text):
    return hashlib.sha256(open(os.path.join(root, path), 'rb').read()).hexdigest() == hashlib.sha256(text.encode()).hexdigest()


FILES = """async () => Promise.all([...document.querySelectorAll('script[src], link[rel=stylesheet]')].map(e => new URL(e.src || e.href)).filter(u => u.origin === location.origin)
  .map(async u => [decodeURIComponent(u.pathname.slice(1)), await (await fetch(u)).text()]))"""


def visit(t, pg, root, *paths):
    """تفتح كل صفحة كاملة من النسخة root نفسها، هي وبرامجها وأنماطها، وبلا خطأ."""
    for p in paths:
        pg.goto('about:blank'); pg.goto(t.url(p))
        f = t.pre + p.split('#')[0]; f += 'index.html' if f == '' or f.endswith('/') else ''
        ok(same(root, f, pg.evaluate('async () => (await fetch(location.pathname)).text()')), f'{f} ليست من النسخة المتوقعة')
        eq([n for n, x in pg.evaluate(FILES) if not same(root, n, x)], [], f'ملفات في {f} ليست من النسخة المتوقعة')
        if 'quiz' in p: pg.wait_for_function("document.querySelector('#qtext').textContent.trim().length > 5")
        if 'map' in p: pg.wait_for_function("document.querySelectorAll('.node').length > 20")
        if 'cards' in p: pg.wait_for_function("document.querySelector('#cQ').textContent.trim().length > 5")
    ok(not t.left(), 'أخطاء: ' + ' | '.join(dict.fromkeys(t.left()))[:500])


def save_all(t, pg):
    """الحفظ في الخلفية لصفحات اللغة: ينتظر حتى يتوقف عدد المحفوظ عن الزيادة"""
    pg.evaluate("l => navigator.serviceWorker.controller.postMessage({ type: 'warm', lang: l })", t.lang); n = [0, 0]
    def settled():
        now = len(pg.evaluate(SAVED)); n[1] = n[1] + 1 if now == n[0] else 0; n[0] = now; return now > 60 and n[1] >= 10
    until(settled, 'الحفظ في الخلفية', timeout=100, step=.4)


def arrive(t, pg):
    """يفتح الطالب الموقع بعد النشر: تصل النسخة في الخلفية وتتولى العمل (وقد تسبق سؤال الاختبار عنها، فيُسأل عن حالها لا عن لحظة وصولها).
    ويُعرف أنها هي من علامات الملفات المحفوظة، لا من ملاحظة ‎__sw_meta.json: فقد تكتبها النسخة السابقة بعدها إن تأخر رد من الخادم"""
    pg.goto('about:blank'); pg.goto(t.url(''))
    state, saved = pg.evaluate("""async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); const w = r.installing || r.waiting || r.active;
      const end = await Promise.race([new Promise(ok => { const see = () => /activated|redundant/.test(w.state) && ok(w.state); w.addEventListener('statechange', see); see(); }), new Promise(ok => setTimeout(() => ok('بعد دقيقة: ' + w.state), 60000))]);
      return [end, (await (await caches.open('wt-files')).keys()).map(q => new URL(q.url)).map(u => [decodeURIComponent(u.pathname.slice(1)), u.searchParams.get('__rev')])]; }""")
    rev = json.loads(re.search(r'const REV = (.*?);\n', open(os.path.join(t.srv.root, 'sw.js'), encoding='utf-8').read(), re.S).group(1))
    eq(state, 'activated', 'حال النسخة'); ok(saved, 'لا ملف محفوظ'); eq([p for p, r in saved if rev.get(p) != r], [], 'محفوظ ليس من هذه النسخة، فلم تتولَّ العمل')


def kept(pg): return {k: v for k in KEEP if (v := ls(pg, k)) is not None}


def favourite(t, pg):
    pg.goto('about:blank'); pg.goto(t.url('hadith.html#fav')); pg.wait_for_selector('#hadVFav .hadrow', timeout=20000); return pg.inner_text('#hadVFav .hadrow .t')


def search(t, pg):
    pg.goto('about:blank'); pg.goto(t.url('hadith.html')); pg.wait_for_selector('#hadTop .hadday', timeout=20000)
    pg.fill('#hadQ', t.ar('إنما الأعمال بالنيات', 'ameller niyetlere göre')); pg.keyboard.press('Enter')
    pg.wait_for_selector('#hadOut .hadcard-r', timeout=20000); eq(pg.get_attribute('#hadOut .hadcard-r', 'data-id'), NIYYAH, 'أول نتيجة بحث')


@case('يوم النشر ثم الرجوع عنه: التقدم والبطاقات والمفضلة باقية، والصفحات تعمل بلا خطأ وبلا اتصال في كل مرحلة')
def publish_and_back(t):
    new = t.run.a.site; old = before(new)
    pages = ('', 'l1/', 'l1/text.html', 'l1/quiz.html', 'f2/quiz.html', 'map.html#l1', 'map.html#l101', 'cards.html', 'quiz-all.html', 'tasks.html', 'l3/slides.html')
    t.allow(r'ERR_\w+ /media/')   # الفيديو والصوت لا يُحفظان، فطلبهما بلا اتصال يخفق
    t.srv.root = old
    c = t.ctx(sw=True); pg = t.open('', c); pg.wait_for_function('navigator.serviceWorker.controller', timeout=20000)

    # النسخة المنشورة اليوم: الطالب يدرس ويحفظ
    pg.goto(t.url('l1/text.html')); pg.click('.donebtn[data-done="1:text"]')
    pg.goto(t.url('l1/quiz.html'))
    while not pg.is_visible('#qres'): pg.dispatch_event('#qopts .qopt', 'click'); pg.dispatch_event('#qnext', 'click')
    pg.goto(t.url('cards.html')); pg.dispatch_event('#cShow', 'click'); pg.dispatch_event('#cOk', 'click')
    pg.goto(t.url(f'hadith.html#h/{NIYYAH}/all')); pg.wait_for_selector('#hadVRead .hadfav', timeout=20000); pg.click('#hadVRead .hadfav')
    title = favourite(t, pg); search(t, pg); save_all(t, pg)
    visit(t, pg, old, *pages)
    mine = kept(pg); ok(len(mine) >= 4 and mine['wt.progress.v1'].get('1', {}).get('text') and mine['wt.cards.v1'], f'المحفوظ قبل النشر {list(mine)}')

    # صفحة اختبار بقيت مفتوحة في وسطها لحظة النشر
    reader = c.new_page(); reader.goto(t.url('l2/quiz.html')); reader.dispatch_event('#qopts .qopt', 'click'); reader.dispatch_event('#qnext', 'click')

    for name, root in (('بعد النشر', new), ('بعد الرجوع عنه', old), ('بعد نشره من جديد', new)):
        t.srv.root = root
        try:
            arrive(t, pg); visit(t, pg, root, *pages)
            eq(kept(pg), mine, 'ما حفظه الطالب')
            pg.goto(t.url('l1/text.html')); eq(pg.get_attribute('.donebtn[data-done="1:text"]', 'aria-pressed'), 'true', 'علامة «أنهيتُ»')
            eq(favourite(t, pg), title, 'المفضلة'); search(t, pg)
            if not reader.is_closed():
                while not reader.is_visible('#qres'): reader.dispatch_event('#qopts .qopt', 'click'); reader.dispatch_event('#qnext', 'click')
                ok(reader.inner_text('#qscore').strip(), 'نتيجة الاختبار الذي كان مفتوحًا'); reader.close(); mine = kept(pg)
            save_all(t, pg); t.srv.down = True; visit(t, pg, root, *pages); eq(favourite(t, pg), title, 'المفضلة بلا اتصال'); search(t, pg); t.srv.down = False
        except AssertionError as e: raise AssertionError(f'{name}: {e}') from e


@case('بطاقة جديدة نسيها الطالب على هذه النسخة ثم رُجع عنها: النسخة السابقة تعرضها اليوم، وتعود غدًا بعد تذكّرها')
def forgotten_card_after_rollback(t):
    new = t.run.a.site; old = before(new); t.srv.root = new
    pg = t.open('cards.html', now='2026-12-22T10:00:00+03:00')
    pg.evaluate("""() => { const d = JSON.parse(document.querySelector('#cardData').textContent), o = {};
      d.cards.forEach(c => { if (c.id !== 'q1-0') o[c.id] = [5, '2027-12-31']; }); localStorage.setItem('wt.cards.v1', JSON.stringify(o)); }"""); pg.reload()
    press(pg, '#cShow'); press(pg, '#cAgain')
    saved = ls(pg, 'wt.cards.v1'); t.srv.root = old   # متصفح جديد بالمحفوظ نفسه: إعادة التحميل وحدها تأخذ site.js من ذاكرة المتصفح، فتبقى النسخة الجديدة هي التي تعمل
    pg = t.open('cards.html', now='2026-12-22T10:00:00+03:00', store={'wt.cards.v1': saved})
    eq(pg.inner_text('#cProg'), '1 / 1', 'المستحق في النسخة السابقة')
    press(pg, '#cShow'); press(pg, '#cOk')
    eq(ls(pg, 'wt.cards.v1')['q1-0'], [1, '2026-12-23'], 'الموعد بعد تذكّرها')


if __name__ == '__main__': main(__file__)
