#!/usr/bin/env node
// حدود الموسوعة: ما يُطلب من الخادم، وما يُنقل، وما يشغله البحث من ذاكرة الهاتف. يخرج برمز 1 إن تجاوز شيء حدّه، أو كانت الأجزاء قديمة.
//   node hadith-finder/tools/check_budget.mjs [--data DIR] [--quick] [--scale 10] [--big DIR] [--json FILE]
// --quick: البيانات الحالية وحدها (نحو 10 ث). وبدونه تُقاس معها موسوعة اصطناعية بحجم اليوم وأخرى ×10، في مجلد مؤقت يُحذف (نحو 40 ث).
// --big DIR: بيانات اصطناعية مولَّدة ومقسَّمة من قبل، تُقاس بدل توليدها (لحجم ×100).
// يحسب بمحرك الموقع نفسه وبالطلبات التي تطلبها صفحته (hadith.js)، والحجم مضغوطًا كما ينقله الخادم. فالأرقام لا تتأثر بسرعة الجهاز.
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import zlib from "node:zlib"; import { spawnSync } from "node:child_process"; import { fileURLToPath } from "node:url";
import { ROOT, URL_ as url, open } from "./engine_node.mjs";
const ROWS = {                                                  // الحد، ثم معناه لمن يقرأ النتيجة
  files: [40, "ملفات اللغة كلها (للقراءة بلا إنترنت، مرة واحدة لكل جهاز)"], total_mb: [6, "حجمها مضغوطة، م.ب"], manifest_kb: [6, "البيان (يُسأل عنه الخادم كل زيارة)، ك.ب"],
  first_requests: [2, "أول فتح: طلبات"], first_kb: [260, "أول فتح: ك.ب"],
  search_requests: [5, "بحث لم يُحمَّل له شيء، إلى أول النتائج: متوسط الطلبات"], search_kb: [750, "وك.ب"], page_requests: [8, "وإلى تمام صفحة النتائج: متوسط الطلبات"], page_requests_p90: [14, "وفي 90% من البحث: طلبات لا تزيد على"],
  category_requests: [2, "صفحة باب: طلبات"], read_requests: [1, "قراءة حديث: طلبات"], more_requests: [1, "«الفوائد»: طلبات"], heap_mb: [30, "ذاكرة محرك البحث بعد استعمال طويل، م.ب"]
}, GROWTH = { heap_mb: [1.5, "نمو الذاكرة من ×1 إلى الحجم الأكبر"], search_requests: [2, "نمو طلبات البحث إلى أول النتائج"], first_kb: [1.5, "نمو حجم أول فتح"] };
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; }, has = k => process.argv.includes("--" + k), me = fileURLToPath(import.meta.url);
const DATA = path.resolve(arg("data", path.join(ROOT, "hadith-finder", "data"))), json = f => JSON.parse(fs.readFileSync(f, "utf8")), round = (v, n = 1) => +v.toFixed(n);

// عيّنة من الأحاديث موزَّعة على المكتبة كلها، واستعلامات ثابتة من نصوصها: كلمة، وعبارة من كلمتين إلى ست
function sample(data, P) { const k = Math.max(1, Math.ceil(P.docs.length / 40)); return P.docs.filter((_, i) => i % k === 0).flatMap(b => json(path.join(data, "parts", b[0])).docs); }
function typical(docs, n) {
  let s = 4242; const rnd = () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff, out = [];
  while (out.length < n) { const w = docs[Math.floor(rnd() * docs.length)][rnd() < .5 ? "title" : "hadith_text"].split(/\s+/).filter(Boolean), k = [1, 1, 1, 2, 2, 3, 3, 4, 5, 6][out.length % 10]; if (w.length >= k) { const i = Math.floor(rnd() * (w.length - k + 1)); out.push(w.slice(i, i + k).join(" ")); } }
  return out;
}
async function measure(data, lang, n) {
  const P = json(path.join(data, "manifest.json")).parts.langs[lang], docs = sample(data, P), sizes = new Map();
  const kb = f => { if (!sizes.has(f)) sizes.set(f, zlib.gzipSync(fs.readFileSync(path.join(data, f)), { level: 6 }).length / 1024); return sizes.get(f); };
  const cold = async () => { const N = open(data), call = N.parts(); await call("init", { url }); N.asked.length = 0; return { call, n: () => N.asked.length, kb: () => N.asked.reduce((a, f) => a + kb(f), 0) }; };
  const Q = [], all = [P.tree, ...P.lists, ...["words", "docs", "more"].flatMap(k => P[k].map(b => b[0]))], every = (k, f) => all.filter((_, i) => i % k === 0).reduce((a, x) => a + f("parts/" + x), 0) * k;
  for (const q of typical(docs, n)) {
    const c = await cold(), ids = (await c.call("search", { lang, q })).hits.map(h => h.id); if (!ids.length) continue;
    await c.call("docs", { ids: ids.slice(0, 3), need: [lang] }); const a = [c.n(), c.kb()]; await c.call("docs", { ids: ids.slice(3, 20), need: [lang] }); Q.push([...a, c.n()]);
  }
  const R = { hadiths: P.n, whole: P.whole, files: all.length + 1, total_mb: round(every(all.length > 400 ? 20 : 1, kb) / 1024), manifest_kb: round(kb("manifest.json")), first_requests: 2, first_kb: 0, category_requests: 0, read_requests: 0, more_requests: 0 };
  const col = i => Q.map(x => x[i]), avg = a => a.reduce((x, y) => x + y, 0) / a.length; R.search_requests = round(avg(col(0))); R.search_kb = Math.round(avg(col(1))); R.page_requests = round(avg(col(2))); R.page_requests_p90 = col(2).sort((a, b) => a - b)[Math.floor(Q.length * .9)];
  const step = Math.ceil(docs.length / 60), top = (k, v) => { R[k] = Math.max(R[k], v); }, cats = (await (await cold()).call("cats", { lang })) || { cats: [] };
  for (let i = 0; i < docs.length; i += step) {
    const c = await cold(), id = docs[i].id; await c.call("docs", { ids: [id], need: [lang] }); await c.call("near", { lang, ctx: "all", near: id }); const x = c.n(); top("read_requests", x); top("first_kb", Math.round(kb("manifest.json") + c.kb())); await c.call("more", { lang, ids: [id] }); top("more_requests", c.n() - x);
  }
  for (const x of cats.cats.filter(x => x.n).slice(0, 60)) { const c = await cold(); await c.call("cats", { lang }); await c.call("list", { lang, ctx: "c" + x.id, from: 0, to: 40 }); top("category_requests", c.n()); }
  R.heap_mb = JSON.parse(run("--expose-gc", me, "--memory", "--data", data, "--lang", lang)).mb; return R;
}
// ذاكرة المحرك بعد استعمال طويل (بحث وأبواب وقراءة)، في عملية مستقلة
async function memory(data, lang) {
  let docs = sample(data, json(path.join(data, "manifest.json")).parts.langs[lang]); const Q = typical(docs, 60), ids = docs.filter((_, i) => i % Math.ceil(docs.length / 200) === 0).map(d => d.id); docs = null;
  const N = open(data); global.gc(); const was = process.memoryUsage().heapUsed, call = N.parts(); await call("init", { url });
  for (const q of Q) { const r = await call("search", { lang, q }); await call("docs", { ids: r.hits.slice(0, 20).map(h => h.id), need: [lang] }); }
  const cats = await call("cats", { lang }); for (const c of cats ? cats.cats.slice(0, 40) : []) await call("list", { lang, ctx: "c" + c.id, from: 0, to: 40 });
  for (const id of ids) { await call("docs", { ids: [id], need: [lang] }); await call("more", { lang, ids: [id] }); }
  global.gc(); console.log(JSON.stringify({ mb: round((process.memoryUsage().heapUsed - was) / 1e6) })); return call;
}
function run(...a) { const r = spawnSync(process.execPath, ["--max-old-space-size=12000", ...a], { encoding: "utf8", maxBuffer: 1 << 26 }); if (r.status !== 0) throw new Error((r.stderr || r.stdout).trim().slice(0, 800)); return r.stdout; }
if (has("memory")) { await memory(DATA, arg("lang")); process.exit(0); }

