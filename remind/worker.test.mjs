/* اختبار خدمة التذكير بلا شبكة وبلا بيانات حقيقية:  node --test remind/worker.test.mjs
 * يشغّل remind/worker.js نفسه على مخزن وهمي ومشتركين اصطناعيين، ويفرض حدود الخطة المجانية في Cloudflare
 * لكل تشغيل: ٥٠ طلبًا خارجيًا، و١٠٠٠ عملية على المخزن، و١٠٠٠ كتابة في اليوم
 * (developers.cloudflare.com/workers/platform/limits و kv/platform/limits، قُرئت في ٢٤ ديسمبر ٢٠٢٦).
 * مواعيد التشغيل تُقرأ من wrangler.toml، فالاختبار يحاكي الساعة كما ستجري فعلًا. */
import test from 'node:test';
import { mock } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const here = new URL('.', import.meta.url);
const code = fs.readFileSync(new URL('worker.js', here), 'utf8');
const worker = (await import('data:text/javascript;base64,' + Buffer.from(code).toString('base64'))).default;
const cron = /crons\s*=\s*\["([^"]+)"/.exec(fs.readFileSync(new URL('../wrangler.toml', here), 'utf8'))[1];
const MINUTES = (() => {
  const m = cron.split(' ')[0];
  if (/^\d+$/.test(m)) return [+m];
  const step = +/^\*\/(\d+)$/.exec(m)[1];
  return Array.from({ length: Math.ceil(60 / step) }, (_, i) => i * step);
})();

const FREE = { external: 50, kv: 1000 };
const DAY = '2026-12-24';

/* مخزن KV وهمي: مرتّب بالاسم كالحقيقي، ويعدّ كل عملية */
function makeKV() {
  const m = new Map(), n = { ops: 0, writes: 0 };
  const op = () => { if (++n.ops > FREE.kv) throw new Error('Too many API requests by single Worker invocation.'); };
  const val = (e, type) => !e ? null : type === 'json' ? JSON.parse(e.value) : e.value;
  return {
    m, n,
    async list({ prefix = '', cursor, limit = 1000 } = {}) {
      op();
      const all = [...m.keys()].filter(k => k.startsWith(prefix) && (!cursor || k > cursor)).sort();
      const page = all.slice(0, limit), more = all.length > limit;
      return { keys: page.map(name => ({ name, metadata: m.get(name).metadata })), list_complete: !more, cursor: more ? page.at(-1) : undefined };
    },
    async get(k, type) { op(); return val(m.get(k), type); },
    async getWithMetadata(k, type) { op(); const e = m.get(k); return { value: val(e, type), metadata: e ? e.metadata : null }; },
    async put(k, value, o = {}) { op(); n.writes++; m.set(k, { value, metadata: o.metadata || null }); },
    async delete(k) { op(); n.writes++; m.delete(k); },
  };
}

/* عالم كامل: مشتركون، وشبكة وهمية، وساعة */
function world({ tasks = [DAY], answer = () => 201, site = 'both' } = {}) {
  const kv = makeKV(), env = { REMIND: kv }, pushes = [], failed = [];
  let external = 0;
  const fetchStub = async (url, init = {}) => {
    url = String(url);
    if (++external > FREE.external) throw new Error('Too many subrequests by single Worker invocation.');
    if (url.endsWith('/task-dates.json')) return site === 'old' ? new Response('Not found', { status: 404 }) : new Response(JSON.stringify(tasks));
    if (url.endsWith('/tasks.json')) return site === 'gated' ? new Response('Unauthorized', { status: 401 }) : new Response(JSON.stringify({ weeks: [{ days: tasks.map(date => ({ date })) }] }));
    const a = await answer(url, init);
    pushes.push({ url, auth: init.headers.Authorization, urgency: init.headers.Urgency, ttl: init.headers.TTL, status: a });
    return new Response(null, { status: a });
  };
  const add = (id, { tz = 'Europe/Istanbul', done = '', host = 'fcm.googleapis.com' } = {}) => {
    const endpoint = `https://${host}/send/${id}`;
    kv.m.set('s:' + id, { value: JSON.stringify({ endpoint, keys: {} }), metadata: { tz, lang: 'ar', done } });
    return endpoint;
  };
  /* كل تشغيلات الخدمة في ساعة واحدة (بتوقيت UTC)، ولكل تشغيل حدوده */
  const hour = async (h, between = () => {}) => {
    for (const min of MINUTES) {
      external = 0; kv.n.ops = 0;
      const jobs = [];
      const at = Date.parse(`${DAY}T${String(h).padStart(2, '0')}:${String(min).padStart(2, '0')}:00Z`);
      await worker.scheduled({ scheduledTime: at }, env, { waitUntil: p => jobs.push(p) });
      for (const r of await Promise.allSettled(jobs)) if (r.status === 'rejected') failed.push(`${h}:${min} ${r.reason.message}`);
      between(min);
    }
  };
  const real = globalThis.fetch; globalThis.fetch = fetchStub;
  return { kv, add, hour, pushes, failed, close: () => { globalThis.fetch = real; } };
}
const id = i => 'synthetic-student-' + String((i * 7919) % 100000).padStart(5, '0');
const times = (w, url) => w.pushes.filter(p => p.url === url).length;

