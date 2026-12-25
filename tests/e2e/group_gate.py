# -*- coding: utf-8 -*-
"""باب الدخول برقم الطالب: رقم خاطئ، ورقم صحيح، ورقم استُعمل على جهاز آخر، وانقطاع الاتصال، واللغتان، ومن دخل لا يراه ثانية.
الأرقام والأسماء مصنوعة، وخدمة الدخول هنا خادم الاختبار نفسه: الصفحات تُنشر وفيها عنوانه بدل عنوان الخدمة الحقيقية."""
import json, os, re
from lib import Skip, case, eq, ls, main, ok, until

CODE, NAME = '24681357', {'ar': 'طالب تجريبي', 'tr': 'Deneme Öğrencisi'}
# ما تحفظه الخدمة لكل رقم: معرّفه، والاسم مشفَّرًا بمفتاح لا يُعرف إلا من الرقم (كما في src/tools/welcome_keys.py)
SEAL = """async ([code, salt, iter, name]) => { const e = new TextEncoder(), k = await crypto.subtle.importKey('raw', e.encode(code), 'PBKDF2', false, ['deriveBits']);
  const b = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: e.encode(salt + ':v2'), iterations: iter }, k, 512), iv = new Uint8Array(12).fill(7);
  const key = await crypto.subtle.importKey('raw', b.slice(0, 32), 'AES-GCM', false, ['encrypt']), ct = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, e.encode(JSON.stringify(name)));
  const s = x => btoa(String.fromCharCode(...new Uint8Array(x))); return { kid: [...new Uint8Array(b.slice(32, 48))].map(x => x.toString(16).padStart(2, '0')).join(''), iv: s(iv), ct: s(ct) }; }"""


def door(t, *pages):
    """ينشر الصفحات وفيها خدمة دخول مصنوعة تعرف رقمًا واحدًا، يعمل على أول جهاز يستعمله."""
    page = open(os.path.join(t.srv.root, 'index.html'), encoding='utf-8').read()
    if '<!--gate-->' not in page: raise Skip('باب الدخول مغلق في gate.json')
    api, salt, it = (re.search(r, page).group(1) for r in (r'var A="(https://[^"]+)"', r'WS="(\w+)"', r'IT=(\d+)'))
    t.publish({f: (lambda s: s.replace(api, t.base + 'sb')) for p in pages for f in (p, 'tr/' + p)})
    seal = t.open('privacy.html').evaluate(SEAL, [CODE, salt, int(it), NAME]); t.first = None
    def claim(sent):
        q = json.loads(sent)
        if q['p_kid'] != seal['kid']: return '{"ok": false}'
        if t.first not in (None, q['p_dev']): return '{"ok": false, "used": true}'
        t.first = q['p_dev']; return json.dumps({'ok': True, 'iv': seal['iv'], 'ct': seal['ct']})
    t.srv.rule('^/sb/', reply=claim); t.allow(r'404 /(tr/)?media/w/')   # تحية صوتية وصورة: لبعض الطلاب فقط


def enter(pg, code):
    pg.fill('#gate input', code); pg.click('#gate form button')


def asked(t): return len(t.srv.hits('^/sb/'))
def words(pg, k): return json.loads(re.search(r'TT=(\{.*?\}\}),PL=', pg.content()).group(1))[pg.get_attribute('#gate', 'lang')][k]


