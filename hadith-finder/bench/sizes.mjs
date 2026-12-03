// أحجام (gzip/brotli) لملفي اللغتين، وبديل الفهرس المبني مسبقًا (للدراسة فقط).
import fs from "node:fs";
import zlib from "node:zlib";
import path from "node:path";
import { cfg, loadCore, loadData } from "./common.mjs";
const C = loadCore(), D = loadData();
const mb = (n) => +(n / 1048576).toFixed(2);
const gz = (s) => zlib.gzipSync(Buffer.from(s), { level: 9 }).length, br = (s) => zlib.brotliCompressSync(Buffer.from(s)).length;
const out = {};
for (const lang of ["ar", "tr"]) {
  const file = fs.readFileSync(D[lang + "File"]); // بايتات، وليس عدد الأحرف
  const pre = (docs, tk) => { const m = new Map(); docs.forEach((d, i) => { for (const f of ["title", "hadith_text", "explanation"]) for (const t of tk(d[f] || "")) { let a = m.get(t); if (!a) { a = new Set(); m.set(t, a); } a.add(i); } }); const o = {}; [...m.keys()].sort().forEach((k) => o[k] = [...m.get(k)].sort((a, b) => a - b)); return o; };
  const ix = JSON.stringify(pre(D[lang], lang === "ar" ? C.tokAr : C.tokTr));
  const t = performance.now(); JSON.parse(ix);
  out[lang] = { data_raw_MB: mb(file.length), data_gzip_MB: mb(gz(file)), data_brotli_MB: mb(br(file)), prebuilt_postings_raw_MB: mb(Buffer.byteLength(ix)), prebuilt_postings_gzip_MB: mb(gz(ix)), prebuilt_parse_ms: Math.round(performance.now() - t) };
}
fs.writeFileSync(path.join(cfg.outDir, "sizes_result.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
