# -*- coding: utf-8 -*-
"""الصوت والفيديو: الملفات موجودة أو مكانها «قريبًا»، والتشغيل والتقديم والسرعة، وانقطاع الاتصال ثم عودته، وقراءة الدرس بصوت الهاتف
(بصوت مصطنع: الاختبار يرى ما طُلب من الهاتف أن يقرأه ولا يسمعه)، والمقاطع الزخرفية."""
import urllib.error, urllib.request
from lib import case, eq, main, ok, until

AUDIO = "document.querySelector('.listen audio')"
STATE = f"() => {{ const a = {AUDIO}; return {{ ready: a.readyState, err: a.error && a.error.code, t: a.currentTime, paused: a.paused, rate: a.playbackRate, dur: a.duration }}; }}"


def exists(url):
    try: return urllib.request.urlopen(urllib.request.Request(url, method='HEAD')).status == 200
    except urllib.error.HTTPError: return False


def teaser_page(t):
    """الرئيسية وقد وصل القارئ إلى المقطع التعريفي في أسفلها: لا يُطلب من ملفه (15 م.ب) شيء قبل ذلك."""
    pg, got = t.ctx().new_page(), []          # ما تطلبه هذه الصفحة، لا ما يصل إلى الخادم: قد يصله طلب متأخر من صفحة الاختبار السابق
    pg.on('request', lambda r: got.append(r.url) if 'teaser.mp4' in r.url else None)
    pg.goto(t.url('')); pg.wait_for_timeout(400)
    eq(got, [], 'لا يُطلب المقطع قبل الوصول إليه'); pg.locator('.player').scroll_into_view_if_needed(); return pg


def tap_play(pg):
    """زر التشغيل في مشغّل المتصفح نفسه: في أقصى يسار الشريط."""
    pg.evaluate("document.querySelector('.listen').scrollIntoView({ block: 'center' })")
    b = pg.locator('.listen audio').bounding_box(); pg.touchscreen.tap(b['x'] + 28, b['y'] + b['height'] / 2)


@case('كل درس: فيديو موجود أو مكانه «قريبًا»، والتسجيل الصوتي في اللغتين أو لا في واحدة، وكل ملف مذكور موجود', langs=None)
def sources(t):
    c, bad = t.ctx(), []
    pg = c.new_page()
    for l in t.lessons():
        sound = {}
        for lang in ('ar', 'tr'):
            pg.goto(t.url(l + '/', lang))
            r = pg.evaluate("""() => { const s = document.querySelector('.hxvid'), v = s && s.querySelector('video source'); return { soon: !!s && s.querySelectorAll('.vsoon').length === 1 && s.querySelector('.vsoon b').textContent.trim().length > 3, video: v && v.src }; }""")
            if r['video'] and not exists(r['video']) or not r['video'] and not r['soon']: bad.append(f'{lang}/{l}: الفيديو {r}')
            pg.goto(t.url(l + '/text.html', lang))
            files = pg.eval_on_selector_all('audio[src], video[src], source[src], video[poster]', 'l => l.map(e => e.src || e.poster)')
            bad += [f'{lang}/{l}: {f} غير موجود' for f in files if not exists(f)]
            sound[lang] = pg.locator('.listen').count(), len(files)
        if sound['ar'] != sound['tr']: bad.append(f'{l}: الاستماع مختلف بين اللغتين {sound}')
    eq(bad, [], 'الصوت والفيديو')


@case('فيديو التعريف في الرئيسية: صورته ومدته تظهران بلا تشغيل، ثم يعمل ويُقدَّم')
def teaser(t):
    pg = teaser_page(t)
    V = "document.querySelector('.player video')"
    until(lambda: pg.evaluate(V + '.readyState >= 1'), 'مدة الفيديو')
    ok(pg.evaluate(f'{V}.duration > 30 && {V}.videoWidth > 600 && {V}.controls && {V}.paused'), 'لا يعمل وحده، وله أزرار')
    ok(exists(pg.evaluate(V + '.poster')), 'صورة الفيديو'); ok(not pg.locator('.player .soon').count(), 'لا «قريبًا» فوق فيديو موجود')
    pg.locator('.player video').tap()
    pg.evaluate(V + '.play()'); until(lambda: pg.evaluate(V + '.currentTime > .3'), 'التشغيل')
    pg.evaluate(V + '.currentTime = 40'); until(lambda: pg.evaluate(f'{V}.currentTime > 40 && {V}.readyState >= 2'), 'التقديم')
    ok(t.srv.hits(r'teaser\.mp4'), 'من الخادم المحلي')


