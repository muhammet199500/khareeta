# -*- coding: utf-8 -*-
"""الأدوات المشتركة لاختبارات الموقع:
خادم محلي يشبه GitHub Pages (ويتعطّل أو يبطؤ حين يطلب الاختبار ذلك)، ومتصفح لا يخرج منه طلب إلى الإنترنت، وسجلّ للنتائج.
كل ملف group_*.py مجموعة اختبارات تعمل وحدها، ويشغّلها كلها run.py."""
import argparse, gzip, hashlib, http.server, json, os, re, socket, socketserver, struct, sys, threading, time, traceback, urllib.parse, urllib.request
from playwright.sync_api import Error as PlaywrightError, sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CHROME = '/usr/bin/google-chrome'
LANGS = ('ar', 'tr')
# لا يخرج طلب إلى خارج الجهاز: لا وكيل، ولا عنوان لأي اسم غير محلي (فلا تصل زيارات الاختبار إلى عدّاد الزوار أبدًا)
ARGS = ['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost']
LOCAL = re.compile(r'^https?://(127\.0\.0\.1|localhost)[:/]')
TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
         '.json': 'application/json; charset=utf-8', '.webmanifest': 'application/manifest+json', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8',
         '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.pdf': 'application/pdf',
         '.mp3': 'audio/mpeg', '.mp4': 'video/mp4', '.webm': 'video/webm'}
ZIPPED = {'.html', '.js', '.css', '.json', '.webmanifest', '.xml', '.txt', '.svg'}


