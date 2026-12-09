// يسرد الاستعلامات التي لم يجد فيها المحرك الحالي المقبول ضمن أول 20، مجمَّعة بالفئة (للتحليل لا للنجاح/الفشل).
import fs from "node:fs";
import path from "node:path";
import { cfg, loadCore, loadData, PRE } from "./common.mjs";
const C = loadCore(), D = loadData(), Q = JSON.parse(fs.readFileSync(cfg.queries, "utf8")), out = {};
for (const l of ["ar", "tr"]) {
  const ix = new C.Index(D[l], l === "ar" ? C.tokAr : C.tokTr, l === "ar" ? { pre: PRE } : undefined); out[l] = {};
  Q[l].forEach((q, i) => { if (q.cat === "negative") return; const r = ix.search(q.q), acc = new Set(q.accept), rank = r.findIndex((x) => acc.has(x.id));
    if (rank < 0 || rank >= 20) (out[l][q.cat] ??= []).push({ query_index: i, results: r.length, partial: !!r.partial, truncated: !!r.truncated, rank }); });
}
fs.writeFileSync(path.join(cfg.outDir, "miss_result.json"), JSON.stringify(out, null, 1));
for (const l of ["ar", "tr"]) for (const [c, a] of Object.entries(out[l])) console.log(l, c, "فائتة@20:", a.length);