test('٣٠٠ طالب لم يُنهوا واجبهم: يصل كلَّ واحد منهم تذكير واحد في الساعة، ولا يفشل تشغيل', async t => {
  const w = world(); t.after(w.close);
  const urls = Array.from({ length: 300 }, (_, i) => w.add(id(i)));
  await w.hour(7);                                          // العاشرة صباحًا في إسطنبول
  assert.deepEqual(w.failed, []);
  assert.equal(urls.filter(u => times(w, u) === 1).length, 300);
  assert.equal(w.pushes.length, 300);
});

test('ساعة التذكير التالية تبدأ من جديد وتصل إلى الجميع', async t => {
  const w = world(); t.after(w.close);
  const urls = Array.from({ length: 120 }, (_, i) => w.add(id(i)));
  await w.hour(7); await w.hour(8); await w.hour(9);        // ١٠ ثم ١١ (لا تذكير) ثم ١٢ في إسطنبول
  assert.deepEqual(w.failed, []);
  assert.ok(urls.every(u => times(w, u) === 2));
});

test('خدمة إشعار تعطّلت أو لا ترد: بقية الطلاب يصلهم تذكيرهم', async t => {
  mock.timers.enable({ apis: ['setTimeout'] }); t.after(() => mock.timers.reset());
  const w = world({ answer: (url, init) => {
    if (url.includes('push.apple.com')) throw new TypeError('network connection lost');
    // خدمة صامتة: لا تنتهي إلا بإلغاء الطلب، ولو أُلغي قبل أن يبدأ (كما يفعل fetch الحقيقي)
    if (url.includes('notify.windows.com')) return new Promise((_, no) => { const s = init.signal, stop = () => no(new Error('timed out')); if (s) s.aborted ? stop() : s.addEventListener('abort', stop); });
    return 201;
  } }); t.after(w.close);
  w.add('synthetic-00000-breaks', { host: 'web.push.apple.com' });
  w.add('synthetic-00001-silent', { host: 'wns2.notify.windows.com' });
  const urls = Array.from({ length: 20 }, (_, i) => w.add(id(i)));
  let over = false; const run = w.hour(7).then(() => { over = true; });
  for (const end = performance.now() + 5000; !over && performance.now() < end;) { await new Promise(r => setImmediate(r)); mock.timers.tick(1000); }
  assert.ok(over, 'التشغيل بقي معلّقًا ينتظر خدمة لا ترد');
  await run;
  assert.deepEqual(w.failed, []);
  assert.ok(urls.every(u => times(w, u) === 1));
});

test('من ضغط «أنهيت» لا يصله شيء، والاشتراك المنتهي يُحذف ولا يُسقط غيره', async t => {
  const gone = new Set();
  const w = world({ answer: url => gone.has(url) ? 410 : 201 }); t.after(w.close);
  const done = [], due = [];
  for (let i = 0; i < 200; i++) {
    if (i % 10 === 0) done.push(w.add(id(i), { done: DAY }));
    else { const u = w.add(id(i)); if (i % 9 === 0) gone.add(u); else due.push(u); }
  }
  await w.hour(7);
  assert.deepEqual(w.failed, []);
  assert.ok(done.every(u => times(w, u) === 0));
  assert.ok(due.every(u => times(w, u) === 1));
  assert.ok([...gone].every(u => times(w, u) === 1));
  assert.equal([...w.kv.m.keys()].filter(k => k.startsWith('s:')).length, 200 - gone.size);
});

