/* يشغّل sw.js الحقيقي داخل Node بمتصفح وخادم مصنوعين وزمن افتراضي، بلا متصفح ولا شبكة.
   فائدته: عدّ ما ينزّله عامل الخدمة (الطلبات والبايتات) في موقع من 1000 درس خلال ثوانٍ، واختبار سيناريوهات التحديث
   (انقطاع، نشر ملف واحد، بلا إنترنت) اختبارًا ثابت النتيجة. كل الانتظارات زمن افتراضي يقفز، فلا شيء يعتمد على سرعة الجهاز.

       node tests/perf/sw_sim.mjs DIR/site [ar|tr] [أرقام دروس الطالب: 101,3]      يطبع JSON                              */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import zlib from 'node:zlib';
import { createHash } from 'node:crypto';

const TEXT = new Set(['.html', '.js', '.css', '.json', '.svg', '.webmanifest', '.xml', '.txt']);
export const ORIGIN = 'https://sim.test/';
const HEAD = 230;                                   // بايتات رأس الاستجابة تقريبًا (تُحسب على الطالب أيضًا)

/* ---- الخادم: ملفات من مجلد أو من الذاكرة، ويمكن قطعه أو جعله يرسل نسخة قديمة ---- */
export class SimServer {
  constructor(root, files = {}) { this.root = root; this.files = new Map(Object.entries(files)); this.log = []; this.down = false; this.fail = null; this.late = 0; this.gz = new Map(); }   // late: كم يتأخر كل ملف، بالمللي ثانية
  read(p) {
    if (this.files.has(p)) return this.files.get(p);
    if (!this.root) return null;
    const f = path.join(this.root, p);
    return fs.existsSync(f) && fs.statSync(f).isFile() ? fs.readFileSync(f) : null;
  }
  put(p, body) { this.files.set(p, body == null ? null : Buffer.from(body)); }
  wire(p, b) {                                       // حجم الملف على الشبكة بعد الضغط
    if (!TEXT.has(path.extname(p))) return b.length + HEAD;
    const k = p + ':' + b.length + ':' + b.subarray(0, 64).toString('latin1') + b.subarray(-64).toString('latin1');
    if (!this.gz.has(k)) this.gz.set(k, zlib.gzipSync(b, { level: 6 }).length + HEAD);
    return this.gz.get(k);
  }
  mark() { return this.log.length; }
  since(i) { const r = this.log.slice(i); return { requests: r.length, bytes: r.reduce((a, x) => a + x.bytes, 0), paths: r.map(x => x.path) }; }
}

class Hd { constructor(o = {}) { this.m = new Map(Object.entries(o).map(([k, v]) => [k.toLowerCase(), String(v)])); }
  get(k) { return this.m.has(k.toLowerCase()) ? this.m.get(k.toLowerCase()) : null; } set(k, v) { this.m.set(k.toLowerCase(), String(v)); } has(k) { return this.m.has(k.toLowerCase()); } }
class Res {
  constructor(body, init = {}) { this._b = body == null ? Buffer.alloc(0) : typeof body === 'string' ? Buffer.from(body) : Buffer.from(body); this.status = init.status || 200; this.statusText = init.statusText || '';
    this.headers = init.headers instanceof Hd ? init.headers : new Hd(init.headers); this.type = init.type || 'default'; this.redirected = false; this.url = init.url || ''; }
  get ok() { return this.status >= 200 && this.status < 300; }
  clone() { const r = new Res(this._b, { status: this.status, headers: this.headers, type: this.type, url: this.url }); r.redirected = this.redirected; return r; }
  async arrayBuffer() { return this._b.buffer.slice(this._b.byteOffset, this._b.byteOffset + this._b.length); }
  async text() { return this._b.toString('utf8'); }
  async json() { return JSON.parse(this._b.toString('utf8')); }
  async blob() { return this._b; }
  static error() { return new Res('', { status: 0, type: 'error' }); }
}
class Req { constructor(i, o = {}) { const s = typeof i === 'string' ? { url: i } : i; this.url = s.url; this.method = o.method || s.method || 'GET'; this.mode = o.mode || s.mode || 'cors'; this.cache = o.cache || s.cache || 'default'; this.headers = s.headers || new Hd(); } }

