// اختبارات سلبية: استعلامات كلماتها موجودة لكن بترتيب معكوس (لا يوجد حديث يحوي العبارة). تُفحص كل النتائج المعروضة وليس أولها.
// إلزامي: ألّا تدّعي أي نتيجة أن العبارة متتالية (phrase=true). الفشل ← رمز خروج 1.
import fs from "node:fs";
import path from "node:path";
import { cfg, Checks, loadCore, loadData, PRE } from "./common.mjs";
const C = loadCore(), D = loadData(), Q = JSON.parse(fs.readFileSync(cfg.queries, "utf8"));
const ck = new Checks(), out = {};
for (const l of ["ar", "tr"]) {
  const ix = new C.Index(D[l], l === "ar" ? C.tokAr : C.tokTr, l === "ar" ? { pre: PRE } : undefined);
  const rows = Q[l].map((x, i) => ({ x, i })).filter(({ x }) => x.cat === "negative").map(({ x, i }) => {
    const r = ix.search(x.q);
    return { query_index: i, results: r.length, phrase_claims_in_all_results: r.filter((h) => h.phrase).length, partial_flag: !!r.partial, top_where: r[0] ? r[0].where : null };
  });
  out[l] = { n: rows.length, returned_any: rows.filter((r) => r.results).length, phrase_claims_total: rows.reduce((s, r) => s + r.phrase_claims_in_all_results, 0), rows };
  ck.add(`${l}: عدد الاستعلامات السلبية = 20`, rows.length === 20, String(rows.length));
  ck.add(`${l}: لا نتيجة (في أي موضع) تدّعي عبارة متتالية`, out[l].phrase_claims_total === 0, `الادعاءات ${out[l].phrase_claims_total}`);
}
fs.writeFileSync(path.join(cfg.outDir, "neg_result.json"), JSON.stringify(out, null, 1));
process.exit(ck.report(path.join(cfg.outDir, "neg_checks.json")));
