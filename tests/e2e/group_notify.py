# -*- coding: utf-8 -*-
"""التذكير كما يراه الطالب: حالات البطاقة (متصفح لا يدعم، iPhone، الإذن ممنوع، الخدمة معطلة)، والعرض الواحد بعد أول «أنهيتُ»،
ونص الإشعار وزره كما يصنعهما sw.js. الإذن وخدمة الإشعارات مصنوعان: لا يُرسل إشعار ولا يخرج طلب، ولا يغني هذا عن هاتف حقيقي.
وما بين الصفحة وخدمة التذكير (التسجيل وتجديده وإيقافه) في group_reminders.py."""
import datetime, json, os, re
from lib import case, eq, ls, main, ok, until

IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
NO_PUSH = 'delete window.PushManager; delete window.Notification;'
# إذن الإشعارات وعنوان الهاتف مصنوعان. localStorage._perm: الإذن، و_answer: جواب الطالب إذا سُئل
FAKE = """(() => { if (!location.protocol.startsWith('http')) return;
  Object.defineProperty(Notification, 'permission', { get: () => localStorage.getItem('_perm') || 'default' });
  Notification.requestPermission = async () => { const a = localStorage.getItem('_answer') || 'granted'; if (a !== 'default') localStorage.setItem('_perm', a); return a; };
  const sub = { endpoint: 'https://push.invalid/made-up', toJSON: () => ({ endpoint: 'https://push.invalid/made-up', keys: { p256dh: 'x', auth: 'y' } }), unsubscribe: async () => { localStorage.removeItem('_sub'); return true; } };
  PushManager.prototype.getSubscription = async () => localStorage.getItem('_sub') ? sub : null;
  PushManager.prototype.subscribe = async () => { localStorage.setItem('_sub', '1'); return sub; };
})()"""
ID = 'e2e-made-up-id-0001'
L = lambda a, t: {'ar': a, 'tr': t}
DAYS = [(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=d)).date().isoformat() for d in (-1, 0, 1)]   # ساعة sw.js لا تُثبَّت: أيام حول اليوم الحقيقي
WEEK = {'title': L('أسبوع تجريبي', 'Deneme haftası'), 'sub': L('وصف', 'Açıklama'), 'days': [dict(L(f'واجب {d}', f'Ödev {d}'), date=d, segment=L('مقطع تجريبي', 'Deneme bölümü')) for d in DAYS]}
TASKS = lambda *w: json.dumps({'weeks': list(w)}, ensure_ascii=False)


def words(pg): return json.loads(pg.get_attribute('[data-ts]', 'data-ts'))
def card(pg): return pg.inner_text('[data-rcard]').strip() if pg.is_visible('[data-rcard]') else ''


def phone(t, script=FAKE, **kw):
    """هاتف جديد، والموقع كما يُنشر إلا أن واجباته تجريبية وعنوان خدمة التذكير فيه هو هذا الجهاز (/api)."""
    real = re.search(r'data-remind="(https://[^"]+)"', open(os.path.join(t.srv.root, 'tasks.html'), encoding='utf-8').read()).group(1)
    here = lambda s: s.replace(real, t.base + 'api')
    t.publish({'tasks.json': lambda s: TASKS(WEEK), t.pre + 'tasks.html': here, t.pre + 'index.html': here})
    t.srv.rule('^/api/', body=json.dumps({'key': 'BAEC_-8', 'id': ID}))
    c = t.ctx(sw=True, **kw); c.add_init_script(script)
    return c


def sent(t): return [(x[1][5:], json.loads(x[3])) for x in t.srv.hits('^/api/') if x[0] == 'POST']


@case('متصفح لا يدعم الإشعارات: يقول ذلك في صفحة الواجبات، ولا يُعرض التذكير في الرئيسية ولا بعد «أنهيتُ»')
def unsupported(t):
    c = phone(t, NO_PUSH); pg = t.open('tasks.html', c); pg.wait_for_selector('.daytabs')
    until(lambda: card(pg), 'رسالة'); eq(card(pg), words(pg)['rNo'], 'صفحة الواجبات')
    pg.click('.tday:visible .donebtn'); pg.wait_for_timeout(300); eq(pg.locator('.rtoast').count(), 0, 'عرض التذكير')
    pg.goto(t.url('')); pg.wait_for_selector('#todayBand:visible'); eq(card(pg), '', 'الرئيسية')


@case('iPhone في Safari قبل التثبيت: تُشرح طريقة التثبيت في الرئيسية وصفحة الواجبات')
def iphone(t):
    c = phone(t, NO_PUSH, user_agent=IPHONE)
    for p in ('tasks.html', ''):
        pg = t.open(p, c); until(lambda: card(pg), 'الشرح'); ok(words(pg)['rIos'] in card(pg), card(pg)); eq(pg.locator('[data-rcard] .rbig').count(), 0, 'زر لا يعمل')


