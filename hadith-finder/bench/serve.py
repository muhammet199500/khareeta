#!/usr/bin/env python3
"""خادم اختبار محلي يحاكي النشر: يضغط gzip (أو يعطي الملف خامًا بحسب Accept-Encoding)، ويضع ترويسات تخزين مؤقت:
ملفات البيانات المسمّاة بالإصدار: max-age سنة + immutable؛ manifest.json وindex.html: no-cache مع ETag.
تنبيه: هذا ليس GitHub Pages؛ ضغطه وترويساته الفعلية لم تُقَس هنا.
  python3 serve.py --dir D [--port 8765] [--no-gzip] [--delay-ms N]
"""
import argparse, gzip, hashlib, http.server, os, re, socketserver, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True)
ap.add_argument("--port", type=int, default=8765)
ap.add_argument("--no-gzip", action="store_true")
ap.add_argument("--delay-ms", type=int, default=0)
A = ap.parse_args()
ROOT = os.path.abspath(A.dir)
CACHE = {}
CT = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8", ".js": "text/javascript; charset=utf-8"}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            p = "/index.html"
        f = os.path.abspath(os.path.join(ROOT, p.lstrip("/")))
        if not f.startswith(ROOT + os.sep) or not os.path.isfile(f):
            self.send_response(404); self.end_headers(); return
        if A.delay_ms:
            time.sleep(A.delay_ms / 1000)
        raw = open(f, "rb").read()
        ext = os.path.splitext(f)[1]
        body, enc = raw, None
        if not A.no_gzip and "gzip" in self.headers.get("Accept-Encoding", ""):
            body = CACHE.get(f) or CACHE.setdefault(f, gzip.compress(raw, 6, mtime=0)); enc = "gzip"
        etag = '"%s"' % hashlib.sha256(raw).hexdigest()[:16]
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304); self.send_header("ETag", etag); self.end_headers(); return
        self.send_response(200)
        self.send_header("Content-Type", CT.get(ext, "application/octet-stream"))
        if enc: self.send_header("Content-Encoding", enc)
        self.send_header("Vary", "Accept-Encoding")
        self.send_header("ETag", etag)
        self.send_header("Cache-Control", "public, max-age=31536000, immutable" if re.search(r"hadith-(ar|tr)\.v[\d.]+\.json$", f) else "no-cache")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try: self.wfile.write(body)
        except BrokenPipeError: pass


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    S(("127.0.0.1", A.port), H).serve_forever()