@case('من لم يدخل لا يرى من أي صفحة شيئًا إلا الباب، بلغة الصفحة؛ وصفحة الخصوصية وصفحة الخطأ مفتوحتان')
def closed(t):
    t.allow('404 /'); c = t.ctx(gate=False); pg = c.new_page()
    for p in ('', 'l1/', 'l1/text.html', 'l1/quiz.html', 'l1/slides.html', 'map.html', 'cards.html', 'tasks.html', 'hadith.html', 'fiqh-muyassar.html'):
        pg.goto(t.url(p)); pg.wait_for_selector('#gate h1')
        seen = pg.evaluate("[...document.body.querySelectorAll('*')].filter(e => !e.closest('#gate') && e.getClientRects().length).map(e => e.tagName + '.' + e.className)")
        eq(seen, [], f'ظاهر خلف الباب في {p}'); eq((pg.get_attribute('#gate', 'lang'), pg.get_attribute('#gate', 'dir')), (t.lang, t.ar('rtl', 'ltr')), p)
    for p in ('privacy.html', 'no-such-page.html'):
        pg.goto(t.url(p)); ok(pg.is_visible('h1') and not pg.locator('#gate').count(), f'{p} مفتوحة')


@case('رقم خاطئ أو ناقص: رسالة، والباب يبقى، والناقص لا يُرسل إلى الخدمة')
def wrong(t):
    door(t, 'index.html'); pg = t.open('', gate=False)
    for code in ('', '1234', '123456789', 'abc'):
        enter(pg, code); eq(pg.inner_text('.gerr'), words(pg, 'e'), f'رقم «{code}»')
    eq(asked(t), 0, 'طلبات للخدمة'); enter(pg, '11112222'); until(lambda: pg.inner_text('.gerr') == words(pg, 'e'), 'رسالة الرقم الخاطئ', timeout=15)
    ok(pg.is_enabled('#gate form button') and asked(t) == 1 and pg.evaluate("document.documentElement.classList.contains('gated')"), 'الباب باقٍ والزر يعمل'); eq(ls(pg, 'tvh_w'), None, 'لم يُحفظ دخول')


@case('الرقم الصحيح (بأرقام عربية أيضًا): تحية باسم الطالب، ثم الصفحة نفسها، ولا يُسأل بعدها في أي صفحة ولا بأي لغة')
def right(t):
    door(t, 'l1/text.html'); pg = t.open('l1/text.html', gate=False)
    enter(pg, t.ar('٢٤٦٨ ١٣٥٧', '2468-1357')); pg.wait_for_selector('.ghello:not([hidden]) .ggo', timeout=15000)
    ok(NAME[t.lang] in ' '.join(pg.inner_text('.gt').split()), pg.inner_text('.gt')); pg.click('.ggo'); until(lambda: not pg.locator('#gate').count(), 'فتح الباب'); ok(pg.is_visible('.prose h2'), 'الدرس')
    n = asked(t)
    for p, lang in (('l1/text.html', None), ('', None), ('map.html', None), ('l1/quiz.html', t.ar('tr', 'ar'))):
        pg.goto(t.url(p, lang)); ok(not pg.locator('#gate').count() and pg.evaluate("!document.documentElement.classList.contains('gated')"), f'سُئل من جديد في {p} ({lang})')
    eq(asked(t), n, 'لا تُسأل الخدمة من جديد')


@case('رقم استُعمل على جهاز آخر: رسالة تخصّه، ويعمل على جهازه الأول ولو أُغلقت الصفحة قبل أن تُفتح')
def used(t):
    door(t, 'index.html'); a = t.ctx(gate=False); pg = t.open('', a)
    enter(pg, CODE); pg.wait_for_selector('.ghello:not([hidden])', timeout=15000); pg.evaluate("localStorage.removeItem('tvh_w')")   # كأن الدخول لم يُحفظ
    pg.reload(); enter(pg, CODE); pg.wait_for_selector('.ghello:not([hidden])', timeout=15000)
    other = t.open('', gate=False); enter(other, CODE); until(lambda: other.inner_text('.gerr') == words(other, 'u'), 'رسالة «استُعمل من قبل»', timeout=15)