test('اشتراك جديد أو «أنهيت» في أثناء الساعة: لا يتكرر تذكير طالب آخر ولا يسقط', async t => {
  const w = world(); t.after(w.close);
  const urls = Array.from({ length: 160 }, (_, i) => w.add(id(i)));
  let k = 0;
  await w.hour(7, () => { w.add('synthetic-000-new-' + String(k++).padStart(3, '0')); });
  assert.deepEqual(w.failed, []);
  assert.ok(urls.every(u => times(w, u) === 1), 'كل من كان مشتركًا أول الساعة وصله تذكير واحد');
});

test('منطقة زمنية بنصف ساعة: تذكير واحد في الساعة نفسها كما كان', async t => {
  const w = world(); t.after(w.close);
  const urls = Array.from({ length: 100 }, (_, i) => w.add(id(i), { tz: 'Asia/Kolkata' }));
  for (let h = 3; h <= 7; h++) await w.hour(h);             // من ٨:٣٠ إلى ١٢:٣٠ هناك: ساعتا تذكير (١٠ و١٢)
  assert.deepEqual(w.failed, []);
  assert.ok(urls.every(u => times(w, u) === 2));
});

test('حصة الكتابة المجانية تبقى لضغطات «أنهيت»', async t => {
  const small = world(); t.after(small.close);
  await worker.fetch(new Request('https://x.test/key'), { REMIND: small.kv }); small.kv.n.writes = 0;   // المفتاح يُنشأ مرة واحدة
  for (let i = 0; i < 40; i++) small.add(id(i));
  for (let h = 0; h < 24; h++) await small.hour(h);
  assert.equal(small.kv.n.writes, 0, 'عدد قليل من الطلاب: لا كتابة أبدًا');
  small.close();
  const big = world(); t.after(big.close);
  for (let i = 0; i < 300; i++) big.add(id(i));
  for (let h = 0; h < 24; h++) await big.hour(h);
  assert.deepEqual(big.failed, []);
  assert.equal(big.pushes.length, 300 * 7);
  assert.ok(big.kv.n.writes <= 100, `كتابات اليوم: ${big.kv.n.writes}`);
});

test('هاتف يعيد تسجيل نفسه ولم يتغير فيه شيء: لا يأخذ من حصة الكتابة. وما تغيّر يُحفظ، وما ضاع يعود', async t => {
  const w = world(); t.after(w.close);
  const sub = n => ({ endpoint: 'https://fcm.googleapis.com/fcm/send/' + n, expirationTime: null, keys: { p256dh: 'k', auth: 'a' } });
  const send = (path, body) => worker.fetch(new Request('https://x.test' + path, { method: 'POST', body: JSON.stringify({ id: id(1), ...body }) }), { REMIND: w.kv }).then(r => r.json());
  const register = (n, tz = 'Europe/Istanbul', lang = 'ar') => send('/subscribe', { subscription: sub(n), tz, lang });
  const saved = () => { const e = w.kv.m.get('s:' + id(1)); return [JSON.parse(e.value).endpoint.split('/').at(-1), e.metadata.tz, e.metadata.done]; };
  await register('one'); await send('/done', { date: DAY });
  w.kv.n.writes = 0;
  for (let i = 0; i < 5; i++) assert.deepEqual(await register('one'), { id: id(1) });
  assert.equal(w.kv.n.writes, 0, 'كتابات بلا تغيير');
  assert.deepEqual(saved(), ['one', 'Europe/Istanbul', DAY]);
  await register('two'); assert.deepEqual(saved(), ['two', 'Europe/Istanbul', DAY]);                    // عنوان جديد
  await register('two', 'Asia/Riyadh'); assert.deepEqual(saved(), ['two', 'Asia/Riyadh', DAY]);         // بلد جديد
  await register('two', 'Asia/Riyadh', 'tr'); assert.equal(w.kv.m.get('s:' + id(1)).metadata.lang, 'tr');   // لغة جديدة
  w.kv.m.delete('s:' + id(1)); await register('two', 'Asia/Riyadh'); assert.deepEqual(saved(), ['two', 'Asia/Riyadh', '']);   // سجل ضاع
});