class SimCache {
  constructor(quota) { this.m = new Map(); this.q = quota; }
  static k(r) { return typeof r === 'string' ? new URL(r, ORIGIN).href : r.url; }
  async match(r) { const x = this.m.get(SimCache.k(r)); return x ? x.clone() : undefined; }
  async put(r, res) { if (this.q.full) throw new Error('QuotaExceededError'); this.m.set(SimCache.k(r), res.clone()); }
  async delete(r) { return this.m.delete(SimCache.k(r)); }
  async keys() { return [...this.m.keys()].map(url => new Req(url)); }
}

/* ---- هاتف طالب واحد: مخازنه تبقى بين الزيارات، وعامل الخدمة فيه يتحدّث كما في المتصفح ---- */
export class SimBrowser {
  constructor(server, { start = Date.UTC(2026, 11, 24, 9) } = {}) {
    this.server = server; this.now = start; this.timers = []; this.seq = 0; this.stores = new Map(); this.quota = { full: false };
    this.active = null; this.installError = null; this.notes = []; this.saveData = false;
  }
  /* الزمن الافتراضي: عندما لا يبقى عمل، نقفز إلى أقرب مؤقّت */
  timer(fn, ms = 0) { const t = { at: this.now + Math.max(0, +ms || 0), n: ++this.seq, fn }; this.timers.push(t); return t.n; }
  async run(p, limit = 48 * 3600e3) {
    let done = false, val, err; Promise.resolve(p).then(v => { done = true; val = v; }, e => { done = true; err = e; });
    const end = this.now + limit;
    for (;;) {
      await new Promise(r => setImmediate(r));
      if (done) break;
      if (!this.timers.length) { await new Promise(r => setImmediate(r)); if (done) break; if (!this.timers.length) throw new Error('توقّف: لا مؤقّت ولا نتيجة'); }
      this.step(); if (this.now > end) throw new Error('تجاوز الزمن الافتراضي');
    }
    if (err) throw err; return val;
  }
  step() { let b = 0; for (let i = 1; i < this.timers.length; i++) { const x = this.timers[i], y = this.timers[b]; if (x.at < y.at || (x.at === y.at && x.n < y.n)) b = i; } const [t] = this.timers.splice(b, 1); this.now = Math.max(this.now, t.at); t.fn(); }
  async wait(ms) { await this.run(new Promise(r => this.timer(r, ms))); }

  fetch(input, opts = {}, from = 'sw') {
    const r = new Req(input, opts), u = new URL(r.url, ORIGIN);
    return new Promise((ok, no) => this.timer(() => {
      const p = decodeURIComponent(u.pathname.slice(1)) || 'index.html';
      if (u.origin + '/' !== ORIGIN || this.server.down || (this.server.fail && this.server.fail(p))) { this.server.log.push({ path: p, bytes: 0, from, failed: true }); return no(new TypeError('Failed to fetch')); }
      const b = this.server.read(p);
      this.server.log.push({ path: p, bytes: b ? this.server.wire(p, b) : HEAD, from });
      ok(new Res(b || 'not found', { status: b ? 200 : 404, type: 'basic', url: u.href, headers: { 'Content-Type': /\.html$/.test(p) ? 'text/html' : 'application/octet-stream' } }));
    }, this.server.late || 40));
  }

  worker(code) {
    const self_ = this, on = {}, sw = { on, code, state: 'parsed' };
    const reg = { scope: ORIGIN, get installing() { return self_.installing || null; }, get waiting() { return null; }, showNotification: async (t, o) => { self_.notes.push({ t, ...o }); }, getNotifications: async () => [] };
    const g = {
      console, URL, Uint8Array, Array, Object, Promise, JSON, Math, String, RegExp, Error, TypeError, Set, Map, Intl, isNaN, parseInt, parseFloat, decodeURIComponent, encodeURIComponent,
      Response: Res, Request: Req, Headers: Hd,
      Date: class extends Date { constructor(...a) { a.length ? super(...a) : super(self_.now); } static now() { return self_.now; } },
      setTimeout: (f, ms) => self_.timer(f, ms), clearTimeout: n => { self_.timers = self_.timers.filter(t => t.n !== n); },
      fetch: (i, o) => self_.fetch(i, o),
      crypto: { subtle: { digest: async (_a, buf) => { const h = createHash('sha256').update(Buffer.from(buf)).digest(); return h.buffer.slice(h.byteOffset, h.byteOffset + h.length); } } },
      caches: { open: async n => { if (!self_.stores.has(n)) self_.stores.set(n, new SimCache(self_.quota)); return self_.stores.get(n); }, keys: async () => [...self_.stores.keys()], delete: async n => self_.stores.delete(n) },
      location: { origin: ORIGIN.slice(0, -1) }, registration: reg, clients: { claim: async () => { self_.claimed = true; }, matchAll: async () => [], openWindow: async () => null }, skipWaiting: async () => {},
      addEventListener: (t, f) => { (on[t] = on[t] || []).push(f); },
    };
    g.self = g; vm.createContext(g); vm.runInContext(code + '\n;self.__peek = { REV, CORE, VERSION, DATA };', g, { filename: 'sw.js' });
    sw.peek = g.__peek; sw.global = g; return sw;
  }
  fire(sw, type, ev = {}) {
    const waits = []; const e = { ...ev, waitUntil: p => waits.push(Promise.resolve(p)), respondWith(r) { this.answer = Promise.resolve(r); } };
    (sw.on[type] || []).forEach(f => f(e));
    return { e, settled: () => Promise.all(waits.map(p => p.then(v => [1, v], x => [0, x]))) };
  }