const bad = [], out = {}, tool = f => path.join(ROOT, "hadith-finder", f);
const judge = (where, R, L) => { for (const k in L) if (!(R[k] <= L[k][0])) bad.push(`${where} — ${L[k][1]}: ${R[k]} (الحد ${L[k][0]})`); };
try { console.log(run(tool("tools/build_index.mjs"), "--check", "--data", DATA, ...(arg("whole-mb") ? ["--whole-mb", arg("whole-mb")] : [])).trim()); } catch (e) { bad.push(e.message); }
if (!bad.length) {
  for (const [lang, t] of [["ar", "العربية"], ["tr", "التركية"]]) {
    judge(t, out[t] = await measure(DATA, lang, 200), ROWS);
    if (!out[t].whole) bad.push(`${t} — كبرت بياناتها فوق حد الحفظ الكامل (WHOLE_MB في build_index.mjs): لن تعمل كلها بلا إنترنت، بل ما فتحه القارئ فقط. هذا قرار لصاحب المشروع`);
  }
  if (!has("quick")) {
    const big = Number(arg("scale", "10")), tmp = fs.mkdtempSync(path.join(arg("tmp", os.tmpdir()), "hadith-budget-")), S = [];
    try {
      for (const f of [1, big]) {
        const ready = f === big && arg("big"), d = ready ? path.resolve(ready) : path.join(tmp, "x" + f);
        if (!ready) { run(tool("bench/scale/make_hadith.mjs"), "--factor", String(f), "--out", d); run(tool("tools/build_index.mjs"), "--data", d); }
        S.push(out[`اصطناعية ×${f}`] = await measure(d, "ar", 120)); if (!ready) fs.rmSync(d, { recursive: true, force: true });
      }
    } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
    judge(`×${big}`, Object.fromEntries(Object.keys(GROWTH).map(k => [k, round(S[1][k] / S[0][k], 2)])), GROWTH);
  }
  const names = Object.keys(out); console.log("\n| | " + names.join(" | ") + " | الحد |\n|" + "---|".repeat(names.length + 2));
  for (const [k, t] of [["hadiths", "أحاديث"], ["whole", "تُحفظ كاملة في الجهاز"], ...Object.entries(ROWS).map(([k, v]) => [k, v[1]])]) console.log(`| ${t} | ${names.map(x => ({ true: "نعم", false: "لا، ما فُتح فقط" })[out[x][k]] || out[x][k]).join(" | ")} | ${ROWS[k] ? ROWS[k][0] : ""} |`);
}
if (arg("json")) fs.writeFileSync(arg("json"), JSON.stringify({ limits: Object.fromEntries(Object.entries(ROWS).map(([k, v]) => [k, v[0]])), growth: Object.fromEntries(Object.entries(GROWTH).map(([k, v]) => [k, v[0]])), results: out }, null, 1) + "\n");
if (bad.length) { console.error("\n✗ تجاوزت الموسوعة حدودها:\n  - " + bad.join("\n  - ")); process.exit(1); }
console.log("\n✓ الموسوعة ضمن حدودها");
