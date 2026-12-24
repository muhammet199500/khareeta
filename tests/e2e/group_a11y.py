# -*- coding: utf-8 -*-
"""الوصولية: من يسمع الصفحة بقارئ الشاشة، ومن يتنقل بلوحة المفاتيح، ومن يكبّر الخط، ومن يوقف الحركة.
كل نوع من الصفحات، بالعربية والتركية، نهارًا وليلًا. القياس من الصفحة نفسها بلا أداة خارجية، ولا يغني عن تجربة قارئ شاشة حقيقي."""
import re
from lib import case, eq, ls, main, ok, tab_to, until

PAGES = ('', 'la-ilaha.html', 'fiqh-muyassar.html', 'l1/', 'l2/', 'l1/text.html', 'l1/quiz.html', 'l1/qa.html', 'l1/summary.html', 'l1/slides.html', 'map.html#l1',
         'cards.html', 'quiz-all.html', 'tasks.html', 'hadith.html', 'hadith.html#h/4560/all', 'privacy.html', 'credits.html')
AUDIT = r"""PALE => {
  const out = { lang: document.documentElement.lang, dir: document.documentElement.dir, names: [], inName: [], alt: [], dialogs: [], heads: [], h1: 0, main: 0, low: [], pale: [], small: [] };
  const seen = e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden' && !e.closest('#gate');
  const say = e => (e.closest('[id]') ? '#' + e.closest('[id]').id + ' ' : '') + e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : '') + ' «' + (e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 32) + '»';
  const text = e => [...e.childNodes].map(n => n.nodeType === 3 ? n.data : n.nodeType !== 1 || n.getAttribute('aria-hidden') === 'true' || !n.getClientRects().length ? '' : ' ' + (n.tagName === 'IMG' ? n.alt : n.getAttribute('aria-label') || text(n)) + ' ').join('');
  const by = e => (e.getAttribute('aria-labelledby') || '').split(/\s+/).map(i => (document.getElementById(i) || {}).textContent || '').join(' ').trim();
  const own = e => by(e) || e.getAttribute('aria-label') || '';
  const flat = s => s.toLocaleLowerCase('tr').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  for (const e of document.querySelectorAll('a[href], button, input, select, textarea, summary, [role=button], [role=tab], [tabindex="0"]')) {
    if (!seen(e) || e.type === 'hidden' || e.tabIndex < 0 && e.closest('[aria-hidden=true]')) continue;
    const field = /^(INPUT|SELECT|TEXTAREA)$/.test(e.tagName), name = own(e) || (field ? [...(e.labels || [])].map(text).join(' ') : text(e)) || e.title;
    if (!/[\p{L}\p{N}]/u.test(name) || /breadcrumb/i.test(name)) out.names.push(say(e));
    const t = flat(text(e)); if (own(e) && !field && /\p{L}{2}/u.test(t) && !flat(own(e)).includes(t)) out.inName.push(say(e) + ' ← ' + own(e));
    const r = e.getBoundingClientRect(), inline = getComputedStyle(e).display === 'inline' && e.closest('p, li, dd, td');   // رابط داخل نص مستثنى في المعيار
    if (!inline && !e.closest('#world') && r.width > 1 && (r.width < 24 || r.height < 24)) out.small.push(say(e) + ` ${Math.round(r.width)}×${Math.round(r.height)}`);
  }
  document.querySelectorAll('nav[aria-label]').forEach(e => { if (/breadcrumb/i.test(e.getAttribute('aria-label'))) out.names.push('nav ' + e.getAttribute('aria-label')); });
  document.querySelectorAll('img').forEach(e => { if (!e.hasAttribute('alt')) out.alt.push(e.src.slice(-60)); });
  document.querySelectorAll('dialog, [role=dialog], [role=alertdialog]').forEach(e => { const id = e.getAttribute('aria-labelledby'); if (!e.closest('#gate') && !own(e) && !(id && !e.open && document.getElementById(id))) out.dialogs.push(say(e)); });
  const hs = [...document.querySelectorAll('h1, h2, h3, h4, h5, h6')].filter(e => !e.closest('#gate') && e.getClientRects().length); let last = 0;
  for (const h of hs) { const l = +h.tagName[1]; if (last && l > last + 1) out.heads.push(`h${last} ثم ` + say(h)); last = l; }
  out.h1 = hs.filter(h => h.tagName === 'H1').length;
  out.main = document.querySelectorAll('main, [role=main]').length;
  /* تباين النص مع خلفيته: لون فوق لون فقط، وما فوق صورة أو تدرّج لا يُقاس هنا */
  const rgb = s => { const m = s.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m.length > 3 ? m[3] : 1]; };
  const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const lum = c => { const f = v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const done = new Set(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const e = walk.currentNode.parentElement; if (done.has(e) || !/[\p{L}\p{N}]/u.test(walk.currentNode.data) || !seen(e) || e.closest('[aria-hidden=true], :disabled, svg, script, style')) continue; done.add(e);
    const layers = []; let bg = null, alpha = 1;
    for (let p = e; p; p = p.parentElement) {
      const s = getComputedStyle(p); if (s.backgroundImage !== 'none' || (p.tagName === 'FIGURE' || p.querySelector(':scope > img, :scope > canvas, :scope > video')) && getComputedStyle(e).position !== 'static') { bg = 0; break; }
      const c = rgb(s.backgroundColor); if (!bg && c[3] > 0) { layers.push(c); if (c[3] === 1) bg = c; } alpha *= +s.opacity;
      if (!bg && /absolute|fixed/.test(s.position) && p !== e.closest('.ov, dialog')) { bg = 0; break; }   // طبقة شفافة فوق غيرها: لا تُعرف خلفيتها من هنا
    }
    if (bg === 0) continue; bg = bg || rgb(getComputedStyle(document.documentElement).backgroundColor); if (!bg[3]) bg = [255, 255, 255, 1];
    let back = bg; for (const l of layers.reverse()) back = over(l, back);
    const s = getComputedStyle(e), c = rgb(s.color); c[3] *= alpha; const a = lum(over(c, back)), b = lum(back), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    const px = parseFloat(s.fontSize), need = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5;
    if (ratio < need - .05) { const k = PALE.find(x => e.matches(x)); out[k ? 'pale' : 'low'].push(k ? [k, +ratio.toFixed(2)] : say(e) + ` ${ratio.toFixed(2)} من ${need} (${px}px)`); }
  }
  return out; }"""

