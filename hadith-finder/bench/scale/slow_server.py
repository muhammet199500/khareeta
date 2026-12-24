"""خادم محلي للقياس: يحاكي 4G بطيئًا (1.6 ميغابت/ث، تأخير 150 م.ث) بسرعة واحدة تتقاسمها كل الطلبات،
مع gzip وETag و`max-age=600` كما في GitHub Pages. ويسجّل كل طلب وحجمه المنقول، ومنها طلبات Worker وService Worker
التي لا يشملها تخنيق أدوات المتصفح. يُستعمل من measure.py ومن اختبارات المتصفح (بلا إبطاء، ومع أعطال مصطنعة)."""
import gzip, hashlib, http.server, os, re, shutil, socketserver, threading, time

TYPES = {'.html': 'text/html; charset=utf-8', '.json': 'application/json; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
         '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json', '.pdf': 'application/pdf'}


class Server:
    def __init__(self, root, port, kbps=0, latency=0, cache_dir=None, max_age=600):
        self.root, self.port, self.kbps, self.latency, self.max_age = os.path.abspath(root), port, kbps, latency, max_age
        self.cache = cache_dir or os.path.join('/tmp', f'slow-server-{os.getpid()}'); os.makedirs(self.cache, exist_ok=True)
        self.log, self.lock, self.clock, self.rules, self.down, self.info = [], threading.Lock(), 0.0, [], False, {}
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'
            def log_message(self, *a): pass
            def do_GET(self): outer.handle(self)
            def do_POST(self): self.send_response(204); self.send_header('Content-Length', '0'); self.end_headers()

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads, allow_reuse_address, request_queue_size = True, True, 64
            def handle_error(self, *a): pass
        self.httpd = S(('127.0.0.1', port), H)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    url = property(lambda self: f'http://127.0.0.1:{self.port}/')
    def close(self): self.httpd.shutdown(); self.httpd.server_close(); shutil.rmtree(self.cache, ignore_errors=True)
    def rule(self, pattern, action): self.rules.append((re.compile(pattern), action))   # action(path) -> None أو (status, body) أو 'drop' أو ثوانٍ يتأخرها

    def file(self, f):
        st = os.stat(f); k = (f, st.st_mtime_ns, st.st_size)
        with self.lock: hit = self.info.get(k)
        if hit: return hit
        h = hashlib.sha256()
        with open(f, 'rb') as r:
            while True:
                b = r.read(1 << 20)
                if not b: break
                h.update(b)
        gz = None
        if os.path.splitext(f)[1] in ('.html', '.json', '.js', '.css', '.svg', '.webmanifest'):
            gz = os.path.join(self.cache, h.hexdigest()[:24] + '.gz')
            if not os.path.exists(gz):
                with open(f, 'rb') as r, open(gz + f'.{threading.get_ident()}', 'wb') as w, gzip.GzipFile(fileobj=w, mode='wb', compresslevel=6, mtime=0, filename='') as z: shutil.copyfileobj(r, z, 1 << 20)
                os.replace(gz + f'.{threading.get_ident()}', gz)
        with self.lock: self.info[k] = ('"%s"' % h.hexdigest()[:16], gz)
        return self.info[k]

    def handle(self, h):
        t0 = time.time(); path = h.path.split('?')[0]; sent = 0; status = 0
        entry = {'t': t0, 'path': path, 'status': 0, 'bytes': 0, 'ms': 0}
        with self.lock: self.log.append(entry)
        try:
            if self.latency: time.sleep(self.latency / 1000)
            if self.down: h.close_connection = True; h.connection.close(); return
            for rx, act in list(self.rules):
                if rx.search(path):
                    r = act(path)
                    if r == 'drop': h.close_connection = True; h.connection.close(); return
                    if isinstance(r, (int, float)): time.sleep(r)
                    elif r is not None:
                        status, body = r; h.send_response(status); h.send_header('Content-Type', TYPES.get(os.path.splitext(path)[1], 'text/html')); h.send_header('Content-Length', str(len(body))); h.end_headers(); h.wfile.write(body); sent = len(body); return
            f = os.path.abspath(os.path.join(self.root, path.lstrip('/')))
            if path.endswith('/'): f = os.path.join(f, 'index.html')
            if not (f + os.sep).startswith(self.root + os.sep) or not os.path.isfile(f):
                status = 404; h.send_response(404); h.send_header('Content-Length', '9'); h.end_headers(); h.wfile.write(b'not found'); sent = 9; return
            etag, gz = self.file(f); use = gz if gz and 'gzip' in h.headers.get('Accept-Encoding', '') else None
            common = [('ETag', etag), ('Cache-Control', f'max-age={self.max_age}'), ('Vary', 'Accept-Encoding')]
            if h.headers.get('If-None-Match') == etag:
                status = 304; h.send_response(304); [h.send_header(*x) for x in common]; h.end_headers(); sent = 200; return
            status = 200; h.send_response(200); [h.send_header(*x) for x in common]; h.send_header('Content-Type', TYPES.get(os.path.splitext(f)[1], 'application/octet-stream'))
            if use: h.send_header('Content-Encoding', 'gzip')
            h.send_header('Content-Length', str(os.path.getsize(use or f))); h.end_headers()
            step = 8192 if self.kbps else 1 << 20
            with open(use or f, 'rb') as r:
                while True:
                    b = r.read(step)
                    if not b: break
                    self.pace(len(b)); h.wfile.write(b); sent += len(b)
        except (BrokenPipeError, ConnectionResetError, OSError): status = status or -1; h.close_connection = True
        finally: entry.update(status=status, bytes=sent, ms=round((time.time() - t0) * 1000))

    def pace(self, n):
        """مزلاج واحد للسرعة تتقاسمه كل الاتصالات، كشبكة الهاتف"""
        if not self.kbps: return
        with self.lock:
            now = time.time(); self.clock = max(self.clock, now) + n * 8 / (self.kbps * 1000); wait = self.clock - now
        if wait > 0: time.sleep(wait)

    def since(self, i, only=None):
        """ملخص الطلبات منذ الموضع i من السجل: عددها وحجمها، وما خصّ بيانات الموسوعة منها"""
        with self.lock: rows = [dict(e) for e in self.log[i:]]
        data = [e for e in rows if e['path'].startswith('/hadith/')]
        return {'requests': len(rows), 'kb': round(sum(e['bytes'] for e in rows) / 1024, 1), 'data_requests': len(data), 'data_kb': round(sum(e['bytes'] for e in data) / 1024, 1)}

    def quiet(self, seconds=4, timeout=600):
        """ينتظر حتى تهدأ الطلبات (اكتمال الحفظ في الخلفية)"""
        end = time.time() + timeout
        while time.time() < end:
            with self.lock: last = max([e['t'] + e['ms'] / 1000 for e in self.log] or [0]); busy = any(e['ms'] == 0 and time.time() - e['t'] > .5 and e['status'] == 0 for e in self.log[-12:])
            if not busy and time.time() - last > seconds: return True
            time.sleep(.3)
        return False
