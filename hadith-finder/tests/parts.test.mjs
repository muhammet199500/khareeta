// اختبارات الموسوعة بالأجزاء على بيانات اصطناعية (ليس فيها نص من HadeethEnc). تعمل في CI بـ Node وحده، في ثوانٍ:
//   node --test hadith-finder/tests/parts.test.mjs
import { test, before, after } from "node:test"; import assert from "node:assert/strict";
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import crypto from "node:crypto"; import { spawnSync } from "node:child_process";
import { ROOT, URL_ as url, open } from "../tools/engine_node.mjs";
const at = f => path.join(ROOT, f), SMALL = ["--whole-mb", "1.5"];   // حد صغير: العربية فوقه (أجزاء كثيرة صغيرة)، والتركية تحته
const node = (f, ...a) => spawnSync(process.execPath, [at(f), ...a], { encoding: "utf8" });
const build = (d, ...a) => node("hadith-finder/tools/build_index.mjs", "--data", d, ...SMALL, ...a);
const read = f => JSON.parse(fs.readFileSync(f, "utf8")), man = d => read(path.join(d, "manifest.json")), P = (d, l = "ar") => man(d).parts.langs[l];
const names = p => [p.tree, ...p.lists, ...["words", "docs", "more"].flatMap(k => p[k].map(x => x[0]))];
let tmp, D;
const copy = n => { const d = path.join(tmp, n); fs.cpSync(D, d, { recursive: true }); return d; };
// تعديل ملف البيانات كما يفعل تحديث الموسوعة: الملف وبصمته في البيان
function edit(d, l, change) {
  const m = man(d), f = path.join(d, m.files[l].file), j = read(f); change(j.docs);
  const b = Buffer.from(JSON.stringify(j) + "\n"); fs.writeFileSync(f, b);
  Object.assign(m.files[l], { sha256: crypto.createHash("sha256").update(b).digest("hex"), bytes: b.length, count: j.docs.length }); fs.writeFileSync(path.join(d, "manifest.json"), JSON.stringify(m));
}
before(() => {
  tmp = fs.mkdtempSync(path.join(os.tmpdir(), "hadith-parts-")); D = path.join(tmp, "data");
  const g = node("hadith-finder/bench/scale/make_hadith.mjs", "--factor", "0.25", "--out", D); assert.equal(g.status, 0, g.stderr);
  const b = build(D); assert.equal(b.status, 0, b.stderr);
});
after(() => fs.rmSync(tmp, { recursive: true, force: true }));

test("نواة البحث والمحرك المرجعي في hadith-finder/src نسخة مطابقة لما في الموقع", () => {
  for (const [a, b] of [["hadith-finder/src/core.js", "src/assets/hadith-core.js"], ["hadith-finder/src/engine.js", "src/assets/hadith-engine.js"]])
    if (fs.existsSync(at(b))) assert.equal(fs.readFileSync(at(a), "utf8"), fs.readFileSync(at(b), "utf8"), `${a} يخالف ${b}`);
});
test("لا فرق بين الأجزاء والفهرس الكامل: البحث والتظليل والأبواب والنصوص وحديث اليوم", () => {
  const r = node("hadith-finder/tools/check_same.mjs", "--data", D, "--n", "500"); assert.equal(r.status, 0, r.stderr + r.stdout);
  assert.ok(P(D).docs.length > 5 && P(D).words.length > 2 && P(D).lists.length > 1, "البيانات لا تغطي أجزاء كثيرة"); assert.equal(P(D).whole, false); assert.equal(P(D, "tr").whole, true);
});
test("التوليد مرتين يعطي الملفات نفسها، والفحص يقبلها", () => {
  const d = copy("again"); fs.rmSync(path.join(d, "parts"), { recursive: true }); assert.equal(build(d).status, 0);
  assert.equal(fs.readFileSync(path.join(d, "manifest.json"), "utf8"), fs.readFileSync(path.join(D, "manifest.json"), "utf8"));
  assert.deepEqual(fs.readdirSync(path.join(d, "parts")).sort(), fs.readdirSync(path.join(D, "parts")).sort()); assert.equal(build(d, "--check").status, 0);
});
test("الفحص يرفض كل خلل: جزء ناقص أو زائد أو تالف، وبيانات أو نواة تغيّرت، وبصمة لا تطابق", () => {
  const set = (d, f) => { const m = man(d); f(m); fs.writeFileSync(path.join(d, "manifest.json"), JSON.stringify(m)); };
  const bad = {
    ناقص: d => fs.rmSync(path.join(d, "parts", P(d).docs[1][0])), زائد: d => fs.writeFileSync(path.join(d, "parts", "ar-docs-0000000000.json"), "{}"), تالف: d => fs.appendFileSync(path.join(d, "parts", P(d).words[0][0]), " "),
    بيانات: d => edit(d, "ar", x => { x[5].title += " كلمة"; }), نواة: d => set(d, m => { m.parts.core = "0000000000"; }), "بلا أجزاء": d => set(d, m => { delete m.parts; }), بصمة: d => fs.appendFileSync(path.join(d, man(d).files.tr.file), " ")
  };
  for (const [k, f] of Object.entries(bad)) { const d = copy("bad"); f(d); const r = build(d, "--check"); assert.equal(r.status, 1, "لم يُرفض: " + k); assert.match(r.stderr, /✗/); fs.rmSync(d, { recursive: true }); }
});
test("تعديل حديث أو إضافته أو حذفه لا يغيّر إلا كتلته وما جاورها، ولا يزيح ما بعدها", () => {
  const was = P(D), old = new Set(names(was)), kinds = { تعديل: (x, i) => { x[i].explanation += " زياده"; }, حذف: (x, i) => { x.splice(i, 1); }, إضافة: (x, i) => { while (+x[i].id - +x[i - 1].id < 2) i++; x.splice(i, 0, { ...x[i], id: String(+x[i].id - 1) }); } };
  for (const [k, f] of Object.entries(kinds)) {
    const n = [60, 210, 400, 580, 760].map(i => { const d = copy("one"); edit(d, "ar", x => f(x, i)); const r = build(d); assert.equal(r.status, 0, r.stderr); assert.deepEqual(names(P(d, "tr")), names(P(D, "tr")), "التركية لم تتغير"); const c = P(d).docs.filter(x => !old.has(x[0])).length; fs.rmSync(d, { recursive: true }); return c; });
    assert.ok(Math.min(...n) >= 1 && n.reduce((a, b) => a + b) / n.length <= 2.5 && Math.max(...n) < was.docs.length / 2, `${k}: الكتل المتغيرة ${n} من ${was.docs.length}`);
  }
});

