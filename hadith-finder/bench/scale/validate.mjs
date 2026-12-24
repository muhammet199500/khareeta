// هل تتصرف البيانات الاصطناعية (×1) كالحقيقية؟ يقارن الأحجام والمعجم وزمن بناء الفهرس والذاكرة وزمن البحث.
//   node --expose-gc validate.mjs SYNTHETIC_DIR [REAL_DIR]      المخرج: JSON، ونسبة الاصطناعي إلى الحقيقي
import fs from "node:fs"; import path from "node:path"; import zlib from "node:zlib"; import { createRequire } from "node:module"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(import.meta.url), C = require(path.join(HERE, "../../src/core.js"));
const SYN = process.argv[2], REAL = process.argv[3] || path.join(HERE, "../../data");
if (!SYN || !global.gc) { console.error("الاستعمال: node --expose-gc validate.mjs SYNTHETIC_DIR"); process.exit(2); }
const PRE = ["و", "ف", "ب", "ل", "ك"], FIELDS = ["title", "hadith_text", "explanation"];
const q = (a, p) => { const s = a.slice().sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * p))]; }, r2 = x => Math.round(x * 100) / 100;

function measure(dir, lang) {
  const man = JSON.parse(fs.readFileSync(path.join(dir, "manifest.json"), "utf8")), f = man.files[lang], raw = fs.readFileSync(path.join(dir, f.file)), more = fs.readFileSync(path.join(dir, f.more_file));
  const o = { docs: f.count, raw_mb: raw.length / 1e6, gz_mb: zlib.gzipSync(raw, { level: 6 }).length / 1e6, more_raw_mb: more.length / 1e6, more_gz_mb: zlib.gzipSync(more, { level: 6 }).length / 1e6 };
  let docs = JSON.parse(raw).docs; const tok = lang === "ar" ? C.tokAr : C.tokTr;
  const cnt = new Map(); let n = 0, post = 0; for (const d of docs) { const s = new Set(); for (const x of FIELDS) for (const t of tok(d[x])) { n++; s.add(t); cnt.set(t, (cnt.get(t) || 0) + 1); } post += s.size; }
  const freq = [...cnt.values()].sort((a, b) => b - a); Object.assign(o, { tokens: n, vocab: cnt.size, postings_per_token: post / n, top1_pct: freq[0] / n * 100, top100_pct: freq[99] / n * 100, top2000_pct: freq[1999] / n * 100 });
  const build = []; let ix; for (let k = 0; k < 3; k++) { ix = null; gc(); const h0 = process.memoryUsage().heapUsed, t0 = performance.now(); ix = new C.Index(docs, tok, lang === "ar" ? { pre: PRE } : {}); build.push(performance.now() - t0); gc(); o.index_heap_mb = (process.memoryUsage().heapUsed - h0) / 1e6; }
  o.index_ms = q(build, .5);
  let seed = 5; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff, ms = [], hits = [], exp = [];
  for (let k = 0; k < 400; k++) { const d = docs[Math.floor(rnd() * docs.length)], w = d[FIELDS[k % 3]].split(/\s+/), m = 1 + k % 4, a = Math.floor(rnd() * Math.max(1, w.length - m)), s = w.slice(a, a + m).join(" "); const t0 = performance.now(), r = ix.search(s); ms.push(performance.now() - t0); hits.push(r.length); for (const e of ix.matchSets(s)) exp.push(e.length); }
  return Object.assign(o, { search_p50_ms: q(ms, .5), search_p95_ms: q(ms, .95), hits_p50: q(hits, .5), hits_p90: q(hits, .9), expansions_p50: q(exp, .5), expansions_p90: q(exp, .9) });
}
const out = {}; for (const lang of ["ar", "tr"]) { const real = measure(REAL, lang), syn = measure(SYN, lang); out[lang] = {}; for (const k in real) out[lang][k] = { real: r2(real[k]), synthetic: r2(syn[k]), ratio: r2(syn[k] / real[k]) }; }
console.log(JSON.stringify(out, null, 1));