  /* ما يفعله المتصفح عند register(): يجلب sw.js، فإن تغيّر ثبّته ثم فعّله؛ والتثبيت الفاشل يُبقي النسخة السابقة */
  async register() {
    if (this.server.down) return false;
    const b = this.server.read('sw.js'); this.server.log.push({ path: 'sw.js', bytes: this.active && this.active.code === b.toString() ? HEAD : this.server.wire('sw.js', b), from: 'browser' });
    if (this.active && this.active.code === b.toString()) return false;
    const sw = this.worker(b.toString()); this.installing = sw; this.installError = null;
    const inst = await this.run(this.fire(sw, 'install').settled()); this.installing = null;
    const bad = inst.find(x => !x[0]); if (bad) { this.installError = bad[1]; return false; }
    this.active = sw; await this.run(this.fire(sw, 'activate').settled()); return true;
  }
  /* طلب من صفحة: يمرّ بعامل الخدمة إن وُجد */
  async get(p, { nav = /\.html$|\/$|^$/.test(p), cache = 'default', range } = {}) {
    const url = ORIGIN + p, req = new Req(url, { mode: nav ? 'navigate' : 'no-cors', cache }); if (range) req.headers.set('range', range);
    if (!this.active) return this.run(this.fetch(url, {}, 'page'));
    const { e, settled } = this.fire(this.active, 'fetch', { request: req });
    if (!e.answer) return this.run(this.fetch(url, {}, 'page'));
    const r = await this.run(e.answer); await this.run(settled()); return r;
  }
  /* رسالة «احفظ الباقي» كما ترسلها الصفحة بعد ثوانٍ من فتحها. first: دروس الطالب (آخر درس فتحه أولًا)؛ والصفحات القديمة لا ترسلها */
  async warm(lang, first) {
    const { settled } = this.fire(this.active, 'message', { data: { type: 'warm', lang, ...(first ? { first } : {}) } });
    await this.run(settled());
  }
  saved(name = 'wt-files') { const s = this.stores.get(name); return s ? [...s.m.keys()].map(u => decodeURIComponent(new URL(u).pathname.slice(1))).sort() : []; }
  storage() { let n = 0; for (const s of this.stores.values()) for (const r of s.m.values()) n += r._b.length; return n; }
}

/* أول زيارة كاملة: التثبيت ثم الحفظ الهادئ حتى ينتهي */
export async function firstVisit(root, lang = 'ar', first = []) {
  const s = new SimServer(root), b = new SimBrowser(s);
  await b.register(); const inst = s.since(0);
  const i = s.mark(), t = b.now; await b.warm(lang, first); const w = s.since(i);
  const j = s.mark(); await b.warm(lang, first); const again = s.since(j);      // مرة ثانية: لا يجوز أن يُنزَّل شيء
  return { lang, install: { requests: inst.requests, bytes: inst.bytes }, background: { requests: w.requests, bytes: w.bytes, pages: w.paths.filter(p => p.endsWith('.html')).length, minutes: +((b.now - t) / 60000).toFixed(1) },
    again: again.requests, savedFiles: b.saved().length, storageBytes: b.storage(), knownFiles: Object.keys(b.active.peek.REV).length };
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(new URL(import.meta.url).pathname)) {
  const [root, lang, first = ''] = process.argv.slice(2);
  const out = []; for (const l of lang ? [lang] : ['ar', 'tr']) out.push(await firstVisit(root, l, first.split(',').map(Number).filter(Boolean)));
  console.log(JSON.stringify(out));
}