@case('المقطع التعريفي قبل الوصول إليه: لا يُطلب من ملفه شيء، ولو قرأ الموقع حاله في أول لحظة من عمره (المتصفح يسميها «لا مصدر»)')
def teaser_first_instant(t):
    c = t.ctx()      # networkState في أول لحظة 3 لكل فيديو، سليمًا كان أو لا؛ والمتصفح يتجاوزها بسرعة، فتُثبَّت هنا حتى تكتمل الصفحة
    c.add_init_script('''{ const p = HTMLMediaElement.prototype, g = Object.getOwnPropertyDescriptor(p, 'networkState').get;
      Object.defineProperty(p, 'networkState', { get() { return document.readyState === 'complete' ? g.call(this) : 3; } }); }''')
    pg, got = c.new_page(), []; pg.on('request', lambda r: got.append(f'{r.method} {r.url}') if 'teaser.mp4' in r.url else None)
    pg.goto(t.url('')); pg.wait_for_timeout(400); eq(got, [], 'ما طُلب من ملف المقطع')


@case('فيديو لم يُرفع بعد: يظهر «قريبًا» بلغة الصفحة بدل مشغّل معطوب')
def teaser_missing(t):
    t.allow('404 /media/teaser')
    t.srv.rule(r'teaser\.mp4$', status=404)
    pg = teaser_page(t)
    pg.wait_for_selector('.player .soon', state='attached')
    eq(pg.inner_text('.player .soon').strip(), pg.get_attribute('.player', 'data-soon'), 'النص')
    ok(not pg.is_visible('.player video'), 'المشغّل مخفي')


@case('انقطع الاتصال عند تحميل الفيديو: لا يقال «قريبًا» لفيديو موجود، ويعود وحده إذا عاد الاتصال')
def teaser_connection(t):
    t.allow('ERR_')
    t.srv.rule(r'teaser\.mp4$', cut=1)
    pg = teaser_page(t)
    V = "document.querySelector('.player video')"
    until(lambda: pg.evaluate(V + '.networkState === 3'), 'فشل التحميل')
    ok(not pg.locator('.player .soon').count() and pg.locator('.player video').is_visible(), 'المشغّل يبقى')
    pg2 = teaser_page(t); until(lambda: pg2.evaluate(V + '.networkState === 3'), 'فشل التحميل في الصفحة الثانية')
    t.srv.rules.clear(); pg.evaluate("dispatchEvent(new Event('online'))")
    until(lambda: pg.evaluate(V + '.readyState >= 1'), 'العودة بعد الاتصال')
    b = pg2.locator('.player video').bounding_box()
    pg2.touchscreen.tap(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2)
    until(lambda: pg2.evaluate(V + '.readyState >= 1'), 'العودة إذا ضغط الطالب على الفيديو')


@case('الدرس المسموع: لا يُحمَّل قبل أن يطلبه الطالب، ثم يعمل ويُقدَّم إلى أي موضع، والسرعة المختارة تبقى')
def lesson_audio(t):
    pg = t.open('l1/text.html')
    eq(t.srv.hits(r'\.mp3$'), [], 'لا تحميل قبل الطلب')
    pg.click('.listen .sp button[data-r="1.5"]')
    tap_play(pg)
    s = until(lambda: (lambda s: s['t'] > .5 and s)(pg.evaluate(STATE)), 'التشغيل')
    eq(s['rate'], 1.5, 'السرعة المختارة قبل التشغيل'); ok(1200 < s['dur'] < 1800, f'المدة {s["dur"]}')
    eq(pg.eval_on_selector_all('.listen .sp button', 'l => l.map(b => b.getAttribute("aria-pressed"))'), ['false', 'false', 'false', 'true'], 'الزر المختار')
    pg.evaluate(AUDIO + '.currentTime = 1000')
    until(lambda: 1000 < pg.evaluate(STATE)['t'] < 1100, 'التقديم إلى موضع بعيد')
    pg.click('.listen .sp button[data-r="0.75"]'); eq(pg.evaluate(STATE)['rate'], .75, 'تغيير السرعة أثناء الاستماع')
    tap_play(pg); until(lambda: pg.evaluate(STATE)['paused'], 'الإيقاف')


