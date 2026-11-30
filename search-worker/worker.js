// Cloudflare Worker: وسيط بحث آمن لموقع tevhidim.com
// - /api/hadeeth : الموسوعة الميسّرة (HadeethEnc) — عربي/تركي/إنجليزي
// - /api/dorar   : واجهة الدرر السنية الرسمية — معطَّلة حتى يصل التوكن (سرّ DORAR_TOKEN) ويُفعَّل DORAR_ENABLED="true"
// شروط الدرر (dorar.net/api-services/terms): التوكن في الخادم فقط، تخزين مؤقت ≤ 24 ساعة،
// عدم تعديل الحكم أو اختصاره، عدم عرض المتن بلا حكمه، إظهار رابط url قابلًا للنقر، ونسبة النص للدرر،
// وحد 60 طلبًا في الدقيقة للحساب، ومنع السحب الجماعي.
// المخرجات نصوص خام فقط؛ يجب على الواجهة عرضها بـ textContent لا innerHTML.
//
// ارتباطات اختيارية (تُضاف من لوحة Cloudflare عند الجاهزية، والكود يعمل بدونها):
//   CACHE   = Workers KV  → تخزين مؤقت موثوق (واجهة Cache API لا تعمل على نطاق workers.dev)
//   LIMITER = Rate Limiting binding → سقف على طلبات الدرر التي لم تجد نسخة محفوظة

const ALLOWED_ORIGINS = ["https://tevhidim.com", "https://www.tevhidim.com"];
const DORAR_URL = "https://dorar.net/api/v1/hadith/search";
const HADEETH_URL = "https://hadeethenc.com/api/v1/hadeeths/one/";
const TTL_SECONDS = 86400; // 24 ساعة: داخل حد الدرر (24–48)
const MATCH = new Set(["any", "all", "phrase"]);
const LANGS = new Set(["ar", "tr", "en"]);

const DORAR_FIELDS = ["text", "narrator", "muhaddith", "source", "page_or_number", "grade", "takhrij"];

// يأخذ رد الواجهة الرسمية ويُبقي الحقول المعلومة نصًّا كما وردت (بلا تعديل في الحكم).
// لا يُقبل حديث بلا متن أو بلا حكم، لأن الشروط تمنع عرض المتن مجردًا من الحكم.
export function pickDorar(payload) {
  const rows = Array.isArray(payload?.data) ? payload.data : [];
  const out = [];
  for (const r of rows) {
    if (!r || typeof r.text !== "string" || typeof r.grade !== "string" || !r.grade.trim()) continue;
    if (typeof r.url !== "string" || !r.url.startsWith("https://dorar.net/")) continue;
    const item = { url: r.url, degree: Number.isInteger(r.degree) ? r.degree : null };
    for (const f of DORAR_FIELDS) item[f] = typeof r[f] === "string" ? r[f] : "";
    out.push(item);
  }
  return out;
}

export function pickHadeeth(d, lang) {
  if (!d || typeof d !== "object" || !d.id || typeof d.hadeeth !== "string") return null;
  const str = (v) => (typeof v === "string" ? v : "");
  return {
    id: String(d.id),
    lang,
    title: str(d.title),
    hadeeth: str(d.hadeeth),
    attribution: str(d.attribution),
    grade: str(d.grade),
    explanation: str(d.explanation),
    hints: Array.isArray(d.hints) ? d.hints.filter((h) => typeof h === "string").map((h) => h.trim()) : [],
    hadeeth_ar: str(d.hadeeth_ar),
    credit: "HadeethEnc.com",
    source_url: "https://hadeethenc.com",
  };
}

function corsHeaders(origin) {
  const h = { "X-Content-Type-Options": "nosniff", Vary: "Origin" };
  if (ALLOWED_ORIGINS.includes(origin)) {
    h["Access-Control-Allow-Origin"] = origin;
    h["Access-Control-Allow-Methods"] = "GET, OPTIONS";
  }
  return h;
}

function reply(text, status, origin, extra = {}) {
  return new Response(text, {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...corsHeaders(origin), ...extra },
  });
}
const json = (body, status, origin, extra) => reply(JSON.stringify(body), status, origin, extra);

// ---- التخزين المؤقت: المفتاح يُبنى من القيم بعد التحقق فقط، لا من الرابط الخام ----
async function cacheGet(env, key) {
  try {
    if (env.CACHE) return await env.CACHE.get(key);
    const hit = await caches.default.match(new Request(key));
    return hit ? await hit.text() : null;
  } catch {
    return null;
  }
}
function cachePut(env, ctx, key, text) {
  try {
    if (env.CACHE) {
      ctx.waitUntil(env.CACHE.put(key, text, { expirationTtl: TTL_SECONDS }));
    } else {
      const res = new Response(text, { headers: { "Cache-Control": `public, max-age=${TTL_SECONDS}` } });
      ctx.waitUntil(caches.default.put(new Request(key), res));
    }
  } catch {
    /* التخزين اختياري */
  }
}