test('المعالجة لا تزيد بعدد الطلاب: توقيع واحد لكل خدمة إشعار، وساعة واحدة لكل منطقة زمنية', async t => {
  const w = world(); t.after(w.close);
  const hosts = ['fcm.googleapis.com', 'updates.push.services.mozilla.com', 'web.push.apple.com'];
  for (let i = 0; i < 300; i++) w.add(id(i), { host: hosts[i % 3], tz: i % 2 ? 'Europe/Istanbul' : 'Europe/Berlin' });
  let signs = 0, clocks = 0;
  const subtle = Object.getPrototypeOf(crypto.subtle), sign = subtle.sign, DTF = Intl.DateTimeFormat;
  subtle.sign = function (...a) { signs++; return sign.apply(this, a); };
  Intl.DateTimeFormat = function (...a) { clocks++; return new DTF(...a); };
  t.after(() => { subtle.sign = sign; Intl.DateTimeFormat = DTF; });
  await w.hour(7);
  const runs = Math.ceil(300 / 2 / 40) + MINUTES.length;     // نصفهم في الساعة العاشرة، والباقي في التاسعة
  assert.ok(signs <= runs * hosts.length, `توقيعات: ${signs}`);
  assert.ok(clocks <= runs * 2, `ساعات: ${clocks}`);
});

test('توقيع كل إشعار صحيح وموجَّه إلى خدمته', async t => {
  const w = world(); t.after(w.close);
  for (const [i, host] of ['fcm.googleapis.com', 'updates.push.services.mozilla.com', 'web.push.apple.com', 'fcm.googleapis.com'].entries()) w.add(id(i), { host });
  await w.hour(7);
  assert.equal(w.pushes.length, 4);
  const { key } = await (await worker.fetch(new Request('https://x.test/key'), { REMIND: w.kv })).json();
  const pub = await crypto.subtle.importKey('raw', Buffer.from(key, 'base64url'), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
  for (const p of w.pushes) {
    const [, jwt, k] = /^vapid t=([^,]+), k=(.+)$/.exec(p.auth);
    const [h, b, s] = jwt.split('.'), claim = JSON.parse(Buffer.from(b, 'base64url'));
    assert.equal(k, key);
    assert.equal(claim.aud, new URL(p.url).origin);
    assert.ok(claim.exp > Date.now() / 1000 && claim.exp <= Date.now() / 1000 + 24 * 3600);
    assert.ok(await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, pub, Buffer.from(s, 'base64url'), Buffer.from(h + '.' + b)));
  }
});

test('التذكير عاجل لأنه لساعته: لا تؤخره خدمة الإشعارات إلى أن يستيقظ الهاتف، ولا تسلّمه بعد ساعته', async t => {
  const w = world(); t.after(w.close); w.add(id(1));
  await w.hour(7);
  assert.deepEqual(w.pushes.map(p => [p.urgency, p.ttl]), [['high', '3600']]);
});

test('يوم بلا واجب: لا إشعار', async t => {
  const w = world({ tasks: ['2026-12-20'] }); t.after(w.close);
  for (let i = 0; i < 60; i++) w.add(id(i));
  await w.hour(7);
  assert.deepEqual([w.failed, w.pushes.length], [[], 0]);
});

test('بعد حماية الدروس بالحسابات يبقى التذكير يعمل: التواريخ في ملف عام صغير لا نص فيه', async t => {
  const w = world({ site: 'gated' }); t.after(w.close);
  const urls = Array.from({ length: 60 }, (_, i) => w.add(id(i)));
  await w.hour(7);
  assert.deepEqual(w.failed, []);
  assert.ok(urls.every(u => times(w, u) === 1));
});

test('موقع لم ينشر ملف التواريخ بعد: تُقرأ من ملف الواجبات كما كانت', async t => {
  const w = world({ site: 'old' }); t.after(w.close);
  const urls = Array.from({ length: 60 }, (_, i) => w.add(id(i)));
  await w.hour(7);
  assert.deepEqual(w.failed, []);
  assert.ok(urls.every(u => times(w, u) === 1));
});
