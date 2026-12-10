// انحدار: النواة الحالية يجب أن تعطي نتائج مطابقة تمامًا (المعرّفات والترتيب والدرجة وwhere وphrase وpartial) للنواة المقيسة في المرحلة صفر،
// على الاستعلامات الأربعمئة. الفرق ← رمز خروج 1.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { cfg, Checks, loadCore, loadData, PRE, sha256 } from "./common.mjs";
const HERE = path.dirname(fileURLToPath(import.meta.url));
const refFile = path.join(HERE, "reference", "core.measured-phase0.cjs");
const OLD = loadCore(refFile), NEW = loadCore(), D = loadData(), Q = JSON.parse(fs.readFileSync(cfg.queries, "utf8"));
const ck = new Checks();
ck.add("بصمة النواة المرجعية (المرحلة صفر)", sha256(refFile) === "47c0d9eeac8a387c7ecf21d65904dd1117538eabbded8aa51937f50563a4d074", sha256(refFile));
for (const l of ["ar", "tr"]) {
  const mk = (C) => new C.Index(D[l], l === "ar" ? C.tokAr : C.tokTr, l === "ar" ? { pre: PRE } : undefined);
  const a = mk(OLD), b = mk(NEW); let diff = 0, first = null;
  for (const q of Q[l]) {
    const ra = a.search(q.q), rb = b.search(q.q);
    const same = JSON.stringify(ra) === JSON.stringify(rb) && !!ra.partial === !!rb.partial && !!ra.truncated === !!rb.truncated;
    if (!same) { diff++; first ??= q.q; }
  }
  ck.add(`${l}: النواة الجديدة = القديمة على ${Q[l].length} استعلامًا`, diff === 0, diff ? `اختلاف في ${diff}، أولها «${first}»` : "");
}
process.exit(ck.report(path.join(cfg.outDir, "regress_checks.json")));