@case('منع الطالب الإشعارات: يُقال له كيف يسمح بها، ولا يُلح عليه في الرئيسية؛ وإن أغلق السؤال بلا جواب بقي الزر')
def denied(t):
    c = phone(t); pg = t.open('tasks.html', c); w = words(pg)
    pg.evaluate("localStorage.setItem('_answer', 'default')"); pg.click('[data-rcard] .rbig'); until(lambda: pg.is_enabled('[data-rcard] .rbig'), 'الزر بعد إغلاق السؤال')
    pg.evaluate("localStorage.setItem('_answer', 'denied')"); pg.click('[data-rcard] .rbig'); until(lambda: card(pg) == w['rDenied'], 'الرسالة بعد المنع')
    eq((ls(pg, 'wt.remind.id'), t.srv.hits('^/api/')), (None, []), 'لا شيء أُرسل')
    pg.goto(t.url('')); pg.wait_for_selector('#todayBand:visible'); eq(card(pg), '', 'الرئيسية')


@case('خدمة التذكير لا تردّ: رسالة واضحة والزر يعمل من جديد، ثم يُفعَّل التذكير، ثم يوقفه الطالب')
def service_down(t):
    t.allow('ERR_', '500 /api')
    c = phone(t); t.srv.rule('^/api/', cut=1); pg = t.open('tasks.html', c); w = words(pg)
    pg.click('[data-rcard] .rbig'); until(lambda: w['rErr'] in card(pg), 'رسالة الخطأ'); ok(pg.is_enabled('[data-rcard] .rbig'), 'الزر'); eq(ls(pg, 'wt.remind.id'), None, 'لم يُفعَّل')
    t.srv.rules.pop(0); t.srv.rule('^/api/subscribe', status=500); pg.click('[data-rcard] .rbig'); until(lambda: pg.is_enabled('[data-rcard] .rbig') and w['rErr'] in card(pg), 'رسالة الخطأ الثانية'); eq(ls(pg, 'wt.remind.id'), None, 'لم يُفعَّل')
    t.srv.rules.pop(0); pg.click('[data-rcard] .rbig'); pg.wait_for_selector('[data-rcard].on'); ok(w['rIsOn'] in card(pg), card(pg))
    eq([b['lang'] for p, b in sent(t) if p == 'subscribe'][-1], t.lang, 'لغة التذكير')
    pg.reload(); pg.wait_for_selector('[data-rcard].on'); pg.click('[data-rcard] .linkbtn'); pg.wait_for_selector('[data-rcard] .rbig')
    until(lambda: sent(t)[-1] == ('unsubscribe', {'id': ID}), 'الإيقاف عند الخدمة'); eq(ls(pg, 'wt.remind.id'), None, 'بعد الإيقاف')


@case('بعد أول «أنهيتُ» يُعرض التذكير مرة واحدة، و«لا، شكرًا» تكفي فلا يعود')
def offer(t):
    c = phone(t); pg = t.open('', c); pg.wait_for_selector('#todayBand:visible'); w = words(pg)
    pg.click('#todayDone'); pg.wait_for_selector('.rtoast.show'); ok(w['rOn'] in pg.inner_text('.rtoast'), 'زر التفعيل')
    pg.click('.rtoast .linkbtn'); until(lambda: not pg.locator('.rtoast').count(), 'إغلاق العرض')
    pg.click('#todayDone'); pg.click('#todayDone'); pg.reload(); pg.wait_for_selector('#todayBand:visible'); pg.click('#todayDone'); pg.click('#todayDone'); pg.wait_for_timeout(300)
    eq(pg.locator('.rtoast').count(), 0, 'عرض ثانٍ')


# ───────────── الإشعار نفسه: حدث مصنوع يصل إلى sw.js الحقيقي ─────────────
SPY = """() => { self.seen = []; self.opened = [];
  self.registration.showNotification = async (title, o) => { seen.push({ title, ...o }); };
  self.clients.openWindow = async u => { opened.push(u); };
  self.windows = []; self.clients.matchAll = async () => windows;   // نوافذ الموقع المفتوحة
  self.fire = async (type, more) => { const e = new ExtendableEvent(type), w = []; Object.defineProperty(e, 'waitUntil', { value: p => w.push(p) }); Object.assign(e, more); self.dispatchEvent(e); await Promise.all(w); }; }"""
TAP = """async ([action, date, page]) => { let closed = false;
  await fire('notificationclick', { action, notification: { title: 'x', body: 'y', tag: 'wt-task', data: { date, page }, actions: [], close() { closed = true; } } }); return closed; }"""


