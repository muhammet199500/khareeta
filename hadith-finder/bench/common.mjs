// إعدادات مشتركة: لا مسارات مطلقة. كل المدخلات والمخرجات تُمرَّر بوسائط أو بمتغيرات بيئة.
//   --data-dir  أو HF_DATA_DIR : مجلد ملفات الباحث المقسّمة (hadith-ar.v*.json, hadith-tr.v*.json, manifest.json) [مطلوب]
//   --core      أو HF_CORE     : نواة البحث (الافتراضي ../src/core.js)
//   --out-dir   أو HF_OUT      : مجلد المخرجات (الافتراضي ./results)
//   --queries   أو HF_QUERIES  : ملف الاستعلامات (الافتراضي <out-dir>/queries.json)
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
function arg(name, env, dflt) {
  const i = process.argv.indexOf("--" + name);
  if (i > 0 && process.argv[i + 1]) return process.argv[i + 1];
  return process.env[env] || dflt;
}
export const cfg = {
  dataDir: arg("data-dir", "HF_DATA_DIR", null),
  core: path.resolve(arg("core", "HF_CORE", path.join(HERE, "..", "src", "core.js"))),
  outDir: path.resolve(arg("out-dir", "HF_OUT", path.join(HERE, "results"))),
};
cfg.queries = path.resolve(arg("queries", "HF_QUERIES", path.join(cfg.outDir, "queries.json")));
fs.mkdirSync(cfg.outDir, { recursive: true });

export function loadCore(file = cfg.core) { return createRequire(import.meta.url)(file); }
export function sha256(file) { return crypto.createHash("sha256").update(fs.readFileSync(file)).digest("hex"); }

export function loadData() {
  if (!cfg.dataDir) { console.error("مطلوب --data-dir (أو HF_DATA_DIR): مجلد ملفات الباحث المقسّمة"); process.exit(2); }
  const dir = path.resolve(cfg.dataDir);
  const man = JSON.parse(fs.readFileSync(path.join(dir, "manifest.json"), "utf8"));
  const out = { manifest: man, dir };
  for (const lang of ["ar", "tr"]) {
    const f = path.join(dir, man.files[lang].file);
    out[lang] = JSON.parse(fs.readFileSync(f, "utf8")).docs;
    out[lang + "File"] = f;
  }
  return out;
}

// تجميع نتائج الفحوص الإلزامية: أي فشل يعني رمز خروج غير صفري
export class Checks {
  constructor() { this.list = []; }
  add(name, ok, detail) { this.list.push({ name, ok: !!ok, detail }); }
  report(file) {
    const failed = this.list.filter((c) => !c.ok);
    const out = { total: this.list.length, failed: failed.length, checks: this.list };
    if (file) fs.writeFileSync(file, JSON.stringify(out, null, 1));
    for (const c of this.list) console.log((c.ok ? "نجح  " : "فشل  ") + c.name + (c.detail ? " — " + c.detail : ""));
    return failed.length ? 1 : 0;
  }
}
export const PRE = ["و", "ف", "ب", "ل", "ك"];
export const MEM = () => { if (global.gc) global.gc(); return process.memoryUsage().heapUsed / 1048576; };