@case('ضغط الطالب «تشغيل» والاتصال مقطوع: إذا عاد الاتصال عمل الزر من غير إعادة فتح الصفحة، وبالسرعة نفسها')
def audio_offline_start(t):
    t.allow('ERR_')
    t.srv.rule(r'\.mp3$', cut=1)
    pg = t.open('l1/text.html')
    pg.click('.listen .sp button[data-r="1.25"]')
    pg.evaluate(f"{AUDIO}.addEventListener('error', () => {{ window.__failed = (window.__failed || 0) + 1; }})")
    tap_play(pg); until(lambda: pg.evaluate('window.__failed === 1'), 'فشل التشغيل بلا اتصال')
    n = len(t.srv.hits(r'\.mp3$')); pg.wait_for_timeout(700)
    ok(len(t.srv.hits(r'\.mp3$')) <= n + 1, 'لا يكرّر المحاولة وحده بلا نهاية')
    t.srv.rules.clear()
    tap_play(pg)
    s = until(lambda: (lambda s: s['t'] > .3 and s)(pg.evaluate(STATE)), 'التشغيل بعد عودة الاتصال', timeout=5)
    eq(s['rate'], 1.25, 'السرعة')


@case('انقطع الاتصال في وسط الدرس المسموع: يكمل من موضعه إذا عاد')
def audio_drop(t):
    t.allow('ERR_')
    pg = t.open('l1/text.html'); tap_play(pg)
    until(lambda: pg.evaluate(STATE)['t'] > .3, 'التشغيل')
    t.srv.down = True
    pg.evaluate(AUDIO + '.currentTime = 1200'); pg.wait_for_timeout(1200)
    ok(pg.evaluate(STATE)['t'] < 1201, 'ينتظر')
    t.srv.down = False
    until(lambda: pg.evaluate(STATE)['t'] > 1200.5, 'المتابعة من الموضع نفسه', timeout=20)


VOICE = """(() => { const said = window.__said = []; let now = null; const later = window.setTimeout;
  window.setTimeout = (f, ms, ...a) => later(f, window.__auto && (ms === 250 || ms === 900) ? 0 : ms, ...a);
  window.SpeechSynthesisUtterance = class { constructor(t) { this.text = t; this.rate = 1; this.volume = 1; } };
  window.__end = () => { const u = now; now = null; if (u && u.onend) u.onend(); };
  Object.defineProperty(window, 'speechSynthesis', { value: { getVoices: () => window.__voices.map(lang => ({ lang, localService: true })), addEventListener() {}, cancel() { now = null; },
    speak(u) { if (!u.volume) return; now = u; said.push([u.text, u.rate, u.lang]); if (window.__auto) later(window.__end); } } }); })()"""


@case('قراءة الدرس بصوت الهاتف: يقرأ الدرس كله بالترتيب وبلغة الصفحة، ولا يقرأ آية أبدًا، ثم يرجع الزر إلى «تشغيل»')
def phone_voice(t):
    c = t.ctx(); c.add_init_script("window.__voices = ['tr-TR', 'ar-SA', 'en-US']; window.__auto = true;" + VOICE)
    pg = t.open('l2/text.html', c)
    pg.click('.spk .pp'); pg.wait_for_function("window.__said.length > 40 && document.querySelector('.spk .pp').getAttribute('aria-pressed') === 'false'")
    r = pg.evaluate("""() => { const flat = s => s.replace(/\\s+/g, ' ').trim(), said = window.__said, all = said.map(x => x[0]).join(' ');
      const verses = [...document.querySelectorAll('article.prose .ayah')].map(e => flat(e.textContent)).filter(v => v.length > 8);
      const heads = [...document.querySelectorAll('article.prose h2:not(.spk h2)')].map(h => flat(h.textContent).slice(0, 25)), at = heads.map(h => said.findIndex(x => x[0].startsWith(h)));
      return { read: verses.filter(v => all.includes(v)), verses: verses.length, langs: [...new Set(said.map(x => x[2]))], heads: at.length, order: at.every((x, i) => x >= 0 && (!i || x > at[i - 1])), on: document.querySelectorAll('.spk-on').length }; }""")
    ok(r['verses'] > 3 and r['heads'] > 3, f'في الدرس آيات وعناوين {r}')
    eq((r['read'], r['langs'], r['order'], r['on']), ([], [t.ar('ar-SA', 'tr-TR')], True, 0), 'آيات قُرئت، ولغة الصوت، وترتيب العناوين، والتظليل بعد النهاية')


