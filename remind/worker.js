/* وتواصوا بالحق · daily-task reminders (Cloudflare Worker)
 *
 * The site (GitHub Pages) asks the student's permission, then sends the browser's push subscription here.
 * Every hour, for every subscribed device, the worker looks at the device's own clock: at 10, 12, 14 … 22
 * (local time) it sends a reminder if today has a task and the student has not pressed «I finished» yet.
 *
 * No names, no accounts: a device is known only by a random id. Nothing else about the student is kept.
 * The push carries no text; the site's service worker reads today's task from tasks.json and shows it.
 *
 * Storage (KV, binding REMIND):
 *   vapid           → the key pair used to sign pushes (made once, never leaves Cloudflare)
 *   s:<id>          → value: the push subscription; metadata: { tz, lang, done: 'YYYY-MM-DD' | '' }
 *   batch           → { at, after }: where the next run continues, written only when one run is not enough
 *
 * Batches: Cloudflare's free plan allows 50 outside requests and 10 ms of processing per run. So the run at minute 0
 * starts the hour's reminders and sends the first BATCH; if students are left, the following runs of the same hour
 * (every EVERY minutes) continue after the last device. Each device still gets one reminder per listed hour.
 * Room for 20 × 45 = 900 students an hour. Test: node --test remind/worker.test.mjs
 *
 * Going back to the older version: revert the commit, so that code and schedule go back together. Never use only
 * Cloudflare's «Rollback» button: it leaves the schedule, and the older code would then send 20 reminders an hour.
 */
const SITE = 'https://tevhidim.com/';
const ORIGINS = ['https://tevhidim.com', 'https://www.tevhidim.com', 'https://muhammet199500.github.io'];
const HOURS = [10, 12, 14, 16, 18, 20, 22];          // reminder hours, on the student's clock
const EVERY = 3;                                     // minutes between runs: the same as «crons» in wrangler.toml
const BATCH = 45;                                    // devices per run (below the 50 of the free plan)
const LANES = 5;                                     // pushes on the way at the same time (Cloudflare allows 6)
const PUSH_WAIT = 8000;                              // a push service that does not answer is left after 8 seconds

const cors = origin => ({
  'Access-Control-Allow-Origin': ORIGINS.includes(origin) || /^http:\/\/localhost(:\d+)?$/.test(origin || '') ? origin : ORIGINS[0],
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Access-Control-Max-Age': '86400',
});
const json = (obj, origin, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json', ...cors(origin) } });

const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const b64uText = s => b64u(new TextEncoder().encode(s));

async function vapid(env) {
  let v = await env.REMIND.get('vapid', 'json');
  if (!v) {
    const kp = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
    const jwk = await crypto.subtle.exportKey('jwk', kp.privateKey);
    const raw = await crypto.subtle.exportKey('raw', kp.publicKey);
    v = { jwk, pub: b64u(raw) };
    await env.REMIND.put('vapid', JSON.stringify(v));
  }
  return v;
}

async function vapidHeader(v, endpoint) {
  const aud = new URL(endpoint).origin;
  const head = b64uText(JSON.stringify({ typ: 'JWT', alg: 'ES256' }));
  const body = b64uText(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: 'mailto:muhammet199500@users.noreply.github.com' }));
  const key = await crypto.subtle.importKey('jwk', v.jwk, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(head + '.' + body));
  return `vapid t=${head}.${body}.${b64u(sig)}, k=${v.pub}`;
}

