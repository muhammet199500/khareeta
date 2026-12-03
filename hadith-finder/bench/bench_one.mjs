// يقيس محركًا واحدًا في عملية Node مستقلة (عزل الذاكرة)، بظروف موحَّدة: نحمّل البيانات، gc، نقيس الأساس، نبني، gc، نقيس.
// الاستعمال (يستدعيه bench.mjs): node --expose-gc bench_one.mjs --engine X --lang ar --data-dir ... --queries ...
import fs from "node:fs";
import { cfg, loadCore, loadData, MEM } from "./common.mjs";
import { build } from "./engines.mjs";
const get = (n) => process.argv[process.argv.indexOf("--" + n) + 1];
const name = get("engine"), lang = get("lang");
if (!global.gc) { console.error("يلزم --expose-gc"); process.exit(2); }
const C = loadCore(), D = loadData(), docs = D[lang];
const Q = JSON.parse(fs.readFileSync(cfg.queries, "utf8"))[lang];
const m0 = MEM(), t0 = performance.now();
const eng = build(name, C, lang, docs);
const buildMs = performance.now() - t0, heap = MEM() - m0;
const cat = {}, lat = []; let errs = 0;
for (const q of Q) {
  let ids = [], ph = 0; const t = performance.now();
  try { const r = eng.search(q.q); ids = r.map((x) => String(x.id)); ph = r.filter((x) => x.phrase).length; } catch (e) { errs++; }
  lat.push(performance.now() - t);
  const c = (cat[q.cat] ??= { n: 0, h1: 0, h5: 0, h20: 0, any: 0, sz: 0, phrase_claims: 0 });
  c.n++;
  if (q.cat === "negative") { if (ids.length) c.any++; c.phrase_claims += ph; continue; } // نفحص كل النتائج وليس أولها فقط
  const acc = new Set(q.accept.map(String)); c.sz += ids.length;
  if (acc.has(ids[0])) c.h1++; if (ids.slice(0, 5).some((i) => acc.has(i))) c.h5++; if (ids.slice(0, 20).some((i) => acc.has(i))) c.h20++;
}
lat.sort((a, b) => a - b);
const pct = (p) => lat[Math.min(lat.length - 1, Math.floor(p * lat.length))];
console.log(JSON.stringify({ engine: name, lang, queries: Q.length, build_ms: Math.round(buildMs), heap_MB: +heap.toFixed(1), p50_ms: +pct(0.5).toFixed(2), p95_ms: +pct(0.95).toFixed(2), max_ms: +lat[lat.length - 1].toFixed(1), errors: errs, cat }));