@case('لا اتصال أو الخدمة معطلة عند الباب: رسالة عن الاتصال، ثم يدخل بالرقم نفسه حين يعود')
def offline(t):
    t.allow('ERR_', '500 /sb'); door(t, 'index.html'); pg = t.open('', gate=False)
    for bad in ({'cut': 1}, {'status': 500}):
        t.srv.rule('^/sb/', **bad); enter(pg, CODE); until(lambda: pg.inner_text('.gerr') == words(pg, 'n') and pg.is_enabled('#gate form button'), f'رسالة الاتصال {bad}', timeout=15)
        t.srv.rules.pop(0); pg.click('.glang'); pg.click('.glang'); eq(pg.inner_text('.gerr'), '', 'الرسالة بعد تبديل اللغة')
    enter(pg, CODE); pg.wait_for_selector('.ghello:not([hidden])', timeout=15000)


@case('لوحة المفاتيح عند الباب للباب وحده: زر المسح يمسح رقمًا، وEnter يُدخل الطالب، والصفحة بعدها تعمل')
def keyboard(t):
    pages = ('map.html', 'l1/slides.html', 'cards.html', 'l1/quiz.html'); door(t, *pages)
    for p in pages:
        t.first = None; pg = t.open(p, gate=False); pg.click('#gate input'); pg.keyboard.type(CODE + '9'); pg.keyboard.press('Backspace')
        eq(pg.input_value('#gate input'), CODE, f'الخانة بعد زر المسح في {p}'); pg.keyboard.press('Enter'); pg.wait_for_selector('.ghello:not([hidden]) .ggo', timeout=15000); pg.click('.ggo')
        until(lambda: not pg.locator('#gate').count(), f'فتح الباب في {p}'); pg.wait_for_timeout(300); ok('NaN' not in pg.evaluate('document.body.innerHTML'), f'موضع الصفحة ضاع في {p}')
        if p == 'map.html': pg.click('#start'); until(lambda: pg.locator('.node.show, .node.on, .node').first.is_visible(), 'الخريطة بعد «ابدأ»')


@case('زر اللغة عند الباب يقلب النص والاتجاه، ومن دخل بعده فُتحت له الصفحة نفسها بتلك اللغة')
def language(t):
    door(t, 'l1/quiz.html'); pg = t.open('l1/quiz.html', gate=False); was = pg.inner_text('#gate h1')
    pg.click('.glang'); o = t.ar('tr', 'ar'); eq((pg.get_attribute('#gate', 'lang'), pg.get_attribute('#gate', 'dir')), (o, 'ltr' if o == 'tr' else 'rtl'), 'بعد الزر'); ok(pg.inner_text('#gate h1') != was, 'النص')
    enter(pg, CODE); pg.wait_for_selector('.ggo:visible', timeout=15000); ok(NAME[o] in ' '.join(pg.inner_text('.gt').split()), 'التحية بتلك اللغة'); pg.click('.ggo')
    pg.wait_for_url(t.url('l1/quiz.html', o)); ok(pg.is_visible('#qtext') and not pg.locator('#gate').count(), 'الاختبار بتلك اللغة')


@case('رابط فيه الرقم: يُكتب في خانته ويُزال من العنوان، ولا يدخل الطالب حتى يضغط')
def link(t):
    door(t, 'index.html'); pg = t.open(f'?c={CODE}', gate=False)
    eq((pg.input_value('#gate input'), pg.url), (CODE, t.url('')), 'الخانة والعنوان'); eq(asked(t), 0, 'قبل الضغط')
    pg.click('#gate form button'); pg.wait_for_selector('.ghello:not([hidden])', timeout=15000)


@case('خروج الجميع (رفع gen في gate.json): من دخل قبله يُسأل من جديد، وتقدّمه باقٍ')
def generation(t):
    pg = t.open('', gate=False, store={'tvh_w': {'k': 'test', 'g': 99}, 'wt.progress.v1': {'1': {'text': 1}}}); pg.wait_for_selector('#gate h1')
    eq((ls(pg, 'tvh_w'), ls(pg, 'wt.progress.v1')), (None, {'1': {'text': 1}}), 'الدخول والتقدم')


if __name__ == '__main__': main(__file__)
