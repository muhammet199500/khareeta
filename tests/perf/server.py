"""خادم محلي يحاكي GitHub Pages وشبكة الجوال، لقياسات الأداء واختبارات عامل الخدمة (service worker).

- كما يفعل GitHub Pages: gzip للنصوص، و`Cache-Control: max-age=600`، و`ETag` مع 304، وطلبات المدى (Range)، و404.html.
- السرعة وزمن الوصول يُفرضان هنا لا في المتصفح، لأن إبطاء المتصفح لا يشمل طلبات عامل الخدمة.
- كل طلب يُسجَّل (المسار، الحالة، البايتات المرسلة، وهل طلبه عامل الخدمة)، فتُحسب الطلبات والبايتات من جهة الخادم.
- `publish()` يستبدل ملفات في الذاكرة كأن نشرًا جديدًا وقع، ويعيد حساب بصمات sw.js كما يفعل build.py.

    from server import Server, NETS
    s = Server('/tmp/x1/site', net=NETS['slow4g']); s.start(); print(s.url) ; ... ; s.stop()
"""
import collections, gzip, hashlib, http.server, json, mimetypes, os, re, socket, threading, time

# الشبكتان اللتان قيست بهما الجولة الأولى (بت في الثانية، وزمن الوصول بالثواني)
NETS = {'slow4g': (1.6e6, .150), 'fast4g': (9e6, .060), 'none': (0, 0)}
TEXT = {'.html', '.js', '.css', '.json', '.svg', '.webmanifest', '.xml', '.txt'}
PORTS = range(8820, 8840)
CHUNK = 4096