def worker(t, **kw):
    """هاتف فُتحت فيه صفحة الواجبات والتذكير مفعّل فيه: الصفحة وsw.js ويومه."""
    c = phone(t, store={'wt.remind.id': json.dumps(ID), 'wt.remind.sent': {'what': 'x', 'at': 0}, '_sub': '1', '_perm': 'granted'}, **kw)
    pg = t.open('tasks.html', c); pg.wait_for_function('navigator.serviceWorker.controller', timeout=20000); pg.reload(); pg.wait_for_selector('.daytabs')
    sw = c.service_workers[0]; until(lambda: sw.evaluate('settings()').get('id') == ID, 'ما تتركه الصفحة لـ sw.js'); sw.evaluate(SPY)
    return pg, sw, sw.evaluate('todayISO()')


@case('الإشعار: واجب اليوم بلغة الطالب وزر «أنهيتُ»؛ وبلا اتصال من النسخة المحفوظة؛ ومن أنهى واجبه لا يُذكَّر')
def notification(t):
    t.allow('ERR_')
    pg, sw, today = worker(t); w = words(pg)
    until(lambda: pg.evaluate("async () => (await (await caches.open('wt-files')).keys()).some(r => r.url.includes('/tasks.json'))"), 'حفظ الواجبات')
    for down in (False, True):
        t.srv.down = down; sw.evaluate('() => { seen.length = 0; return fire("push"); }'); n = sw.evaluate('seen')
        eq(len(n), 1, 'إشعار واحد'); n = n[0]
        eq((n['title'], n['lang'], n['dir'], n['tag']), (w['nTitle'], t.lang, t.ar('rtl', 'ltr'), 'wt-task'), f'العنوان واللغة (بلا اتصال: {down})')
        eq(n['body'], t.ar(f'مقطع تجريبي\nواجب {today}', f'Deneme bölümü\nÖdev {today}'), 'النص')
        eq((n['actions'], n['data']['page'], n['data']['date']), ([{'action': 'done', 'title': w['nDone']}], t.url('tasks.html'), today), 'الزر والصفحة')
    t.srv.down = False; t.srv.rule(r'/tasks\.json$', body=TASKS()); sw.evaluate('() => { seen.length = 0; return fire("push"); }')
    ok(len(sw.evaluate('seen[0].body')) > 8, 'يوم بلا واجب: نص عام لا إشعار فارغ')
    t.srv.rules.pop(0); pg.evaluate("d => { localStorage.setItem('wt.tasks.v1', JSON.stringify({ [d]: 1 })); }", today); pg.reload(); pg.wait_for_selector('.daytabs')
    until(lambda: sw.evaluate('settings()')['done'].get(today), 'علم sw.js أن الطالب أنهى واجبه')
    sw.evaluate('() => { seen.length = 0; return fire("push"); }'); eq(sw.evaluate('seen.length'), 0, 'إشعار لمن أنهى')


@case('زر «أنهيتُ» في الإشعار: يصل إلى خدمة التذكير وتظهر العلامة في الصفحة؛ والضغط على الإشعار يفتح الواجبات')
def notification_tap(t):
    pg, sw, today = worker(t); page = t.url('tasks.html')
    ok(sw.evaluate(TAP, ['', today, page]), 'يُغلق ثم يعود'); eq(sw.evaluate('opened'), [page], 'الصفحة التي تُفتح'); eq([(n['silent'], n['tag'], n['data']['date']) for n in sw.evaluate('seen')], [(True, 'wt-task', today)], 'يبقى في لوحة الإشعارات بلا صوت حتى يُنهي الطالب واجبه')
    sw.evaluate("p => { opened.length = 0; windows.push({ url: p, focus: async () => { opened.push('focus'); } }); }", page); sw.evaluate(TAP, ['', today, page]); eq(sw.evaluate('opened'), ['focus'], 'الصفحة مفتوحة من قبل: يُرجع إليها ولا تُفتح مرة ثانية')
    sw.evaluate('() => { seen.length = 0; }'); sw.evaluate(TAP, ['done', today, page]); eq(sw.evaluate('seen.length'), 0, 'لا إشعار بعد «أنهيتُ»')
    eq([b for p, b in sent(t) if p == 'done'], [{'id': ID, 'date': today}], 'ما وصل إلى الخدمة')
    pg.reload(); pg.wait_for_selector('.daytabs'); eq((ls(pg, 'wt.tasks.v1') or {}).get(today), 1, 'العلامة في الصفحة'); ok('done' in pg.locator(f'.daytabs [data-date="{today}"]').get_attribute('class'), 'علامة على زر اليوم')


if __name__ == '__main__': main(__file__)
