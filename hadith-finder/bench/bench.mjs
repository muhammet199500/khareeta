// يشغّل كل محرك في عملية مستقلة ويجمع النتائج في results/bench_result.json، ويفحص حدّ الأساس للمحرك الحالي.
// رمز الخروج غير صفري إذا نزل المحرك الحالي عن baseline.json أو حدث خطأ أثناء البحث.
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { cfg, Checks, sha256 } from "./common.mjs";
import { NAMES } from "./engines.mjs";
const HERE = path.dirname(fileURLToPath(import.meta.url));
const passthru = ["--data-dir", cfg.dataDir, "--core", cfg.core, "--out-dir", cfg.outDir, "--queries", cfg.queries];
const res = { meta: { node: process.version, core: path.relative(process.cwd(), cfg.core) || cfg.core, core_sha256: sha256(cfg.core), queries_sha256: sha256(cfg.queries) } };
for (const lang of ["ar", "tr"]) {
  res[lang] = {};
  for (const name of NAMES) {
    const r = spawnSync(process.execPath, ["--expose-gc", path.join(HERE, "bench_one.mjs"), "--engine", name, "--lang", lang, ...passthru], { encoding: "utf8" });
    if (r.status !== 0) { console.error(r.stderr); process.exit(1); }
    res[lang][name] = JSON.parse(r.stdout.trim().split("\n").pop());
    console.log(lang, name, "تم");
  }
}
fs.writeFileSync(path.join(cfg.outDir, "bench_result.json"), JSON.stringify(res, null, 1));

const base = JSON.parse(fs.readFileSync(path.join(HERE, "baseline.json"), "utf8"));
const ck = new Checks();
for (const lang of ["ar", "tr"]) {
  const cur = res[lang].current;
  ck.add(lang + ": لا أخطاء بحث في أي محرك", Object.values(res[lang]).every((e) => e.errors === 0));
  for (const [cat, floor] of Object.entries(base[lang])) {
    const c = cur.cat[cat];
    ck.add(`${lang}/${cat}: hit@20 ≥ ${floor.h20} من ${c.n}`, c.h20 >= floor.h20, `الفعلي ${c.h20}`);
    ck.add(`${lang}/${cat}: hit@1 ≥ ${floor.h1}`, c.h1 >= floor.h1, `الفعلي ${c.h1}`);
  }
  ck.add(`${lang}: لا نتيجة سلبية تدّعي عبارة متتالية`, cur.cat.negative.phrase_claims === 0, `الادعاءات ${cur.cat.negative.phrase_claims}`);
}
for (const lang of ["ar", "tr"]) {
  const pos = (e) => Object.entries(e.cat).filter(([k]) => k !== "negative");
  const N = (e) => pos(e).reduce((s, [, c]) => s + c.n, 0), h = (e, f) => (pos(e).reduce((s, [, c]) => s + c[f], 0) / N(e) * 100).toFixed(1);
  console.log("=== " + lang);
  for (const [n, e] of Object.entries(res[lang])) console.log(n.padEnd(22), "بناء", String(e.build_ms).padStart(5), "ms  heap", String(e.heap_MB).padStart(5), "MB  p50", e.p50_ms, "p95", e.p95_ms, "| hit@1", h(e, "h1"), "hit@5", h(e, "h5"), "hit@20", h(e, "h20"));
}
process.exit(ck.report(path.join(cfg.outDir, "bench_checks.json")));
