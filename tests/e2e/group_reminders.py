# -*- coding: utf-8 -*-
"""التذكير اليومي بين الصفحة وخدمة التذكير: الصفحة كما تُنشر، أمام كود الخدمة نفسه (remind/worker.js) على هذا الجهاز.
عنوان الهاتف عند خدمة الإشعارات وحده مصنوع، فلا يُرسل إشعار ولا يخرج طلب. ولا يغني هذا عن تجربة هاتف حقيقي."""
import contextlib, json, os, re, subprocess, urllib.request
from lib import HERE, REPO, case, eq, ls, main, ok, until

PUSH = """(() => { if (!location.protocol.startsWith('http')) return;   // العنوان يُحفظ في ذاكرة المتصفح ليبقى بين الصفحات كما يبقى الحقيقي
  const mk = e => ({ endpoint: e, toJSON: () => ({ endpoint: e, keys: { p256dh: 'x', auth: 'y' } }), unsubscribe: async () => { localStorage.removeItem('_sub'); return true; } });
  PushManager.prototype.getSubscription = async () => { const e = localStorage.getItem('_sub'); return e ? mk(e) : null; };
  PushManager.prototype.subscribe = async () => { const e = 'https://fcm.googleapis.com/fcm/send/made-up-' + Math.random().toString(36).slice(2); localStorage.setItem('_sub', e); return mk(e); };
  const own = Intl.DateTimeFormat.prototype.resolvedOptions, tz = localStorage.getItem('_tz');   // الطالب سافر
  if (tz) Intl.DateTimeFormat.prototype.resolvedOptions = function () { return { ...own.call(this), timeZone: tz }; };
})()"""
START, LATER = '2027-03-03T10:00:00+03:00', '2027-03-11T10:00:00+03:00'   # بينهما ثمانية أيام


class Phone:
    """هاتف طالب، وخدمة التذكير التي يكلّمها."""

    def __init__(self, t, port):
        self.t, self.at, self.held = t, f'http://127.0.0.1:{port}', None
        self.net = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.api = re.search(r'data-remind="(https://[^"]+)"', open(os.path.join(t.srv.root, 'tasks.html'), encoding='utf-8').read()).group(1)
        self.ctx = t.ctx(sw=True, now=START, permissions=['notifications'])
        self.ctx.add_init_script(PUSH)
        self.ctx.route(self.api + '/**', lambda r: self.held.append(r) if self.held is not None and r.request.url.endswith('/subscribe') else self.answer(r))
        self.pg = self.ctx.new_page()
        self.pg.add_locator_handler(self.pg.locator('dialog.wknote[open]'), lambda d: d.locator('button').last.click())   # تنبيه الأسبوع: يغلقه الطالب أولًا

    def answer(self, route):
        q = route.request
        with self.net.open(urllib.request.Request(q.url.replace(self.api, self.at, 1), data=q.post_data_buffer, method=q.method, headers={'Content-Type': 'application/json'})) as r:
            route.fulfill(status=r.status, headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}, body=r.read())

    def kv(self): return json.load(self.net.open(self.at + '/_kv'))
    def drop(self): self.net.open(self.at + '/_drop').read()

    def visit(self, before='', page='tasks.html'):
        if before: self.pg.evaluate(before)
        self.pg.goto(self.t.url(page))
        self.pg.evaluate('async () => { await navigator.serviceWorker.ready; }')

    def calm(self):
        """ما عند الخدمة بعد مهلة تكفي لأي طلب ترسله الصفحة: لما يجب ألا يحصل."""
        self.pg.wait_for_timeout(800)
        return self.kv()

    def wait(self, fn, msg):
        """ينتظر حتى يصير المشتركون عند الخدمة كما يُنتظر، ويرجعهم."""
        subs = []
        def look(): subs[:] = self.kv()['subs']; return fn(subs)
        until(look, msg)
        return subs

    def turn_on(self):
        self.visit(); self.pg.click('[data-rcard] .rbig')
        self.pg.wait_for_selector('[data-rcard].on')
        return self.wait(lambda s: s, 'سجل عند الخدمة')[0]