# نصوص باهتة عن قصد في التصميم المعتمد (ما لم يُنشر بعد، وأسطر ثانوية)، وأدنى تباين لها اليوم. تغييرها مرئي، فهو قرار صاحب المشروع؛
# والاختبار يمنع أن تزيد أو تنقص. الأرقام والاقتراح في تقرير الجودة.
PALE = {
    '.cats button span': 4.02,                 # عدد السلاسل بجانب كل قسم
    '.hxsj li.soon b': 2.03,                   # رقم الدرس القادم في مسار السلسلة
    '.hxsecs .t': 4.02, '.hxsecs .m': 2.48, '.hxsecs .k': 2.94,          # أبواب السلسلة التي لم تُفتح
    '.lrow:not(.live) .soonth b': 2.85, '.lrow:not(.live) .no': 4.11, '.lrow:not(.live) .pill': 2.85,   # بطاقة الدرس القادم
    '.tool.soonv b': 3.91, '.tool.soonv small': 2.39,                 # أداة لم تُنشر بعد (فيديو الدرس)
    '.hxj li b': 4.44, '.hxtx .eb': 4.44,         # الذهبي على الخلفية الفاتحة
    '.hadcredit': 3.77,                        # سطر مصدر الموسوعة
    '.ov .eb': 2.91,                           # السطر الأول في مقدمة الخريطة ليلًا
}
SEEN = {}


