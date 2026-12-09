// أزمنة التحليل والبناء والذاكرة وزمن البحث لكل لغة على ملفها المقسّم. شغّله بـ node --expose-gc.
import fs from "node:fs";
import zlib from "node:zlib";
import path from "node:path";
import { cfg, loadCore, loadData, MEM, PRE, sha256 } from "./common.mjs";
if (!global.gc) { console.error("يلزم --expose-gc"); process.exit(2); }
const C = loadCore(), D0 = loadData();
const res = { node: process.version, core_sha256: sha256(cfg.core), lang: {} };
const QS = { ar: ["إنما الأعمال بالنيات", "الدين النصيحة", "من غشنا فليس منا", "كلمتان خفيفتان على اللسان", "الصلاة", "الله", "من", "xyzzy"], tr: ["ameller niyetlere göre", "din nasihattir", "namaz", "Allah", "xyzzy"] };
for (const lang of ["ar", "tr"]) {
  const f = D0[lang + "File"], raw = fs.readFileSync(f);
  const m0 = MEM(); let t = performance.now();
  const docs = JSON.parse(raw.toString("utf8")).docs; const parseMs = performance.now() - t; const m1 = MEM();
  t = performance.now(); const ix = new C.Index(docs, lang === "ar" ? C.tokAr : C.tokTr, lang === "ar" ? { pre: PRE } : undefined); const buildMs = performance.now() - t; const m2 = MEM();
  const lat = QS[lang].map((q) => { const s = []; for (let i = 0; i < 20; i++) { const a = performance.now(); ix.search(q); s.push(performance.now() - a); } s.sort((a, b) => a - b); return { q, p50_ms: +s[10].toFixed(2), p95_ms: +s[19].toFixed(2) }; });
  res.lang[lang] = { file: path.basename(f), sha256: sha256(f), rawMB: +(raw.length / 1048576).toFixed(2), gzipMB: +(zlib.gzipSync(raw, { level: 9 }).length / 1048576).toFixed(2), brotliMB: +(zlib.brotliCompressSync(raw).length / 1048576).toFixed(2), parse_ms: Math.round(parseMs), build_ms: Math.round(buildMs), heap_data_MB: +(m1 - m0).toFixed(1), heap_index_MB: +(m2 - m1).toFixed(1), vocab: ix.vocab.length, latency: lat };
}
fs.writeFileSync(path.join(cfg.outDir, "perf_result.json"), JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