const start = async d => { const N = open(d), call = N.parts(); await call("init", { url }); assert.deepEqual(N.asked.splice(0), ["manifest.json"]); const took = async (cmd, x) => { const r = await call(cmd, x); return [r, N.asked.splice(0).map(f => f.replace(/^parts\/|-\w+\.json$/g, ""))]; }; return { N, call, took }; };
test("كل طلب يحمّل ما يلزمه فقط، ولا يُطلب الجزء نفسه مرة أخرى", async () => {
  const { N, took } = await start(D), L = P(D), docs = read(path.join(D, man(D).files.ar.file)).docs, cat = read(path.join(D, man(D).cats.file)).langs.ar.cats.find(c => c.n > 5);
  let [r, f] = await took("rows", { lang: "ar", at: [77] }); assert.deepEqual(f, ["ar-docs"]); assert.equal(r.rows[0].id, docs[77].id);                                   // حديث اليوم
  [r, f] = await took("docs", { ids: [docs[77].id], need: ["ar"] }); assert.deepEqual(f, []); assert.deepEqual(r[0].ar, docs[77]);                                          // قراءته بعدها: لا طلب
  [r, f] = await took("more", { lang: "ar", ids: [docs[77].id] }); assert.deepEqual(f, ["ar-more"]);
  [r, f] = await took("list", { lang: "ar", ctx: "c" + cat.id, from: 0, to: 40 }); assert.deepEqual(f, ["ar-tree", "ar-lists"]); assert.equal(r.total, cat.n);
  [r, f] = await took("has", { lang: "ar", ids: [docs[3].id, "1"] }); assert.deepEqual([r.has, f], [[true, false], []]);
  const q = docs[300].title.split(" ").slice(0, 2).join(" "); [r, f] = await took("search", { lang: "ar", q }); assert.ok(r.hits.length && f.length >= 1 && f.length <= 4 && f.every(x => x === "ar-words"), String(f));
  [r, f] = await took("search", { lang: "ar", q }); assert.deepEqual(f, []); assert.ok(L.words.length > f.length); assert.deepEqual(N.notes, []);
});
test("جزء تالف: يُطلب مرة ثانية من الخادم؛ فإن بقي تالفًا أخفق الطلب ولم يُعرض منه شيء، ثم يعمل بعد إصلاحه", async () => {
  const { N, took, call } = await start(D), good = open(D).parts(), bad = () => new Response('{"docs":[{"id":"1","title":"تالف"}]}'), x = { lang: "ar", at: [5] }; await good("init", { url }); const want = await good("rows", x);
  let mode = "once", n = 0; N.serve = (f, again) => { if (!f.startsWith("parts/")) return null; n++; return mode === "once" && again || mode === "off" ? null : bad(); };
  assert.deepEqual(await took("rows", x), [want, ["ar-docs", "ar-docs"]]);
  mode = "always"; n = 0; await assert.rejects(call("rows", { lang: "ar", at: [300] }), /تالف/); assert.equal(n, 2);
  mode = "off"; assert.equal((await call("rows", { lang: "ar", at: [300] })).rows.length, 1);
});
test("انقطاع ثم عودة: الطلب يخفق ولا يعلق، وإعادته تنجح؛ والمعلَّق أكثر من 20 ثانية يُطلب من جديد", async () => {
  const { N, call } = await start(D), q = { lang: "ar", q: read(path.join(D, man(D).files.ar.file)).docs[9].title.split(" ")[0] };
  N.serve = () => { throw new TypeError("Failed to fetch"); }; await assert.rejects(call("search", q), /Failed to fetch/); N.serve = null; const r = await call("search", q); assert.ok(r.hits.length);
  const { N: M, call: ask } = await start(D), now = Date.now; let hang = true; M.serve = () => hang ? new Promise(() => {}) : null;
  ask("search", q); await new Promise(ok => setTimeout(ok, 20)); const n = M.asked.length; hang = false;
  const same = ask("search", q); await new Promise(ok => setTimeout(ok, 20)); assert.equal(M.asked.length, n, "الطلب الجاري يكفي الجميع");
  try { Date.now = () => now() + 21000; assert.deepEqual(await ask("search", q), r); } finally { Date.now = now; } assert.ok(M.asked.length > n && same);
});
test("حُدِّثت البيانات والصفحة مفتوحة: يُعاد الطلب كله على الإصدار الجديد، ورسالة واحدة للصفحة", async () => {
  const d = copy("new"); edit(d, "ar", x => { for (const y of x) y.title += " جديد"; }); assert.equal(build(d).status, 0);
  const { N, call } = await start(D), ids = [3, 120, 340].map(i => read(path.join(D, man(D).files.ar.file)).docs[i].id); N.data = d;
  const [a, b] = await Promise.all([call("docs", { ids, need: ["ar"] }), call("rows", { lang: "ar", at: [200] })]);
  assert.ok(a.every(x => x.ar.title.endsWith(" جديد"))); assert.ok(b.rows[0].title.endsWith(" جديد")); assert.equal(N.notes.length, 1); assert.deepEqual(N.notes[0].manifest.files, man(d).files);
  N.serve = f => f === "manifest.json" ? new Response(fs.readFileSync(path.join(D, f))) : new Response("", { status: 404 });                        // جزء ناقص على الخادم والبيان كما هو: إخفاق واضح لا دوران
  const M = open(D); M.serve = f => f.startsWith("parts/") ? new Response("", { status: 404 }) : null; const again = M.parts(); await again("init", { url }); await assert.rejects(again("rows", { lang: "ar", at: [1] }), /404/); assert.ok(M.asked.length <= 4, String(M.asked));
});
test("فحص الحدود يقبل السليم، ويرفض كثرة الملفات ولغةً لم تعد تُحفظ كاملة وأجزاءً قديمة", () => {
  const check = (d, ...a) => node("hadith-finder/tools/check_budget.mjs", "--quick", "--data", d, ...a), d = copy("budget");
  let r = check(d, ...SMALL); assert.equal(r.status, 1); assert.match(r.stderr, /العربية — ملفات اللغة كلها.*\(الحد 40\)/); assert.match(r.stderr, /العربية — كبرت بياناتها فوق حد الحفظ الكامل/); assert.doesNotMatch(r.stderr, /التركية/);
  r = check(d); assert.equal(r.status, 1); assert.match(r.stderr, /لا تطابق البيانات/);          // قُسِّمت بغير حد المولّد: أجزاء قديمة
  assert.equal(node("hadith-finder/tools/build_index.mjs", "--data", d).status, 0); r = check(d); assert.equal(r.status, 0, r.stderr); assert.match(r.stdout, /✓ الموسوعة ضمن حدودها/);
});
test("لا يُطلب من البيان اسم ملف غير متوقع، ولا يُقبل بيان بلا أجزاء", async () => {
  const d = copy("evil"), m = man(d); for (const x of m.parts.langs.ar.docs) x[0] = "../../evil.json"; fs.writeFileSync(path.join(d, "manifest.json"), JSON.stringify(m));
  const { N, call } = await start(d); await assert.rejects(call("rows", { lang: "ar", at: [1] }), /غير متوقع/); assert.deepEqual(N.asked, []);
  delete m.parts; fs.writeFileSync(path.join(d, "manifest.json"), JSON.stringify(m)); await assert.rejects(open(d).parts()("init", { url }), /أجزاء/);
});
test("مدخلات غريبة لا تعطّل المحرك", async () => {
  const { N, call } = await start(D); for (const c of ["constructor", "__proto__", "nothing"]) await assert.rejects(call(c, {}), /غير معروف/); await assert.rejects(call("search", { lang: "xx", q: "a" }), /غير معروفة/);
  for (const q of ["", " ", "؟!", "ا", "\u0000", "🌙", "a".repeat(5000)]) assert.deepEqual((await call("search", { lang: "ar", q })).hits.length, 0, q.slice(0, 5));
  const none = { ar: null, tr: null }; assert.deepEqual(await call("docs", { ids: ["", "../x", "007", "-1", "99999999", "1e3"], need: ["ar", "tr"] }), ["", "../x", "007", "-1", "99999999", "1e3"].map(id => ({ id, ...none })));
  for (const ctx of ["", "c", "cx", "c-1", "c999999", "all/", "c1/all"]) assert.deepEqual(await call("list", { lang: "ar", ctx, from: 0, to: 9 }), { total: 0, rows: [] }, ctx); assert.equal((await call("near", { lang: "ar", ctx: "all", near: "4" })).i, -1); assert.deepEqual(N.notes, []);
});
