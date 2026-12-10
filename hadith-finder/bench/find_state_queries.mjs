// يبحث في البيانات الحقيقية عن استعلامات تُنتج كل حالة واجهة (لاختبار المتصفح المحلي). مخرجاته أرقام وأرقام معرّفات، بلا نص حديثي كامل.
import fs from "node:fs";
import path from "node:path";
import { cfg, loadCore, loadData, PRE } from "./common.mjs";
const C = loadCore(), D = loadData(), out = {};
const ixA = new C.Index(D.ar, C.tokAr, { pre: PRE }), ixT = new C.Index(D.tr, C.tokTr);
const trIds = new Set(D.tr.map((d) => d.id));
// 1) كلمة تُوجد في الشرح فقط (لا في أي عنوان/نص)، نبحث بكلمة واحدة نادرة
const inMain = new Set(); D.ar.forEach((d) => { C.tokAr(d.title + " " + d.hadith_text).forEach((t) => inMain.add(t)); });
for (const d of D.ar) { const w = C.tokAr(d.explanation).find((t) => t.length >= 5 && !inMain.has(t) && /^[ء-ي]+$/.test(t)); if (w) { const r = ixA.search(w); if (r.length && r.every((h) => h.where === "explanation")) { out.weak = { q: w, results: r.length }; break; } } }
// 2) استعلام جزئي: ثلاث كلمات من نص حديث + كلمة غير موجودة
for (const d of D.ar) { const w = d.hadith_text.split(/\s+/).filter((x) => x.length > 3); if (w.length >= 6) { const q = [w[1], w[2], "ظظظظقق"].join(" "); const r = ixA.search(q); if (r.partial && r.length) { out.partial = { q, results: r.length }; break; } } }
// 3) استعلام عربي يطابق حديثًا لا ترجمة تركية له، ويُظهره أولًا
for (const d of D.ar) { if (trIds.has(d.id)) continue; const t = C.tokAr(d.title).filter((x) => x.length > 3); if (t.length >= 3) { const q = t.slice(0, 3).join(" "); const r = ixA.search(q); if (r.length && r[0].id === d.id) { out.no_translation = { q, id: d.id }; break; } } }
// 4) استعلام تركي شائع (حديث له ترجمة)
for (const d of D.tr) { const t = d.title.split(/\s+/); if (t.length >= 4) { const q = t.slice(0, 3).join(" "); if (ixT.search(q).length) { out.tr = { q }; break; } } }
// 5) استعلام عربي شائع
for (const d of D.ar) { const t = d.title.split(/\s+/); if (t.length >= 4) { const q = t.slice(0, 3).join(" "); if (ixA.search(q).length) { out.ar = { q }; break; } } }
fs.writeFileSync(path.join(cfg.outDir, "state_queries.json"), JSON.stringify(out, null, 1));
console.log(Object.keys(out).map((k) => k + ":" + JSON.stringify(Object.fromEntries(Object.entries(out[k]).filter(([a]) => a !== "q")))).join(" "));