@contextlib.contextmanager
def phone(t):
    p = subprocess.Popen(['node', os.path.join(HERE, 'remind_local.mjs'), os.path.join(REPO, 'remind', 'worker.js')], stdout=subprocess.PIPE, text=True)
    try: yield Phone(t, int(p.stdout.readline()))
    finally: p.terminate(); p.wait()


@case('تشغيل التذكير: سجل واحد عند الخدمة بمنطقة الطالب ولغته، وفتح الموقع مرة أخرى في الأسبوع نفسه لا يكتب شيئًا')
def turn_on(t):
    with phone(t) as p:
        s = p.turn_on()
        eq((s['tz'], s['lang'], s['id']), ('Europe/Istanbul', t.lang, ls(p.pg, 'wt.remind.id')), 'السجل')
        for page in ('tasks.html', '', 'tasks.html'): p.visit(page=page)
        k = p.calm()
        eq((k['writes'], len(k['subs'])), (1, 1), 'الكتابات والسجلات بعد ثلاث زيارات')


@case('تغيّر عنوان الهاتف عند خدمة الإشعارات، أو سافر الطالب: تعلم الخدمة به عند أول زيارة، والسجل هو نفسه')
def address_or_zone_changed(t):
    with phone(t) as p:
        first = p.turn_on()
        p.visit("localStorage.setItem('_sub', 'https://fcm.googleapis.com/fcm/send/made-up-new')", page='')
        s = p.wait(lambda s: s[0]['endpoint'].endswith('/made-up-new'), 'العنوان الجديد عند الخدمة')
        p.visit("localStorage.setItem('_tz', 'America/New_York')")
        s += p.wait(lambda s: s[0]['tz'] == 'America/New_York', 'المنطقة الزمنية الجديدة عند الخدمة')
        eq([x['id'] for x in s], [first['id']] * 2, 'سجل واحد هو نفسه')
        p.visit(); eq(p.calm()['writes'], 3, 'لا كتابة بعد ذلك بلا تغيّر')


@case('أسقط المتصفح العنوان والإذن باقٍ: يأخذ الموقع عنوانًا جديدًا وحده، ولا يحتاج الطالب إلى تشغيل التذكير من جديد')
def address_dropped(t):
    with phone(t) as p:
        first = p.turn_on()
        p.visit("localStorage.removeItem('_sub')")
        s = p.wait(lambda s: s[0]['endpoint'] != first['endpoint'], 'عنوان جديد عند الخدمة')
        eq([(x['id'], x['endpoint']) for x in s], [(first['id'], ls(p.pg, '_sub'))], 'السجل عند الخدمة')
        p.pg.wait_for_selector('[data-rcard].on')


@case('فقدت الخدمة سجل الطالب: يعود خلال أسبوع من زيارته، ومن غير كتابة كل يوم')
def record_lost(t):
    with phone(t) as p:
        first = p.turn_on(); p.drop()
        p.visit(); eq(p.calm()['subs'], [], 'في اليوم نفسه')
        p.ctx.clock.set_fixed_time(LATER); p.visit()
        eq([x['id'] for x in p.wait(lambda s: s, 'السجل بعد ثمانية أيام')], [first['id']], 'السجل نفسه')


@case('أوقف الطالب التذكير: يبقى موقوفًا في كل زيارة بعدها، ولو أوقفه في لحظة التجديد الأسبوعي')
def stays_off(t):
    with phone(t) as p:
        p.turn_on(); p.ctx.clock.set_fixed_time(LATER); p.held = []
        p.visit(); until(lambda: p.held, 'التجديد الأسبوعي في الطريق')
        p.pg.click('[data-rcard] .linkbtn')
        p.pg.wait_for_selector('[data-rcard] .rbig')
        sent, p.held = p.held, None
        for r in sent: p.answer(r)
        n = p.calm()['writes']
        for page in ('', 'tasks.html'): p.visit(page=page)
        k = p.calm()
        eq((k['subs'], k['writes'], ls(p.pg, '_sub'), ls(p.pg, 'wt.remind.id')), ([], n, None, None), 'بعد زيارتين')
        ok(p.pg.is_visible('[data-rcard] .rbig'), 'زر التشغيل ظاهر')


if __name__ == '__main__':
    main(__file__)