# ───────────── الخادم ─────────────
class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """root مجلد الموقع. down=True: الموقع لا يُوصَل إليه. rules: قواعد (نمط المسار، عمل) يطبَّق أولها موافقةً:
    {'status': 500} · {'delay': ثوانٍ} · {'cut': 1} يقطع بلا رد · {'half': 1} يقطع في وسط الملف · {'body': نص, 'type': نوع}
    over: ملفات بدل ملفات المجلد {المسار: محتواه} (نسخة جديدة من الموقع نُشرت)."""
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 128

    def __init__(self, root, port=0):
        self.root, self.down, self.rules, self.over, self.log, self._zip = root, False, [], {}, [], {}
        super().__init__(('127.0.0.1', port), Handler)
        self.base = f'http://127.0.0.1:{self.server_address[1]}/'
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def handle_error(self, request, client_address):
        pass   # المتصفح يقطع بعض الطلبات بنفسه: ليس خطأ

    def reset(self, root=None):
        self.down, self.rules, self.over = False, [], {}
        self.log.clear()
        if root: self.root = root

    def rule(self, pattern, **action):
        self.rules.insert(0, (re.compile(pattern), action))

    def hits(self, pattern):
        return [x for x in list(self.log) if re.search(pattern, x[1])]


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def cut(self):
        self.close_connection = True
        try: self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0))
        except OSError: pass
        self.connection.close()

    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        """خدمة مصنوعة يرسل إليها الموقع: تحفظ ما وصلها في log (الرابع نصه)، وتردّ {} أو ما في القاعدة (body، أو reply: دالة ترى ما أُرسل)."""
        s, path = self.server, self.path.split('?')[0]
        sent = self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode('utf-8', 'replace')
        act = next((a for rx, a in list(s.rules) if rx.search(path)), {})
        if s.down or act.get('cut'): return self.cut()
        status, body = act.get('status', 200), (act['reply'](sent) if 'reply' in act else act.get('body', '{}')).encode()
        s.log.append(('POST', path, status, sent))
        self.send_response(status); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        s = self.server
        path = urllib.parse.unquote(self.path.split('?')[0].split('#')[0])
        if s.down: return self.cut()
        act = next((a for rx, a in list(s.rules) if rx.search(path)), {})
        if act.get('delay'): time.sleep(act['delay'])
        if s.down or act.get('cut'):
            s.log.append((self.command, path, 0)); return self.cut()
        f = os.path.normpath(os.path.join(s.root, path.lstrip('/')))
        status, etag = 200, None
        if act.get('status'):
            status, raw, ext = act['status'], b'<!doctype html><title>server error</title><h1>server error</h1>', '.html'
        elif 'body' in act:
            raw, ext = act['body'].encode(), act.get('type', '.json')
        else:
            if not (f + os.sep).startswith(os.path.normpath(s.root) + os.sep): f = ''
            if os.path.isdir(f):
                if not path.endswith('/'):
                    s.log.append((self.command, path, 301))
                    self.send_response(301); self.send_header('Location', path + '/'); self.send_header('Content-Length', '0'); self.end_headers(); return
                f = os.path.join(f, 'index.html')
            name = os.path.relpath(f, s.root).replace(os.sep, '/') if f else ''
            if name not in s.over and not os.path.isfile(f):
                status, f = 404, os.path.join(s.root, '404.html')
            raw, ext = s.over[name] if name in s.over else open(f, 'rb').read(), os.path.splitext(f)[1]
            etag = hashlib.sha1(raw).hexdigest()[:20]
        s.log.append((self.command, path, status))
        zipped = ext in ZIPPED and 'gzip' in self.headers.get('Accept-Encoding', '')
        tag = etag and (f'W/"{etag}"' if zipped else f'"{etag}"')
        common = [('Server', 'GitHub.com'), ('Vary', 'Accept-Encoding'), ('Access-Control-Allow-Origin', '*')]
        if status == 200 or status == 404: common.append(('Cache-Control', 'max-age=600'))
        if tag: common.append(('ETag', tag))
        if status == 200 and tag and etag in self.headers.get('If-None-Match', ''):
            self.send_response(304)
            for k, v in common: self.send_header(k, v)
            self.end_headers(); return
        body, extra, full = raw, [], len(raw)
        rng = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range', ''))
        if status == 200 and rng and not zipped and rng.group(0) != 'bytes=-':
            a, b = rng.groups()
            lo = int(a) if a else max(0, full - int(b))
            hi = min(full - 1, int(b)) if a and b else full - 1
            if lo >= full:
                self.send_response(416); self.send_header('Content-Range', f'bytes */{full}'); self.send_header('Content-Length', '0'); self.end_headers(); return
            status, body, extra = 206, raw[lo:hi + 1], [('Content-Range', f'bytes {lo}-{hi}/{full}')]
        elif zipped:
            body = s._zip.get(etag) if etag else None
            if body is None:
                body = gzip.compress(raw, 5, mtime=0)
                if etag: s._zip[etag] = body
            extra = [('Content-Encoding', 'gzip')]
        if not zipped: extra.append(('Accept-Ranges', 'bytes'))
        self.send_response(status)
        for k, v in common + extra: self.send_header(k, v)
        self.send_header('Content-Type', TYPES.get(ext, 'application/octet-stream'))
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command == 'HEAD': return
        if act.get('half'):
            self.wfile.write(body[:len(body) // 2]); self.wfile.flush(); return self.cut()
        self.wfile.write(body)


# ───────────── التوقعات ─────────────
class Skip(Exception):
    pass


def ok(cond, msg):
    if not cond: raise AssertionError(msg)


def eq(got, want, msg=''):
    if got != want: raise AssertionError(f'{msg}: المتوقع {want!r} والموجود {got!r}')


IDLE = []   # صفحة فارغة: الانتظار فيها يترك المتصفح يُبلغنا بما يحصل في بقية الصفحات، بخلاف time.sleep


def until(fn, msg, timeout=8, step=.05):
    """ينتظر حتى تصير fn() صحيحة ويرجع قيمتها. وشرط الصفحة الذي فيه async يُنتظر به هنا: pg.wait_for_function لا ينتظره بل يمرّ فورًا."""
    end = time.time() + timeout
    while True:
        v = fn()
        if v: return v
        if time.time() > end: raise AssertionError(f'{msg} (لم يحصل خلال {timeout} ث)')
        IDLE[0].wait_for_timeout(step * 1000) if IDLE else time.sleep(step)


# ───────────── الاختبارات ─────────────
CASES = []


def case(name, langs=LANGS, known=None):
    """اختبار واحد يعمل في كل لغة من langs. known: عيب معروف لم يُصلح بعد؛ يُطبع بوضوح ولا يُسقط الفحص، وإذا أُصلح نُبّه عليه."""
    def deco(fn):
        CASES.append({'fn': fn, 'name': name, 'langs': langs or (None,), 'known': known})
        return fn
    return deco


class T:
    """ما يحتاجه الاختبار الواحد: جهاز نظيف (سياق متصفح جديد)، وفتح الصفحات بلغتها، وجمع أخطائها."""

    def __init__(self, run, lang):
        self.run, self.lang, self.base, self.browser = run, lang, run.base, run.browser
        self.pre = 'tr/' if lang == 'tr' else ''
        self.contexts, self.errors, self.ignored, self.outside = [], [], [], []
        self.last = None

    @property
    def srv(self):
        if not self.run.server: raise Skip('يحتاج خادمه الخاص (لا يعمل مع ‎--base)')
        return self.run.server

    def ar(self, a, t):
        return a if self.lang != 'tr' else t

    def ctx(self, w=390, h=844, mobile=None, gate=True, store=None, sw=False, now=None, dark=False, motion=False, **kw):
        """جهاز جديد. store: ما في ذاكرته من قبل. now: الساعة المثبَّتة. gate=False: لم يُدخل رمز الدخول بعد."""
        mobile = w < 900 if mobile is None else mobile
        st = {k: v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) for k, v in (store or {}).items()}
        if gate: st.setdefault('tvh_w', '{"k":"test"}')
        c = self.browser.new_context(
            viewport={'width': w, 'height': h}, is_mobile=mobile, has_touch=mobile, service_workers='allow' if sw else 'block',
            color_scheme='dark' if dark else 'light', reduced_motion='no-preference' if motion else 'reduce', timezone_id='Europe/Istanbul',
            locale='tr-TR' if self.lang == 'tr' else 'ar-EG', accept_downloads=True,
            storage_state={'cookies': [], 'origins': [{'origin': self.base.rstrip('/'), 'localStorage': [{'name': k, 'value': v} for k, v in st.items()]}]}, **kw)
        c.set_default_timeout(8000); c.set_default_navigation_timeout(20000)
        if now: c.clock.set_fixed_time(now)
        c.on('page', self._watch)
        self.contexts.append(c)
        return c

    def _watch(self, pg):
        self.last = pg
        pg.on('pageerror', lambda e: self.errors.append(f'خطأ برمجي في {self.rel(pg.url)}: {e}'))
        pg.on('console', self._console)
        pg.on('response', lambda r: self.errors.append(f'{r.status} {self.rel(r.url)}') if r.status >= 400 and LOCAL.match(r.url) else None)
        pg.on('requestfailed', self._failed)

    def _console(self, m):
        if m.type != 'error': return
        url = (m.location or {}).get('url', '')
        if 'Failed to load resource' in m.text: return   # تُحسب من الطلبات نفسها
        self.errors.append(f'رسالة خطأ في {self.rel(url)}: {m.text[:300]}')

    def _failed(self, r):
        if not LOCAL.match(r.url): self.outside.append(r.url)
        elif 'ERR_ABORTED' not in (r.failure or ''): self.errors.append(f'{r.failure} {self.rel(r.url)}')

    def rel(self, url):
        return urllib.parse.unquote(url.replace(self.base, '/')) or '؟'

    def allow(self, *patterns):
        """أخطاء متوقعة في هذا الاختبار (انقطاع نصنعه نحن مثلًا)."""
        self.ignored += [re.compile(p) for p in patterns]

    def url(self, path='', lang=None):
        pre = self.pre if lang is None else ('tr/' if lang == 'tr' else '')
        return self.base + pre + path

    def open(self, path='', ctx=None, lang=None, until='load', **kw):
        """يفتح صفحة بلغة الاختبار. path مثل l1/text.html"""
        pg = (ctx or self.ctx(**kw)).new_page()
        pg.goto(self.url(path, lang), wait_until=until)
        return pg

    def lessons(self):
        """الدروس المنشورة من خريطة الموقع: {المجلد: رقم الدرس}، مثل {'l1': 1, 'f1': 101}."""
        with urllib.request.urlopen(self.base + 'sitemap.xml') as r: x = r.read().decode()
        found = sorted(set(re.findall(r'/([lf])(\d+)/quiz\.html</loc>', x)), key=lambda m: (m[0] == 'f', int(m[1])))
        return {a + n: int(n) + (100 if a == 'f' else 0) for a, n in found}

    def publish(self, edits, late=()):
        """نشر نسخة جديدة من الموقع: edits {ملف: دالة تغيّر نصه}. late: ملفات ما زال الخادم يرسل نسختها القديمة."""
        text = lambda p: open(os.path.join(self.srv.root, p), encoding='utf-8').read()
        sw, new = text('sw.js'), {}
        for p, change in edits.items():
            new[p] = change(text(p)).encode()
            a, b = (f'"{p}": "{hashlib.sha256(x).hexdigest()[:10]}"' for x in (text(p).encode(), new[p]))
            ok(sw.count(a) == 1, f'بصمة {p} في sw.js'); sw = sw.replace(a, b)
        new['sw.js'] = re.sub(r"const VERSION = '\w+'", "const VERSION = 'e2etest00002'", sw).encode()
        self.srv.over = {p: b for p, b in new.items() if p not in late}
        return new

    def left(self):
        return [e for e in self.errors if not any(p.search(e) for p in self.ignored)]


def ls(pg, key):
    """ما في ذاكرة الجهاز تحت هذا المفتاح."""
    return pg.evaluate("k => { const v = localStorage.getItem(k); try { return JSON.parse(v); } catch (e) { return v; } }", key)


ARABIC = '''all => {
  if (document.documentElement.lang !== 'tr') return [];
  const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const NAMES = /PDF|QR|A4|CC BY(-SA)?|IP|iPhone|iPad|Android|Safari|Chrome|Google|WhatsApp|YouTube|Telegram|Cloudflare|GitHub|HadeethEnc\\.com/g;   // أسماء تُكتب باللاتينية في العربية أيضًا
  const see = (e, s, where) => { if (/[\\u0621-\\u064a]/.test(s) && !/[A-Za-z]/.test(s.replace(NAMES, '')) && (e.closest('[lang]') || {}).lang === 'tr' && !e.closest('script, style, noscript, #hadZoom') && (all || e.checkVisibility())) out.push(`${where} «${s.trim().slice(0, 50)}»`); };
  while (w.nextNode()) { const e = w.currentNode.parentElement; see(e, w.currentNode.data, e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.getAttribute('class') ? '.' + e.getAttribute('class').split(' ')[0] : '')); }
  for (const e of document.querySelectorAll('[aria-label], [title], [placeholder], [alt]')) for (const k of ['aria-label', 'title', 'placeholder', 'alt']) see(e, e.getAttribute(k) || '', k);
  return out;
}'''


def arabic(pg, all=True):
    """نص عربي في صفحة تركية لا تصرّح الصفحة بأنه عربي (lang="ar"): إما نص نُسيت ترجمته، وإما آية يقرؤها قارئ الشاشة بصوت تركي.
    يُفحص أيضًا وحده في آخر كل اختبار، على ما يراه الطالب في الحال التي انتهت إليها الصفحة (all=False). ‏#hadZoom: حرف «أ» في زر حجم الخط."""
    return [f'نص عربي في صفحة تركية: {s}. ترجمه، أو علّمه بأنه عربي إن كان آية أو متنًا (كيف؟ في guide/lesson-production.md، «الفحص قبل النشر»)' for s in dict.fromkeys(pg.evaluate(ARABIC, all))][:6]


def tab_to(pg, sel, most=80):
    """يصل إلى العنصر بمفتاح Tab كما يفعل من لا يستعمل الفأرة."""
    for _ in range(most):
        pg.keyboard.press('Tab')
        if pg.evaluate('s => document.activeElement.matches(s)', sel): return
    raise AssertionError(f'لا يُوصَل إلى {sel} بمفتاح Tab')


def press(pg, sel):
    """ضغطة على زر ظاهر من غير انتظار بين الضغطات (الصفحة تتجاهل ضغطتين بالإصبع في نصف ثانية، ولها اختبارها)."""
    ok(pg.is_visible(sel), f'الزر {sel} غير ظاهر')
    pg.dispatch_event(sel, 'click')


# ───────────── التشغيل ─────────────
class Run:
    def __init__(self, a):
        self.a = a
        self.server = None if a.base else Server(a.site, a.port)
        self.base = (a.base.rstrip('/') + '/') if a.base else self.server.base
        self.browser = None

    def one(self, c, lang):
        t, t0 = T(self, lang), time.time()
        res = {'name': c['name'], 'id': c['fn'].__name__, 'lang': lang, 'status': 'ok'}
        if self.server: self.server.reset(self.a.site)
        try:
            c['fn'](t)
            bad = t.left()
            for pg in [p for x in t.contexts for p in x.pages] if lang == 'tr' and not c['known'] else []:
                try: bad += arabic(pg, all=False)
                except PlaywrightError: pass        # صفحة أغلقها الاختبار أو تنتقل الآن
            if bad: raise AssertionError('أخطاء أثناء الاختبار: ' + ' | '.join(dict.fromkeys(bad)))
        except Skip as e:
            res.update(status='skip', error=str(e))
        except Exception as e:
            tb = [f for f in traceback.extract_tb(e.__traceback__) if os.path.dirname(f.filename) == HERE and not f.filename.endswith('lib.py')]
            msg = str(e).split('\nCall log:')[0].strip()
            extra = [x for x in t.left() if x not in msg]
            res.update(status='fail', error=msg + (' | أخطاء الصفحة: ' + ' | '.join(dict.fromkeys(extra)) if extra else ''),
                       at=f'{os.path.basename(tb[-1].filename)}:{tb[-1].lineno}' if tb else '')
            if self.a.shots and t.last:
                try:
                    p = os.path.join(self.a.shots, f"{self.a.group}-{res['id']}-{lang}.png")
                    t.last.screenshot(path=p, timeout=4000); res['shot'] = p
                except Exception: pass
        if c['known']:
            res['known'] = c['known']
            res['status'] = {'fail': 'known', 'ok': 'fixed'}.get(res['status'], res['status'])
        for x in t.contexts:
            try: x.close()
            except Exception: pass
        if t.outside: res['outside'] = sorted({urllib.parse.urlsplit(u).netloc for u in t.outside})
        res['seconds'] = round(time.time() - t0, 2)
        return res


MARK = {'ok': '✓', 'fail': '✗', 'known': '!', 'fixed': '✓✓', 'skip': '–'}


def line(r):
    s = f"  {MARK[r['status']]} {r['name']}" + (f" [{r['lang']}]" if r['lang'] else '') + f" · {r['seconds']} ث"
    if r['status'] == 'fail': s += f"\n      {r.get('at', '')} {r['error'][:1500]}" + (f"\n      صورة: {r['shot']}" if r.get('shot') else '')
    if r['status'] == 'known': s += f"\n      عيب معروف لم يُصلح: {r['known']}\n      {r.get('at', '')} {r['error'][:400]}"
    if r['status'] == 'fixed': s += f"\n      كان عيبًا معروفًا وقد أُصلح: احذف علامة known من الاختبار ({r['known']})"
    if r['status'] == 'skip': s += f" (تُخطّي: {r['error']})"
    return s


def main(file):
    p = argparse.ArgumentParser(description='مجموعة اختبارات واحدة؛ والتشغيل الكامل من run.py')
    p.add_argument('--site', default=os.path.join(REPO, 'docs'), help='مجلد الموقع المولَّد')
    p.add_argument('--base', default='', help='موقع يعمل على هذا الجهاز بدل الخادم الخاص')
    p.add_argument('--port', type=int, default=0)
    p.add_argument('--lang', choices=LANGS)
    p.add_argument('-k', default='', help='الاختبارات التي في اسمها هذا النص فقط')
    p.add_argument('--out', default='')
    p.add_argument('--shots', default='')
    a = p.parse_args()
    a.group = re.sub(r'^group_|\.py$', '', os.path.basename(file))
    if a.base and not LOCAL.match(a.base.rstrip('/') + '/'): p.error('‎--base لموقع يعمل على هذا الجهاز فقط (localhost)')
    a.site = os.path.abspath(a.site)
    run, results, t0 = Run(a), [], time.time()
    with sync_playwright() as pw:
        run.browser = pw.chromium.launch(args=ARGS, **({'executable_path': CHROME} if os.path.exists(CHROME) else {}))
        version = run.browser.version
        IDLE.append(run.browser.new_page())
        for c in CASES:
            for lang in c['langs']:
                if (a.lang and lang and lang != a.lang) or (a.lang == 'tr' and not lang): continue
                if a.k and a.k not in c['name'] and a.k not in c['fn'].__name__: continue
                r = run.one(c, lang)
                results.append(r); print(line(r), flush=True)
        run.browser.close()
    out = {'group': a.group, 'lang': a.lang, 'browser': version, 'seconds': round(time.time() - t0, 1), 'cases': results}
    if a.out: json.dump(out, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    bad = sum(r['status'] == 'fail' for r in results)
    print(f"{a.group}{' ' + a.lang if a.lang else ''}: {len(results)} اختبارًا، أخفق {bad}، في {out['seconds']} ث", flush=True)
    sys.exit(1 if bad or not results else 0)