def settle(pg):
    """تنتهي حركة الظهور قبل القياس، ويُغلق تنبيه الأسبوع كما يغلقه الطالب."""
    pg.evaluate("document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    pg.evaluate("Promise.all([document.fonts.ready, ...document.getAnimations().filter(a => a.effect.getTiming().iterations !== Infinity).map(a => a.finished.catch(() => 0))]).then(() => 0)")


def ready(t, pg, p):
    pg.goto('about:blank'); pg.goto(t.url(p)); pg.wait_for_function("document.readyState === 'complete' && !document.querySelector('[aria-busy=true]')")
    if '#h/' in p: pg.wait_for_selector('#hadVRead h3')
    if p == 'hadith.html': pg.wait_for_selector('a.hadday')
    if p == 'tasks.html': pg.wait_for_selector('.daytabs, #taskEmpty:not([hidden])')
    settle(pg)


def audit(t, w, dark=False):
    """قياس كل نوع من الصفحات على هاتف صغير (360) أو حاسوب (1366)، مرة واحدة لكل لغة وعرض ووضع."""
    k = (t.lang, w, dark)
    if k not in SEEN:
        pg, out = t.ctx(w, 640 if w < 700 else 800, dark=dark).new_page(), []
        for p in PAGES: ready(t, pg, p); out.append((p or 'الرئيسية', pg.evaluate(AUDIT, list(PALE))))
        SEEN[k] = out
    return SEEN[k]


@case('لكل زر ورابط وخانة وصورة ونافذة اسم يُقرأ بلغة الصفحة، وفيه النص الظاهر، على الهاتف والحاسوب')
def names(t):
    bad = []
    for w in (360, 1366):
        for p, a in audit(t, w):
            bad += [f'{p} ({w}): {k} {x}' for k in ('names', 'inName', 'alt', 'dialogs') for x in dict.fromkeys(a[k])]
            if (a['lang'], a['dir']) != (t.lang, t.ar('rtl', 'ltr')): bad.append(f'{p}: لغة الصفحة أو اتجاهها')
    eq(bad, [], 'بلا اسم صالح')


@case('كل صفحة لها عنوان رئيس واحد يُقرأ ومنطقة محتوى واحدة، والعناوين متدرجة')
def structure(t):
    bad = []
    for w in (360, 1366):
        for p, a in audit(t, w):
            if a['h1'] != 1 and 'slides' not in p and 'map' not in p: bad.append(f'{p} ({w}): العناوين الرئيسة {a["h1"]}')
            if a['main'] != 1: bad.append(f'{p} ({w}): main {a["main"]}')
            if p not in ('l1/text.html', 'tasks.html') and '#h/' not in p: bad += [f'{p} ({w}): {x}' for x in a['heads']]   # نص الدرس والواجب كما كتبهما صاحبهما؛ وقراءة الحديث في التقرير
    eq(bad, [], 'خلل في بنية الصفحة')


@case('النص يُقرأ على خلفيته نهارًا وليلًا (4.5 للصغير و3 للكبير)، والباهت عن قصد لا يزيد ولا ينقص')
def contrast(t):
    bad, least = [], {}
    for w in (360, 1366):
        for dark in (False, True):
            for p, a in audit(t, w, dark):
                bad += [f'{p} ({w}{" ليلًا" if dark else ""}): {x}' for x in a['low']]
                for k, r in a['pale']: least[k] = min(r, least.get(k, 99))
    bad += [f'{k}: كان {PALE[k]} وصار {r}' for k, r in least.items() if r < PALE[k] - .05]
    eq(bad, [], 'نص لا يُقرأ بسهولة')
    eq(sorted(set(PALE) - set(least)), [], 'استثناءات لم تعد لازمة')


@case('كل ما يُضغط على هاتف صغير لا يقل عن 24×24 (عدا عقد الخريطة، وهي تُكبَّر)')
def targets(t):
    eq([f'{p}: {x}' for p, a in audit(t, 360) for x in dict.fromkeys(a['small'])], [], 'أصغر من الإصبع')


STOP = r"""() => { const e = document.activeElement, F = window.__f = window.__f || []; if (!e || e === document.body || e === document.documentElement) return null;
  if (e === F[F.length - 1] && /^(AUDIO|VIDEO)$/.test(e.tagName) && (window.__n = (window.__n || 0) + 1) < 40) return '';   // أزرار المشغّل من المتصفح نفسه
  if (F.includes(e)) return e === F[0] ? null : 'يدور: ' + e.outerHTML.slice(0, 90); F.push(e);
  const ring = x => { const c = getComputedStyle(x); return (c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) > 0) || (x !== e && c.boxShadow !== 'none' && x.matches(':focus-within')); };
  let p = e, on = ring(e) || (e.matches('.gl:focus-visible') && getComputedStyle(e).backgroundColor !== 'rgba(0, 0, 0, 0)'); for (let i = 0; !on && i < 3 && p.parentElement; i++) on = ring(p = p.parentElement);
  const r = e.getBoundingClientRect(), hit = [[.5, .5], [.1, .2], [.9, .2], [.1, .8], [.9, .8]].some(([a, b]) => { const h = document.elementFromPoint(r.left + r.width * a, r.top + r.height * b); return h && (e.contains(h) || h.contains(e) && h !== document.body && h !== document.documentElement); });
  const free = e.closest('#world');   // عقد الخريطة تحت الأزرار العائمة: تُسحب الخريطة فتظهر
  return (on ? '' : 'بلا علامة ') + (hit || free ? '' : 'خارج الشاشة أو مغطى ') + (on && (hit || free) ? '' : e.outerHTML.replace(/\s+/g, ' ').slice(0, 110)); }"""
LEFT = r"""() => [...document.querySelectorAll('a[href], button, input, select, textarea, summary, [role=button], [role=tab], [tabindex="0"]')]
  .filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden' && !e.disabled && e.type !== 'hidden' && !e.closest('[aria-hidden=true], [inert]') && !window.__f.includes(e)).map(e => e.outerHTML.replace(/\s+/g, ' ').slice(0, 110))"""


def walk(pg, p):
    """يمشي بمفتاح Tab من أول الصفحة إلى آخرها، ويرجع ما وجده من خلل."""
    bad = []; pg.evaluate("window.__f = []; window.__n = 0; document.body.focus()")
    for _ in range(400):
        pg.keyboard.press('Tab'); x = pg.evaluate(STOP)
        if x is None: break
        if x: bad.append(f'{p}: {x}')
        if x.startswith('يدور'): break
    else: bad.append(f'{p}: لا ينتهي')
    return bad + [f'{p}: لا يُوصَل إليه {x}' for x in pg.evaluate(LEFT)]


@case('مفتاح Tab يمر بكل ما يُضغط في كل صفحة: علامته ظاهرة، وليس مغطى، ولا يعلق في مكان')
def focus(t):
    bad, pg = [], t.ctx(1366, 800).new_page()
    for p in PAGES:
        ready(t, pg, p); bad += walk(pg, p or 'الرئيسية')
        if 'map' in p:
            ok(pg.evaluate("window.__f.length > 3 && window.__f.every(e => e.closest('#intro'))"), 'مقدمة الخريطة: المؤشر يصل إلى ما تحتها وهو غير ظاهر')
            pg.click('#explore'); pg.wait_for_selector('#intro', state='hidden'); settle(pg); bad += walk(pg, 'الخريطة كاملة')
    eq(bad, [], 'خلل في التنقل بلوحة المفاتيح')


def at(pg, box):
    """موضع المؤشر بعد كل خطوة: داخل المربع، لا ضائعًا في أول الصفحة."""
    e = pg.evaluate("b => { const e = document.activeElement; return [!!e.closest(b), e.tagName + '#' + e.id] }", box)
    ok(e[0], f'ضاع المؤشر بعد الضغطة: {e[1]}'); return e[1]


@case('الاختبار كله بلوحة المفاتيح: بعد «التالي» و«أعد الاختبار» يقف المؤشر على السؤال الجديد لا في أول الصفحة')
def quiz_keys(t):
    pg = t.open('l1/quiz.html'); n = pg.evaluate("window.LESSONS.find(x => x.n === 1).quiz.length")
    for i in range(n):
        tab_to(pg, '.qopt[data-i="0"]', 90 if not i else 6); pg.keyboard.press('Enter')
        eq(at(pg, '#quiz'), 'BUTTON#qnext', 'بعد الجواب'); pg.keyboard.press('Enter')
        if i < n - 1: eq(at(pg, '#quiz'), 'P#qtext', 'بعد «التالي»')
    ok(pg.is_visible('#qres'), 'لم تظهر النتيجة'); at(pg, '#qres')
    tab_to(pg, '#qretry', 6); pg.keyboard.press('Enter'); eq(at(pg, '#quiz'), 'P#qtext', 'بعد «أعد الاختبار»')


@case('اختبار الخريطة بلوحة المفاتيح: المؤشر على السؤال الجديد بعد «التالي»')
def map_quiz_keys(t):
    pg = t.open('map.html#l1'); pg.wait_for_selector('#intro.show'); pg.evaluate("document.querySelector('#quizb').click()"); pg.wait_for_selector('#quiz.show .qopt')
    pg.focus('#quiz .qopt'); pg.keyboard.press('Enter'); eq(at(pg, '#quiz'), 'BUTTON#qnext', 'بعد الجواب')
    pg.keyboard.press('Enter'); eq(at(pg, '#quiz'), 'P#qtext', 'بعد «التالي»')


@case('البطاقات بلوحة المفاتيح إلى آخرها: المؤشر على زر كل بطاقة، ثم على شاشة الختام')
def cards_keys(t):
    pg = t.open('cards.html'); pg.wait_for_function("document.activeElement.id === 'cShow'")
    for _ in range(200):
        pg.keyboard.press('Enter'); eq(at(pg, '#cards'), 'BUTTON#cOk', 'بعد إظهار الجواب'); pg.keyboard.press('Enter')
        if pg.is_visible('#cDoneT'): break
        eq(at(pg, '#cards'), 'BUTTON#cShow', 'البطاقة التالية')
    ok(pg.is_visible('#cDoneT'), 'لم تنته البطاقات'); eq(at(pg, '#cards'), 'P#cDoneT', 'شاشة الختام')


IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'


@case('نافذة التثبيت على الآيفون: تُفتح بالمفتاح، ولها اسم، والمؤشر لا يخرج منها إلى الصفحة، وEsc يغلقها ويرده إلى الزر')
def dialog(t):
    pg = t.open('', ctx=t.ctx(390, 844, user_agent=IPHONE)); pg.focus('#iosBtn'); pg.keyboard.press('Enter'); pg.wait_for_selector('#iosDlg[open]')
    ok(pg.evaluate("document.getElementById(document.querySelector('#iosDlg').getAttribute('aria-labelledby')).textContent.trim()"), 'بلا اسم')
    for _ in range(6): ok(pg.evaluate("!document.activeElement || document.activeElement === document.body || !!document.activeElement.closest('#iosDlg')"), 'خرج المؤشر إلى الصفحة'); pg.keyboard.press('Tab')
    pg.keyboard.press('Escape'); pg.wait_for_selector('#iosDlg', state='hidden'); eq(pg.evaluate('document.activeElement.id'), 'iosBtn', 'المؤشر بعد الإغلاق')


@case('باب الدخول لمن يسمع: النافذة باسمها، والخانة باسمها بلغة الباب، وتتغير مع لغته')
def gate_names(t):
    pg = t.open('', ctx=t.ctx(gate=False)); pg.wait_for_selector('#gate input')
    read = "() => { const g = document.querySelector('#gate'), i = g.querySelector('input'); return [g.getAttribute('aria-label'), i.getAttribute('aria-label'), g.querySelector('h1').textContent, g.querySelector('.gp').textContent] }"
    for _ in range(2):
        g, i, h, p = pg.evaluate(read); eq([g, i], [h, p], 'اسم الباب والخانة'); pg.click('#gate .glang')


SPY = """(() => { window.__soft = []; for (const [o, k] of [[Element.prototype, 'scrollIntoView'], [Element.prototype, 'scrollBy'], [Element.prototype, 'scrollTo'], [window, 'scrollTo'], [window, 'scrollBy']]) {
  const f = o[k]; o[k] = function (a) { if (a && a.behavior === 'smooth') window.__soft.push(k); return f.apply(this, arguments); }; }
  Object.defineProperty(window, 'speechSynthesis', { value: { getVoices: () => [{ lang: 'ar', localService: true }, { lang: 'tr', localService: true }], addEventListener() {}, cancel() {}, speak() {} } });
  window.SpeechSynthesisUtterance = function (x) { this.text = x; }; })()"""


MOVING = "() => document.getAnimations().filter(a => a.playState === 'running' && a.effect.getTiming().iterations * a.effect.getTiming().duration > 100).map(a => a.effect.target.tagName + '.' + (a.effect.target.getAttribute('class') || '') + (a.effect.pseudoElement || ''))"
# يضغط أول رابط ظاهر يفتح صفحة أخرى، ثم يقرأ ما يتحرك قبل أن تصل: [هل ظهر خط الانتظار أعلى الشاشة؟، ما يتحرك]
PRESS = r"""async run => { const a = [...document.querySelectorAll('a[href]')].find(a => !a.target && !a.hreflang && !a.hasAttribute('download') && a.origin === location.origin && a.pathname !== location.pathname && !/([.](pdf|jpe?g|png|webp|mp[34])|[/](index[.]html)?)$/.test(a.pathname) && a.checkVisibility());
  a.click(); await new Promise(r => setTimeout(r, 100)); return [getComputedStyle(document.documentElement, '::before').content !== 'none', eval(run)()]; }"""


@case('من طلب إيقاف الحركة في جهازه: لا شيء يتحرك وحده، ولو كانت الصفحة تنتظر الشبكة، ولا تنزلق بل تنتقل فورًا')
def still(t):
    c = t.ctx(1366, 800); c.add_init_script(SPY); pg, bad = c.new_page(), []
    t.srv.rule(r'/tasks\.json', delay=2)   # الواجب يتأخر، فيُرى ما يظهر مكانه حتى يصل
    for p in PAGES + ('l2/text.html',):
        pg.goto('about:blank'); pg.goto(t.url(p)); pg.wait_for_function("document.readyState === 'complete'")
        bad += [f'{p or "الرئيسية"}: يتحرك {x}' for x in pg.evaluate(MOVING)]
        if pg.evaluate("getComputedStyle(document.documentElement).scrollBehavior") != 'auto': bad.append(f'{p}: انزلاق الصفحة')
        if p == 'tasks.html': pg.wait_for_selector('.daytabs [role=tab]'); settle(pg); pg.click('.daytabs [role=tab] >> nth=0')
        if p == 'l1/slides.html': pg.keyboard.press('End')
        if p == 'l2/text.html': pg.click('.spk .pp'); pg.wait_for_selector('.spk-on')   # الاستماع: الصفحة تتبع الجملة المقروءة
        soft = pg.evaluate('window.__soft'); bad += [f'{p}: انزلاق {x}' for x in dict.fromkeys(soft)]
    eq(bad, [], 'حركة مع أن الجهاز طلب إيقافها')


@case('من طلب إيقاف الحركة، بعد الضغط على رابط صفحته بطيئة: يظهر الخط أعلى الشاشة فيعلم أن ضغطته وصلت، ولا يتحرك')
def still_leaving(t):
    for p in ('', 'l1/slides.html', 'map.html'):
        t.srv.rules.clear(); pg = t.open(p, ctx=t.ctx(1366, 800)); t.srv.rule(r'(/|\.html)(\?.*)?$', delay=2); line, moving = pg.evaluate(PRESS, MOVING)
        ok(line, f'{p or "الرئيسية"}: لم يظهر خط الانتظار'); eq(moving, [], f'{p or "الرئيسية"}: ما يتحرك'); pg.close()


GROW = r"""k => { const texts = [...document.querySelectorAll('body *')].filter(e => !e.closest('#gate, svg, script, style') && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()));
  const cut = () => [...document.querySelectorAll('body *')].filter(e => { if (e.closest('#gate, svg, [aria-hidden=true], #sheet') || !e.getClientRects().length || e.clientWidth < 3 || !e.textContent.trim()) return false; const s = getComputedStyle(e); if (s.textOverflow === 'ellipsis' || s.webkitLineClamp !== 'none') return false;
    return (/hidden|clip/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 6) || (/hidden|clip/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 6); });
  const was = new Set(cut()), px = texts.map(e => parseFloat(getComputedStyle(e).fontSize)); texts.forEach((e, i) => e.style.setProperty('font-size', px[i] * k + 'px', 'important'));
  const d = document.documentElement; return [Math.max(0, d.scrollWidth - d.clientWidth - 1), cut().filter(e => !was.has(e)).map(e => e.tagName + '.' + e.className + ' ' + e.textContent.trim().slice(0, 30))]; }"""


@case('الخط الكبير: 130% على الهاتف و200% على الحاسوب، فلا تخرج الصفحة عن الشاشة ولا ينقطع نص (عدا المختصر عن قصد بـ«…»)')
def big_text(t):
    bad = []
    for w, h, k in ((412, 915, 1.3), (1366, 800, 2)):
        pg = t.ctx(w, h).new_page()
        for p in PAGES:
            if 'map' in p or 'slides' in p: continue   # الخريطة والشرائح تُكبَّران بأزرارهما
            ready(t, pg, p); wide, cut = pg.evaluate(GROW, k)
            if wide or cut: bad.append(f'{p or "الرئيسية"} ({w}، {k}): تزيد {wide} نقطة، وانقطع {cut}')
    eq(bad, [], 'الخط الكبير')


@case('زر تكبير الخط في نص الدرس إلى أقصاه على هاتف صغير: يكبر النص ويبقى داخل الشاشة، ويبقى الاختيار بعد التحديث')
def font_button(t):
    pg = t.open('l1/text.html', ctx=t.ctx(360, 640)); size = "parseFloat(getComputedStyle([...document.querySelectorAll('article.prose p')].sort((a, b) => b.textContent.length - a.textContent.length)[0]).fontSize)"
    was = pg.evaluate(size)
    for _ in range(12): pg.dispatch_event('[data-fs="1"]', 'click')
    big = pg.evaluate(size); ok(big >= was * 1.2, f'لم يكبر الخط: {was} ثم {big}')
    eq(pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"), 0, 'عرض الصفحة بأكبر خط')
    pg.reload(); eq(pg.evaluate(size), big, 'الخط بعد التحديث')


if __name__ == '__main__': main(__file__)
