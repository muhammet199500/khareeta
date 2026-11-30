import test from "node:test";
import assert from "node:assert/strict";
import worker, { pickDorar, pickHadeeth } from "./worker.js";

// شكل الرد مأخوذ من صفحة الدرر الرسمية (dorar.net/api-services/hadith) مع حالات فاسدة للتجربة.
const OFFICIAL = {
  meta: { query: "النية", in: "hadith", limit: 3, returned: 3 },
  data: [
    {
      id: "45wXAdej", text: "إنما الأعمال بالنيات، وإنما لكل امرئ ما نوى…", narrator: "عمر بن الخطاب",
      muhaddith: "البخاري", source: "صحيح البخاري", page_or_number: "1", grade: "[صحيح]", degree: 1,
      takhrij: "أخرجه أبو داود (2201)", url: "https://dorar.net/h/45wXAdej",
      services: { sharh: "https://dorar.net/hadith/sharh/3429" }, includes: ["osoul"],
    },
    { id: "x", text: "متن بلا حكم", narrator: "ر", url: "https://dorar.net/h/x" },
    { id: "y", text: "رابط غريب", grade: "[صحيح]", url: "https://evil.example/h/y" },
  ],
};

test("pickDorar يُبقي الحقول كما وردت ويسقط ما بلا حكم أو برابط غريب", () => {
  const r = pickDorar(OFFICIAL);
  assert.equal(r.length, 1);
  assert.equal(r[0].grade, "[صحيح]");
  assert.equal(r[0].text, "إنما الأعمال بالنيات، وإنما لكل امرئ ما نوى…");
  assert.equal(r[0].url, "https://dorar.net/h/45wXAdej");
  assert.equal(r[0].services, undefined);
  assert.equal(r[0].id, undefined);
});

test("مدخلات فاسدة لا تُسقط الدالة", () => {
  for (const bad of [undefined, null, "", {}, { data: "x" }, { data: [null, 5, {}] }]) assert.deepEqual(pickDorar(bad), []);
});

test("pickHadeeth يقبل الصحيح ويرفض الفاسد", () => {
  const ok = pickHadeeth({ id: "2962", title: "ت", hadeeth: "ح", grade: "Sahih Hadis", hints: ["a", 5, "b"], extra: "x" }, "tr");
  assert.equal(ok.id, "2962");
  assert.deepEqual(ok.hints, ["a", "b"]);
  assert.equal(ok.extra, undefined);
  assert.equal(ok.credit, "HadeethEnc.com");
  assert.equal(pickHadeeth({}, "tr"), null);
  assert.equal(pickHadeeth(null, "tr"), null);
});

function setup(fetchImpl) {
  const store = new Map();
  globalThis.caches = { default: { match: async (k) => store.get(k.url)?.clone(), put: async (k, v) => void store.set(k.url, v) } };
  globalThis.fetch = fetchImpl;
  return { waitUntil: (p) => p };
}
const req = (path, origin = "https://tevhidim.com") =>
  new Request("https://w.example" + path, { headers: origin ? { Origin: origin } : {} });
const ON = { DORAR_ENABLED: "true", DORAR_TOKEN: "test-token" };

test("الدرر معطّلة افتراضيًا أو بلا توكن (503) ولا تتصل بالخارج", async () => {
  let called = false;
  const ctx = setup(async () => ((called = true), new Response("{}")));
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), {}, ctx)).status, 503);
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), { DORAR_ENABLED: "true" }, ctx)).status, 503);
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), { DORAR_TOKEN: "t" }, ctx)).status, 503);
  assert.equal(called, false);
});

test("الدرر: توكن في الترويسة، معاملات صحيحة، كاش، CORS لكل أصل", async () => {
  let calls = 0, seen;
  const ctx = setup(async (u, init) => {
    calls++; seen = { u: String(u), auth: init.headers.Authorization };
    return new Response(JSON.stringify(OFFICIAL));
  });
  const a = await worker.fetch(req("/api/dorar?q=النية&limit=3"), ON, ctx);
  assert.equal(a.status, 200);
  assert.equal(seen.auth, "Bearer test-token");
  assert.ok(seen.u.startsWith("https://dorar.net/api/v1/hadith/search?q=%D8%A7%D9%84%D9%86%D9%8A%D8%A9&limit=3&match=all&highlight=0"));
  assert.equal(a.headers.get("Access-Control-Allow-Origin"), "https://tevhidim.com");
  const body = await a.json();
  assert.equal(body.results.length, 1);
  assert.equal(JSON.stringify(body).includes("test-token"), false);
  // أصل غريب: مرفوض ولا يصل إلى الدرر
  const evil = await worker.fetch(req("/api/dorar?q=النية&limit=3", "https://evil.example"), ON, ctx);
  assert.equal(evil.status, 403);
  assert.equal(evil.headers.get("Access-Control-Allow-Origin"), null);
  // معاملات زائدة أو صيغ مختلفة للقيمة نفسها لا تتجاوز الكاش
  for (const v of ["/api/dorar?q=النية&limit=3&x=1", "/api/dorar?limit=3&q=النية", "/api/dorar?q=%20النية%20&limit=03", "/api/dorar?q=النية&limit=3&x=2"]) {
    const r = await worker.fetch(req(v), ON, ctx);
    assert.equal(r.status, 200, v);
  }
  assert.equal(calls, 1);
});