@case('قراءة الهاتف: الإيقاف ثم المتابعة من الفقرة نفسها، والضغط على فقرة يبدأ منها، والسرعة')
def phone_voice_controls(t):
    c = t.ctx(); c.add_init_script("window.__voices = ['tr-TR', 'ar-SA'];" + VOICE)
    pg = t.open('l2/text.html', c)
    label = pg.inner_text('.spk .pp .lb')
    n = lambda: pg.evaluate('window.__said.length')
    def nxt(): k = n(); pg.evaluate('window.__end()'); until(lambda: n() > k, 'الجملة التالية')
    pg.click('.spk .pp'); until(n, 'أول جملة')
    ok(pg.inner_text('.spk .pp .lb') != label and pg.locator('.spk-on').count() == 1, 'الزر صار «إيقاف» والفقرة مظللة')
    for _ in range(3): nxt()
    at = pg.locator('.spk-on').inner_text()
    ok(pg.is_visible('.spk-fab'), 'زر الإيقاف العائم'); pg.click('.spk-fab'); eq(pg.inner_text('.spk .pp .lb'), label, 'الإيقاف')
    k = n(); pg.click('.spk .pp'); until(lambda: n() > k, 'المتابعة'); eq(pg.locator('.spk-on').inner_text(), at, 'المتابعة من الفقرة نفسها')
    pg.click('.spk .sp button[data-r="1.5"]'); until(lambda: pg.evaluate('window.__said.at(-1)[1] === 1.5'), 'السرعة أثناء القراءة')
    h = pg.locator('article.prose h2').nth(3); h.scroll_into_view_if_needed(); h.tap()
    until(lambda: pg.locator('.spk-on').inner_text() == h.inner_text(), 'القراءة من الفقرة التي ضغطها')


@case('هاتف بلا صوت لهذه اللغة، ومتصفح لا يقرأ: رسالة واضحة بدل زر لا يعمل')
def phone_voice_missing(t):
    c = t.ctx(); c.add_init_script("window.__voices = ['en-US'];" + VOICE)
    pg = t.open('l2/text.html', c); pg.click('.spk .pp')
    eq(pg.inner_text('.spk .msg'), pg.get_attribute('.spk', 'data-novoice'), 'لا صوت لهذه اللغة')
    c = t.ctx(); c.add_init_script("delete window.speechSynthesis; delete Window.prototype.speechSynthesis; Object.defineProperty(window, 'speechSynthesis', { value: undefined });")
    pg = t.open('l2/text.html', c)
    eq(pg.inner_text('.spk .msg'), pg.get_attribute('.spk', 'data-unsup'), 'متصفح لا يقرأ'); ok(pg.is_disabled('.spk .pp'), 'الزر معطّل')


@case('المقاطع الزخرفية: صامتة ومخفية عن قارئ الشاشة، ولا تُحمَّل لمن طلب تقليل الحركة')
def motion(t):
    pg = t.open('', motion=True)
    pg.wait_for_selector('.hxhero video.mo-shadow', state='attached')
    ok(pg.evaluate("(v => v.muted && v.loop && !v.controls && v.tabIndex === -1 && v.getAttribute('aria-hidden') === 'true')(document.querySelector('.mo-shadow'))"), 'صامت ومخفي عن القارئ')
    pg = t.open('l1/', motion=True)
    pg.click('.donebtn[data-done="1:lesson"]'); pg.evaluate('scrollTo(0, 0)')   # الضوء على غلاف الدرس في أعلى الصفحة
    until(lambda: t.srv.hits('done-light'), 'ضوء الإنجاز عند إتمام الدرس')
    t.srv.log.clear()
    for path in ('', 'l1/'): t.open(path)
    eq(t.srv.hits('/motion/'), [], 'مع تقليل الحركة')


if __name__ == '__main__': main(__file__)
