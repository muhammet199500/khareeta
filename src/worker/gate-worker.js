// بوابة الرموز على الخادم (Cloudflare Worker)
// تقف أمام tevhidim.com وتعرض صفحة الرمز، ثم تمرّر الصفحات من GitHub Pages بعد التحقق.
// الرموز لا تُكتب هنا: الخادم يقارن بصمة SHA-256 مع الملح نفسيهما المستعملين في gate.json،
// فيعمل بالرموز الحالية دون إعادة توزيعها.
//
// متغيرات البيئة (تُضبط في لوحة Cloudflare، لا في الكود):
//   GATE_SALT      ملح gate.json نفسه
//   GATE_KEYS      JSON لكائن {"k01": "بصمة", ...} منسوخ من gate.json (حذف مفتاح = إلغاء رمز فورًا)
//   COOKIE_SECRET  سرّ عشوائي طويل (secret) لتوقيع الجلسات
//   GATE_ON        "false" لتعطيل البوابة مؤقتًا

const ORIGIN = 'https://muhammet199500.github.io/khareeta';
const FREE = new Set(['/privacy.html', '/404.html']);
const COOKIE = 'tvh';
const DAYS = 30;
const enc = new TextEncoder();

const hex = (buf) => [...new Uint8Array(buf)].map((x) => x.toString(16).padStart(2, '0')).join('');
const sha256Hex = async (s) => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));
async function hmacHex(secret, s) {
  const key = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', key, enc.encode(s)));
}
const normalize = (c) => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
const keysOf = (env) => JSON.parse(env.GATE_KEYS || '{}');

function getCookie(req, name) {
  const m = (req.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)'));
  return m ? m[1] : null;
}

async function isAuthorized(env, req) {
  const v = getCookie(req, COOKIE);
  if (!v) return false;
  const [kid, exp, sig] = v.split('.');
  if (!kid || !exp || !sig) return false;
  if (!(kid in keysOf(env))) return false;       // رمز محذوف = دخول مرفوض فورًا
  if (Date.now() > Number(exp)) return false;
  return (await hmacHex(env.COOKIE_SECRET, `${kid}.${exp}`)) === sig;
}

const T = {
  ar: { t: 'الدخول برمز', n: 'الموقع الآن في مرحلة تجريبية لعدد محدود من الأشخاص. اكتب الرمز الذي أُعطيته.', p: 'مثال: AB12-CD34', b: 'دخول', e: 'الرمز غير صحيح. تأكد منه وأعد المحاولة.' },
  tr: { t: 'Kodla giriş', n: 'Site şu an sınırlı sayıda kişi için deneme aşamasındadır. Size verilen kodu yazın.', p: 'Örnek: AB12-CD34', b: 'Giriş', e: 'Kod geçersiz. Kontrol edip tekrar deneyin.' },
};
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function gatePage(error, next = '/') {
  const block = (l) => `<section lang="${l}"${l === 'ar' ? ' dir="rtl"' : ''}><h1>${T[l].t}</h1><p>${T[l].n}</p></section>`;
  return `<!doctype html><html lang="ar"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>وتواصوا بالحق</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0F2E2A;color:#F7F3EA;font-family:system-ui,sans-serif;padding:24px}
.box{width:min(380px,100%);text-align:center}h1{font-family:serif;color:#D9B26A;font-size:1.6em;margin:0 0 8px}
p{line-height:1.8;opacity:.9}section+section{margin-top:18px;border-top:1px solid #2b5a53;padding-top:18px;opacity:.8}
input{width:100%;box-sizing:border-box;font:600 1.25em/1 system-ui;letter-spacing:.12em;text-align:center;direction:ltr;text-transform:uppercase;padding:14px;border-radius:12px;border:1px solid #D9B26A;background:#F7F3EA;color:#0F2E2A;margin-top:14px}
button{margin-top:12px;width:100%;padding:13px;border:0;border-radius:12px;background:#D9B26A;color:#0F2E2A;font:700 1.05em system-ui;cursor:pointer}
.err{color:#F2B8A8;min-height:1.6em;margin:10px 0 0}</style></head><body><main class="box">
<form method="post" action="/__gate" autocomplete="off">
<input type="hidden" name="next" value="${esc(next)}">
<input name="c" aria-label="${T.ar.t}" placeholder="${esc(T.ar.p)}" autocapitalize="characters" spellcheck="false">
<button type="submit">${T.ar.b}</button>
<p class="err" aria-live="polite">${error ? esc(T.ar.e) : ''}</p></form>
${block('ar')}${block('tr')}</main></body></html>`;
}

const html = (body, status = 200) =>
  new Response(body, { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });

async function handleGate(req, env) {
  const form = await req.formData();
  const next = String(form.get('next') || '/');
  const safeNext = next.startsWith('/') && !next.startsWith('//') ? next : '/';
  const code = normalize(form.get('c'));
  const keys = keysOf(env);
  const h = await sha256Hex(`${env.GATE_SALT}:${code}`);
  const kid = Object.keys(keys).find((k) => keys[k] === h);
  if (!kid) return html(gatePage(true, safeNext), 401);
  const exp = Date.now() + DAYS * 86400000;
  const sig = await hmacHex(env.COOKIE_SECRET, `${kid}.${exp}`);
  return new Response(null, {
    status: 303,
    headers: {
      Location: safeNext,
      'Set-Cookie': `${COOKIE}=${kid}.${exp}.${sig}; Path=/; Max-Age=${DAYS * 86400}; HttpOnly; Secure; SameSite=Lax`,
      'cache-control': 'no-store',
    },
  });
}

async function proxy(req, url) {
  const target = ORIGIN + url.pathname + url.search;
  const r = await fetch(target, { method: 'GET', redirect: 'manual', headers: { accept: req.headers.get('accept') || '*/*' } });
  const headers = new Headers(r.headers);
  headers.delete('set-cookie');
  const loc = headers.get('location');
  if (loc && loc.startsWith(ORIGIN)) headers.set('location', loc.slice(ORIGIN.length) || '/');
  return new Response(r.body, { status: r.status, headers });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'GET' && url.pathname === '/__gate') return html(gatePage(false));
    if (url.pathname === '/__gate' && req.method === 'POST') return handleGate(req, env);

    if (env.GATE_ON === 'false') return proxy(req, url);
    if (FREE.has(url.pathname)) return proxy(req, url);
    if (await isAuthorized(env, req)) return proxy(req, url);

    return html(gatePage(false, url.pathname + url.search));
  },
};