test("مع KV: يُستخدم بدل Cache API ويُحفظ 24 ساعة", async () => {
  const mem = new Map(), puts = [];
  const CACHE = { get: async (k) => mem.get(k) ?? null, put: async (k, v, o) => (mem.set(k, v), puts.push(o)) };
  let calls = 0;
  const ctx = setup(async () => (calls++, new Response(JSON.stringify(OFFICIAL))));
  const env = { ...ON, CACHE };
  await worker.fetch(req("/api/dorar?q=النية"), env, ctx);
  await worker.fetch(req("/api/dorar?q=النية&junk=1"), env, ctx);
  assert.equal(calls, 1);
  assert.deepEqual(puts, [{ expirationTtl: 86400 }]);
});

test("LIMITER: يمنع الطلبات الجديدة عند تجاوز السقف ولا يمنع ما في الكاش", async () => {
  let calls = 0;
  const ctx = setup(async () => (calls++, new Response(JSON.stringify(OFFICIAL))));
  const LIMITER = { limit: async () => ({ success: false }) };
  const r = await worker.fetch(req("/api/dorar?q=النية"), { ...ON, LIMITER }, ctx);
  assert.equal(r.status, 429);
  assert.equal(r.headers.get("Retry-After"), "30");
  assert.equal(calls, 0);
});

test("مهلة الدرر → 504، وتغيّر الشكل لا يُخزَّن", async () => {
  let ctx = setup(async () => { const e = new Error("t"); e.name = "TimeoutError"; throw e; });
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), ON, ctx)).status, 504);
  ctx = setup(async () => new Response(JSON.stringify({ data: [{ text: "x", hadith_grade: "y" }] })));
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), ON, ctx)).status, 502);
});

test("معاملات خارج الحدود مرفوضة", async () => {
  const ctx = setup(async () => new Response("{}"));
  for (const p of ["q=ا", "q=" + "ا".repeat(201), "q=نية&limit=0", "q=نية&limit=21", "q=نية&limit=x", "q=نية&limit=1e1", "q=نية&match=evil"]) {
    assert.equal((await worker.fetch(req("/api/dorar?" + p), ON, ctx)).status, 400, p);
  }
});

test("429 و500 من الدرر لا يُخزَّنان", async () => {
  let calls = 0;
  const ctx = setup(async () => (calls++, new Response("x", { status: calls === 1 ? 429 : 500 })));
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), ON, ctx)).status, 429);
  assert.equal((await worker.fetch(req("/api/dorar?q=نية"), ON, ctx)).status, 502);
  assert.equal(calls, 2);
});

test("hadeeth: معاملات خاطئة ونجاح", async () => {
  const ctx = setup(async (u) => {
    assert.ok(String(u).startsWith("https://hadeethenc.com/api/v1/hadeeths/one/?language=tr&id=2962"));
    return new Response(JSON.stringify({ id: "2962", title: "ع", hadeeth: "ن", grade: "Sahih Hadis" }));
  });
  assert.equal((await worker.fetch(req("/api/hadeeth?id=abc&lang=tr"), {}, ctx)).status, 400);
  assert.equal((await worker.fetch(req("/api/hadeeth?id=1&lang=zz"), {}, ctx)).status, 400);
  assert.equal((await worker.fetch(req("/api/hadeeth?id=1/../../x&lang=tr"), {}, ctx)).status, 400);
  assert.equal((await worker.fetch(req("/api/hadeeth?id=007&lang=tr"), {}, ctx)).status, 400);
  const ok = await worker.fetch(req("/api/hadeeth?id=2962&lang=tr"), {}, ctx);
  assert.equal(ok.status, 200);
  assert.equal((await ok.json()).credit, "HadeethEnc.com");
});

test("طريقة غير GET ومسار مجهول وOPTIONS", async () => {
  const ctx = setup(async () => new Response("{}"));
  assert.equal((await worker.fetch(new Request("https://w.example/api/hadeeth?id=1", { method: "POST" }), {}, ctx)).status, 405);
  assert.equal((await worker.fetch(req("/x"), {}, ctx)).status, 404);
  const opt = new Request("https://w.example/api/hadeeth", { method: "OPTIONS", headers: { Origin: "https://tevhidim.com" } });
  assert.equal((await worker.fetch(opt, {}, ctx)).status, 204);
});