async function fetchUpstream(url, headers, redirect = "error") {
  try {
    const res = await fetch(url, {
      signal: AbortSignal.timeout(8000),
      redirect, // الافتراضي "error": لا نتبع تحويلًا أبدًا لأي طلب يحمل توكن (حماية التوكن)
      headers: {
        Accept: "application/json",
        "User-Agent": "tevhidim-search/1.0 (+https://tevhidim.com)",
        ...headers,
      },
    });
    return { res };
  } catch (e) {
    return { status: e?.name === "TimeoutError" ? 504 : 502, reason: e?.name === "TimeoutError" ? "timeout" : "fetch_failed", detail: String(e?.message || "").slice(0, 100) };
  }
}

async function handleDorar(url, env, request) {
  const origin = request.headers.get("Origin") || "";
  if (env.DORAR_ENABLED !== "true" || !env.DORAR_TOKEN) return json({ error: "disabled" }, 503, origin);
  if (!ALLOWED_ORIGINS.includes(origin)) return json({ error: "forbidden" }, 403, origin);
  const q = (url.searchParams.get("q") || "").normalize("NFC").replace(/\s+/g, " ").trim();
  const match = url.searchParams.get("match") || "all";
  const limitRaw = url.searchParams.get("limit") || "15";
  const limit = /^\d{1,2}$/.test(limitRaw) ? Number(limitRaw) : NaN;
  if (q.length < 2 || q.length > 200 || !MATCH.has(match) || !(limit >= 1 && limit <= 20)) {
    return json({ error: "bad_params" }, 400, origin);
  }
  const key = `https://cache.local/dorar?q=${encodeURIComponent(q)}&m=${match}&l=${limit}`;
  const hit = await cacheGet(env, key);
  if (hit) return reply(hit, 200, origin);

  // سقف على الطلبات التي ستصل إلى الدرر فعلًا (اختياري حتى يُضاف الارتباط)
  if (env.LIMITER) {
    const ip = request.headers.get("CF-Connecting-IP") || "unknown";
    const [g, p] = await Promise.all([env.LIMITER.limit({ key: "dorar-global" }), env.LIMITER.limit({ key: "ip:" + ip })]);
    if (!g.success || !p.success) return json({ error: "busy" }, 429, origin, { "Retry-After": "30" });
  }

  const api = `${DORAR_URL}?q=${encodeURIComponent(q)}&limit=${limit}&match=${match}&highlight=0`;
  const up = await fetchUpstream(api, { Authorization: `Bearer ${env.DORAR_TOKEN}` });
  if (!up.res) return json({ error: "upstream" }, up.status, origin);
  if (up.res.status === 429) return json({ error: "busy" }, 429, origin, { "Retry-After": "30" });
  if (!up.res.ok) return json({ error: "upstream" }, 502, origin);
  let data;
  try {
    data = await up.res.json();
  } catch {
    return json({ error: "upstream" }, 502, origin);
  }
  const results = pickDorar(data);
  // رد فيه صفوف أُسقطت كلها = غالبًا تغيّر في شكل الرد؛ لا نحفظه ولا نخفيه
  if (Array.isArray(data?.data) && data.data.length > 0 && results.length === 0) {
    return json({ error: "upstream_format" }, 502, origin);
  }
  const text = JSON.stringify({ source: "الدرر السنية", source_url: "https://dorar.net", query: q, results });
  cachePut(env, ctxOf(request), key, text);
  return reply(text, 200, origin);
}

// ctx يُمرَّر عبر WeakMap لتبسيط التواقيع
const ctxs = new WeakMap();
const ctxOf = (request) => ctxs.get(request);

async function handleHadeeth(url, env, request) {
  const origin = request.headers.get("Origin") || "";
  const id = url.searchParams.get("id") || "";
  const lang = url.searchParams.get("lang") || "ar";
  if (!/^[1-9]\d{0,5}$/.test(id) || !LANGS.has(lang)) return json({ error: "bad_params" }, 400, origin);
  const key = `https://cache.local/hadeeth?id=${id}&l=${lang}`;
  const hit = await cacheGet(env, key);
  if (hit) return reply(hit, 200, origin);
  // طلب الأحاديث لا يحمل أي سرّ، فيجوز اتباع تحويل المصدر
  const up = await fetchUpstream(`${HADEETH_URL}?language=${lang}&id=${id}`, {}, "follow");
  if (!up.res) return json({ error: "upstream", reason: up.reason, detail: up.detail }, up.status, origin);
  if (!up.res.ok) return json({ error: "upstream", reason: "status", upstream_status: up.res.status }, 502, origin);
  let data;
  try {
    data = await up.res.json();
  } catch {
    return json({ error: "upstream", reason: "not_json" }, 502, origin);
  }
  const item = pickHadeeth(data, lang);
  if (!item) return json({ error: "not_found" }, 404, origin);
  const text = JSON.stringify(item);
  cachePut(env, ctxOf(request), key, text);
  return reply(text, 200, origin);
}

export default {
  async fetch(request, env, ctx) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: corsHeaders(origin) });
    if (request.method !== "GET") return json({ error: "method" }, 405, origin);
    ctxs.set(request, ctx);
    const url = new URL(request.url);
    try {
      if (url.pathname === "/api/hadeeth") return await handleHadeeth(url, env, request);
      if (url.pathname === "/api/dorar") return await handleDorar(url, env, request);
    } catch {
      return json({ error: "server" }, 500, origin);
    }
    return json({ error: "not_found" }, 404, origin);
  },
};