class Server:
    def __init__(self, root, net=NETS['none'], ports=PORTS):
        self.root = os.path.realpath(root); self.overlay = {}; self.log = []; self.down = False
        self.rate, self.rtt = net[0] / 8, net[1]
        self._gz = collections.OrderedDict(); self._lock = threading.Lock(); self._free = 0.0
        self.fail = None                     # دالة (المسار) ← True ليُقطع الطلب في منتصفه (تحديث منقطع)
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'
            def log_message(self, *a): pass
            def do_GET(self): outer._serve(self)
            do_HEAD = do_GET

        class S(http.server.ThreadingHTTPServer):
            daemon_threads = True; request_queue_size = 128
            def handle_error(self, request, client_address): pass     # المتصفح يغلق اتصالات كثيرة قبل تمامها

        for p in ports:
            try: self.httpd = S(('127.0.0.1', p), H); break
            except OSError: continue
        else: raise SystemExit('لا منفذ فارغ بين 8820 و8839')
        self.port = self.httpd.server_address[1]; self.url = f'http://localhost:{self.port}/'

    def start(self):
        threading.Thread(target=self.httpd.serve_forever, kwargs={'poll_interval': .05}, daemon=True).start(); return self

    def stop(self): self.httpd.shutdown(); self.httpd.server_close()

    def set_net(self, net): self.rate, self.rtt = net[0] / 8, net[1]

    # ---- المحتوى
    def body(self, rel):
        if rel in self.overlay: return self.overlay[rel]
        p = os.path.realpath(os.path.join(self.root, rel))
        if not p.startswith(self.root + os.sep) or not os.path.isfile(p): return None
        with open(p, 'rb') as f: return f.read()

    def packed(self, rel, b):
        k = (rel, len(b), hash(b))
        z = self._gz.get(k)
        if z is None:
            z = gzip.compress(b, 6, mtime=0); self._gz[k] = z
            while len(self._gz) > 3000: self._gz.popitem(last=False)
        return z

    def publish(self, changes):
        """نشر جديد: changes = {المسار: المحتوى الجديد، أو None للحذف}. يُعاد توليد sw.js ببصمات الملفات المتغيّرة."""
        for p, b in changes.items(): self.overlay[p] = b
        sw = self.body('sw.js').decode()
        m = re.search(r'const REV = (\{.*?\});', sw, re.S); rev = json.loads(m.group(1))
        for p, b in changes.items():
            if b is None: rev.pop(p, None)
            elif p in rev or not p.startswith('media/'): rev[p] = hashlib.sha256(b).hexdigest()[:10]
        ver = hashlib.sha1(json.dumps(rev, sort_keys=True).encode()).hexdigest()[:12]
        sw = sw[:m.start(1)] + json.dumps(rev, ensure_ascii=False, indent=0) + sw[m.end(1):]
        self.overlay['sw.js'] = re.sub(r"const VERSION = '[^']*'", f"const VERSION = '{ver}'", sw, count=1).encode()
        return ver

    # ---- الشبكة
    def _pay(self, n):
        """كل البايتات تمر من أنبوب واحد مشترك بين الاتصالات كلها"""
        if not self.rate: return
        with self._lock:
            now = time.monotonic(); self._free = max(self._free, now) + n / self.rate; until = self._free
        d = until - time.monotonic()
        if d > 0: time.sleep(d)

    def _serve(self, h):
        t0 = time.time()
        rel = h.path.split('?', 1)[0].split('#', 1)[0].lstrip('/')
        from urllib.parse import unquote
        rel = unquote(rel)
        if rel == '' or rel.endswith('/'): rel += 'index.html'
        if self.down:                                    # الخادم مقطوع: كأن لا إنترنت
            h.close_connection = True
            try: h.connection.shutdown(socket.SHUT_RDWR)
            except OSError: pass
            return
        if self.rtt: time.sleep(self.rtt)
        b = self.body(rel); status = 200
        if b is None: status = 404; b = self.body('404.html') or b'not found'
        ext = os.path.splitext(rel)[1].lower() if status == 200 else '.html'
        ct = {'.webmanifest': 'application/manifest+json', '.js': 'application/javascript', '.json': 'application/json'}.get(ext) or mimetypes.guess_type('x' + ext)[0] or 'application/octet-stream'
        if ct.startswith('text/') or ct.endswith(('javascript', 'json', 'xml')): ct += '; charset=utf-8'
        etag = '"%s"' % hashlib.md5(b).hexdigest()[:16]
        hd = [('Content-Type', ct), ('Cache-Control', 'max-age=600'), ('ETag', etag), ('Access-Control-Allow-Origin', '*')]
        data = b
        rng = h.headers.get('Range')
        if status == 200 and h.headers.get('If-None-Match') == etag: status, data = 304, b''
        elif status == 200 and rng and (m := re.match(r'bytes=(\d*)-(\d*)$', rng)) and (m.group(1) or m.group(2)):
            n = len(b); a = int(m.group(1)) if m.group(1) else max(0, n - int(m.group(2))); z = int(m.group(2)) if m.group(1) and m.group(2) else n - 1
            z = min(z, n - 1); data = b[a:z + 1]; status = 206; hd.append(('Content-Range', f'bytes {a}-{z}/{n}'))
        elif ext in TEXT and 'gzip' in (h.headers.get('Accept-Encoding') or ''):
            data = self.packed(rel, b); hd += [('Content-Encoding', 'gzip'), ('Vary', 'Accept-Encoding')]
        hd += [('Accept-Ranges', 'bytes'), ('Content-Length', str(len(data)))]
        head = f'HTTP/1.1 {status} OK\r\n' + ''.join(f'{k}: {v}\r\n' for k, v in hd) + '\r\n'
        cut = bool(self.fail and self.fail(rel))
        ref = h.headers.get('Referer') or ''
        rec = dict(path=rel, status=status, bytes=0, sw=ref.endswith('sw.js') or h.headers.get('Service-Worker') == 'script',
                   dest=h.headers.get('Sec-Fetch-Dest') or '', t=t0, end=0.0,
                   ahead='prefetch' in (h.headers.get('Sec-Purpose') or '') and h.headers.get('Sec-Fetch-Dest') == 'document')   # صفحة جهّزها المتصفح من نفسه؛ وما تطلبه الصفحة بوسم prefetch تنزيل حقيقي يُعدّ
        self.log.append(rec)
        try:
            h.wfile.write(head.encode()); rec['bytes'] = len(head)
            if h.command == 'HEAD': return
            for i in range(0, len(data), CHUNK):
                if cut and i >= len(data) // 2:
                    h.close_connection = True; h.connection.shutdown(socket.SHUT_RDWR); rec['status'] = 0; return
                part = data[i:i + CHUNK]; self._pay(len(part)); h.wfile.write(part); rec['bytes'] += len(part)
            h.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError): h.close_connection = True
        finally: rec['end'] = time.time()

    # ---- السجل
    def mark(self): return len(self.log)

    def since(self, i, sw=None):
        r = [x for x in self.log[i:] if sw is None or x['sw'] == sw]
        return dict(requests=len(r), bytes=sum(x['bytes'] for x in r), full=sum(1 for x in r if x['status'] in (200, 206)))

    def idle(self, quiet=1.0, limit=60):
        """ينتظر حتى تهدأ الشبكة quiet ثانية"""
        end = time.time() + limit
        while time.time() < end:
            busy = any(not x['end'] for x in self.log[-60:]); last = max([x['end'] for x in self.log[-60:]] + [0])
            if not busy and time.time() - last >= quiet: return True
            time.sleep(.05)
        return False


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='يشغّل الخادم المحلي وحده للمعاينة')
    ap.add_argument('root'); ap.add_argument('--net', choices=NETS, default='none')
    a = ap.parse_args(); s = Server(a.root, NETS[a.net]).start(); print(s.url, flush=True)
    try:
        while True: time.sleep(3600)
    except KeyboardInterrupt: s.stop()