/* local date "YYYY-MM-DD" and hour (0–23) in a time zone */
function localNow(tz, now = new Date()) {
  let parts;
  try { parts = new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23' }).formatToParts(now); }
  catch (e) { parts = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23' }).formatToParts(now); }
  const g = t => parts.find(p => p.type === t).value;
  return { date: `${g('year')}-${g('month')}-${g('day')}`, hour: +g('hour') % 24 };
}

/* the days that have homework. task-dates.json holds the dates and nothing else, so it stays public when the lessons
 * are behind the students' accounts (tasks.json then answers 401); a site built before it has only tasks.json */
async function taskDates() {
  const read = async f => { const r = await fetch(SITE + f, { cf: { cacheTtl: 300 } }); return r.ok ? r.json() : null; };
  const list = await read('task-dates.json').catch(() => null);
  if (Array.isArray(list)) return new Set(list);
  const d = await read('tasks.json').catch(() => null);
  if (!d) console.warn('remind: the homework dates could not be read; no reminders this hour');
  return new Set(((d && d.weeks) || []).flatMap(w => (w.days || []).map(x => x.date)));
}

async function remindAll(env, now = new Date()) {
  const start = new Date(now); start.setUTCMinutes(0, 0, 0);
  const minute = d => d.toISOString().slice(0, 16);
  let after = '';
  if (now.getUTCMinutes()) {                         // not the first run of the hour: only if the run before left students
    const b = await env.REMIND.get('batch', 'json');
    if (!b || b.at !== minute(now)) return { sent: 0 };
    after = b.after;
  }

  const clocks = new Map();                          // one clock per time zone, not one per device
  const local = tz => clocks.get(tz) || clocks.set(tz, localNow(tz, start)).get(tz);
  let due = [], cursor;
  do {
    const page = await env.REMIND.list({ prefix: 's:', cursor });
    cursor = page.list_complete ? null : page.cursor;
    for (const k of page.keys) {
      const m = k.metadata || {}, { date, hour } = local(m.tz);
      if (k.name > after && HOURS.includes(hour) && m.done !== date) due.push({ name: k.name, date });
    }
  } while (cursor);
  if (!due.length) return { sent: 0 };
  const dates = await taskDates();
  due = due.filter(d => dates.has(d.date));

  const batch = due.slice(0, BATCH);
  /* the note is good for the next run only, so a note that could not be replaced never repeats a reminder;
     it is written before sending: if this run is cut off, the next one still goes on */
  if (due.length > BATCH) {
    try { await env.REMIND.put('batch', JSON.stringify({ at: minute(new Date(+now + EVERY * 60000)), after: batch.at(-1).name })); }
    catch (e) { console.warn('remind: the next batch could not be noted', e.message); }
  }
  const v = batch.length ? await vapid(env) : null, signed = new Map();
  let sent = 0, removed = 0, failed = 0, i = 0;
  const one = async ({ name }) => {
    const sub = await env.REMIND.get(name, 'json');
    if (!sub || !sub.endpoint) return;
    const aud = new URL(sub.endpoint).origin;        // one signature per push service, not one per device
    if (!signed.has(aud)) signed.set(aud, vapidHeader(v, sub.endpoint));
    const stop = new AbortController(), timer = setTimeout(() => stop.abort(), PUSH_WAIT);
    let res;
    /* high: the reminder is for this very hour. A push service may hold a «normal» message until a sleeping phone wakes
       (RFC 8030 §5.3; Firebase says so of Android's Doze), and this one is dropped after an hour (TTL) */
    try { res = await fetch(sub.endpoint, { method: 'POST', signal: stop.signal, headers: { TTL: '3600', Urgency: 'high', 'Content-Length': '0', Authorization: await signed.get(aud) } }); }
    finally { clearTimeout(timer); }
    if (res.body) await res.body.cancel();
    if (res.status === 404 || res.status === 410) { await env.REMIND.delete(name); removed++; }
    else if (res.ok) sent++;   // no write here: the free plan allows 1,000 writes a day, kept for «I finished» presses
    else failed++;
  };
  /* one device's trouble (its push service is down, silent, or refuses) never stops the others */
  const lane = async () => { while (i < batch.length) { try { await one(batch[i++]); } catch (e) { failed++; } } };
  await Promise.all(Array.from({ length: LANES }, lane));
  if (failed) console.warn(`remind: ${failed} of ${batch.length} not delivered`);
  return { sent, removed, failed, left: due.length - batch.length };
}

/* test push (for the owner only): same empty push as the daily reminders, sent at once to one device */
async function sendPush(v, sub) {
  return fetch(sub.endpoint, { method: 'POST', headers: { TTL: '120', Urgency: 'high', 'Content-Length': '0', Authorization: await vapidHeader(v, sub.endpoint) } });
}
async function sameSecret(a, b) {
  const enc = new TextEncoder();
  const [x, y] = await Promise.all([crypto.subtle.digest('SHA-256', enc.encode(String(a))), crypto.subtle.digest('SHA-256', enc.encode(String(b)))]);
  const p = new Uint8Array(x), q = new Uint8Array(y); let d = 0;
  for (let i = 0; i < p.length; i++) d |= p[i] ^ q[i];
  return d === 0;
}

/* only the browsers' own push services: Google (Chrome, Edge on Android…), Mozilla, Apple, Microsoft */
const PUSH_HOSTS = [/^fcm\.googleapis\.com$/, /^android\.googleapis\.com$/, /(^|\.)push\.services\.mozilla\.com$/, /(^|\.)push\.apple\.com$/, /(^|\.)notify\.windows\.com$/];
const pushHost = e => { try { const u = new URL(e); return u.protocol === 'https:' && PUSH_HOSTS.some(r => r.test(u.hostname)); } catch (x) { return false; } };
const validId = id => typeof id === 'string' && /^[A-Za-z0-9_-]{16,64}$/.test(id);
const validDate = d => typeof d === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(d);

export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin');
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(origin) });
    const url = new URL(req.url);
    if (req.method === 'GET' && url.pathname === '/key') return json({ key: (await vapid(env)).pub }, origin);
    if (req.method === 'GET' && url.pathname === '/') return json({ ok: true, service: 'wt-remind' }, origin);
    if (req.method !== 'POST') return json({ error: 'not found' }, origin, 404);
    let b; try { b = await req.json(); } catch (e) { return json({ error: 'bad json' }, origin, 400); }

    if (url.pathname === '/subscribe') {
      const s = b.subscription;
      if (!s || typeof s.endpoint !== 'string' || !pushHost(s.endpoint) || JSON.stringify(s).length > 4000) return json({ error: 'bad subscription' }, origin, 400);
      const id = validId(b.id) ? b.id : b64u(crypto.getRandomValues(new Uint8Array(18)));
      const old = await env.REMIND.getWithMetadata('s:' + id, 'json'), m = old.metadata || {};
      const meta = { tz: String(b.tz || 'Europe/Istanbul').slice(0, 64), lang: b.lang === 'tr' ? 'tr' : 'ar', done: m.done || '' };
      const value = JSON.stringify({ endpoint: s.endpoint, keys: s.keys || {} });
      /* every device registers again once a week, and all of them on the day this version is published: a device that has
         not changed costs a read, not one of the 1,000 free writes a day */
      if (JSON.stringify(old.value) !== value || m.tz !== meta.tz || m.lang !== meta.lang) await env.REMIND.put('s:' + id, value, { metadata: meta });
      return json({ id }, origin);
    }
    if (url.pathname === '/test') {
      /* the secret word is a Cloudflare secret named TEST_SECRET; it is never in the code or the repo */
      const key = env.TEST_SECRET;
      if (typeof key !== 'string' || key.length < 16) return json({ error: 'not configured' }, origin, 503);
      if (!(await sameSecret(b.secret || '', key))) { await new Promise(r => setTimeout(r, 1500)); return json({ error: 'forbidden' }, origin, 403); }
      if (!validId(b.id)) return json({ error: 'bad id' }, origin, 400);
      const sub = await env.REMIND.get('s:' + b.id, 'json');
      if (!sub || !sub.endpoint) return json({ error: 'unknown id' }, origin, 404);
      const res = await sendPush(await vapid(env), sub);
      if (res.status === 404 || res.status === 410) return json({ error: 'expired' }, origin, 410);
      return json({ ok: res.ok, status: res.status }, origin, res.ok ? 200 : 502);
    }
    if (!validId(b.id)) return json({ error: 'bad id' }, origin, 400);
    const cur = await env.REMIND.getWithMetadata('s:' + b.id, 'json');
    if (url.pathname === '/unsubscribe') { if (cur.value) await env.REMIND.delete('s:' + b.id); return json({ ok: true }, origin); }
    if (!cur.value) return json({ error: 'unknown id' }, origin, 404);
    if (url.pathname === '/done' || url.pathname === '/undone') {
      if (!validDate(b.date)) return json({ error: 'bad date' }, origin, 400);
      const m = cur.metadata || {};
      const done = url.pathname === '/done' ? b.date : (m.done === b.date ? '' : m.done || '');
      if (done !== m.done) await env.REMIND.put('s:' + b.id, JSON.stringify(cur.value), { metadata: { ...m, done } });
      return json({ ok: true }, origin);
    }
    return json({ error: 'not found' }, origin, 404);
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(remindAll(env, new Date(event.scheduledTime)));
  },
};
