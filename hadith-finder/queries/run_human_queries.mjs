// يشغّل استعلامات الاختبار البشرية على المحرك الحالي ويقارنها بما اعتمده المراجعون. مستقل عن المحرك: لا يستنتج المتوقع منه.
//   node run_human_queries.mjs --queries FILE --data-dir D [--core C] [--out-dir O] [--require-complete] [--final]
// رمز الخروج 1 عند: صيغة غير صالحة، أو عدم اكتمال العدد (مع --require-complete)، أو مراجعة ناقصة (مع --final)،
// أو إخفاق إلزامي: إيجابي لم يجده المحرك ضمن أول 20، أو سلبي ادّعت إحدى نتائجه عبارة متتالية (تُفحص كل النتائج).
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { validate } from "./lib.mjs";
const HERE = path.dirname(fileURLToPath(import.meta.url));
const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i > 0 ? process.argv[i + 1] : d; };
const flag = (n) => process.argv.includes("--" + n);
const file = arg("queries"), dataDir = arg("data-dir");
if (!file || !dataDir) { console.error("مطلوب --queries و --data-dir"); process.exit(2); }
const core = path.resolve(arg("core", path.join(HERE, "..", "src", "core.js"))), outDir = path.resolve(arg("out-dir", path.join(HERE, "results")));
const C = createRequire(import.meta.url)(core);
const doc = JSON.parse(fs.readFileSync(file, "utf8"));
const v = validate(doc, { requireComplete: flag("require-complete"), requireFinal: flag("final") });
v.warnings.forEach((m) => console.log("تنبيه: " + m));
if (v.errors.length) { v.errors.forEach((m) => console.log("خطأ: " + m)); process.exit(1); }

const man = JSON.parse(fs.readFileSync(path.join(dataDir, "manifest.json"), "utf8"));
const docs = { ar: JSON.parse(fs.readFileSync(path.join(dataDir, man.files.ar.file), "utf8")).docs, tr: JSON.parse(fs.readFileSync(path.join(dataDir, man.files.tr.file), "utf8")).docs };
const idx = { ar: new C.Index(docs.ar, C.tokAr, { pre: ["و", "ف", "ب", "ل", "ك"] }), tr: new C.Index(docs.tr, C.tokTr) };
const known = { ar: new Set(docs.ar.map((d) => d.id)), tr: new Set(docs.tr.map((d) => d.id)) };
const rows = [], bad = [];
for (const q of doc.queries) {
  const missing = q.expected_ids.filter((i) => !known[q.lang].has(i));
  if (missing.length) bad.push(`${q.id}: expected_ids غير موجودة في بيانات ${q.lang}: ${missing.join(",")}`);
  const r = idx[q.lang].search(q.query), ids = r.map((h) => h.id), acc = new Set(q.expected_ids);
  const rank = ids.findIndex((i) => acc.has(i));
  const row = { id: q.id, lang: q.lang, category: q.category, results: r.length, final: q.review.scientific === "approved" && q.review.linguistic === "approved" };
  if (q.category === "negative") { row.phrase_claims = r.filter((h) => h.phrase).length; row.ok = row.phrase_claims === 0; }
  else { row.rank = rank < 0 ? null : rank + 1; row.ok = rank >= 0 && rank < 20; }
  rows.push(row);
}
const summary = {};
for (const l of ["ar", "tr"]) {
  const R = rows.filter((r) => r.lang === l), P = R.filter((r) => r.category !== "negative");
  summary[l] = { n: R.length, positives: P.length, hit1: P.filter((r) => r.rank === 1).length, hit5: P.filter((r) => r.rank && r.rank <= 5).length, hit20: P.filter((r) => r.ok).length, negatives: R.length - P.length, negative_phrase_claims: R.filter((r) => r.category === "negative").reduce((s, r) => s + r.phrase_claims, 0) };
}
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, "human_queries_result.json"), JSON.stringify({ queries_file: path.basename(file), final: v.notFinal === 0, summary, rows }, null, 1));
console.log(JSON.stringify(summary));
const failed = rows.filter((r) => !r.ok);
failed.forEach((r) => console.log("إخفاق: " + r.id + " (" + r.category + ")"));
bad.forEach((m) => console.log("خطأ: " + m));
process.exit(failed.length || bad.length ? 1 : 0);
