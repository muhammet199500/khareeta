#!/usr/bin/env node
// يقسّم بيانات الموسوعة إلى أجزاء تُحمَّل بحسب الحاجة، ويبني فهرس البحث مسبقًا بدل بنائه في هاتف القارئ.
//   node hadith-finder/tools/build_index.mjs            بعد كل تحديث للبيانات أو تعديل في نواة البحث
//   node hadith-finder/tools/build_index.mjs --check    فحص فقط: هل الأجزاء الموجودة هي ما تنتجه البيانات الحالية؟
// المدخل:  ملفات hadith-finder/data/*.json كما هي (لا يُعدَّل فيها شيء).
// المخرج: hadith-finder/data/parts/ وقائمة الأجزاء («parts») في manifest.json.
// - نص كل حديث يُنسخ إلى جزئه بايتًا بايتًا من ملف البيانات، فلا يتغيّر فيه حرف.
// - تقطيع الكلمات بالنواة نفسها التي تعمل في المتصفح (src/assets/hadith-core.js)، فلا يختلف بحث عن بحث.
// - اسم كل جزء من بصمة محتواه: ما لم يتغيّر يبقى باسمه فلا يُنزَّل مرة أخرى، ولا يختلط إصداران.
// - المخرجات حتمية: التشغيل مرتين على البيانات نفسها يعطي الأسماء والملفات نفسها.
import fs from "node:fs"; import path from "node:path"; import crypto from "node:crypto";
import { createRequire } from "node:module"; import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const arg = k => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : null; };
const DATA = path.resolve(arg("data") || path.join(ROOT, "hadith-finder", "data")), CORE = path.join(ROOT, "src", "assets", "hadith-core.js"), CHECK = process.argv.includes("--check");
const C = createRequire(import.meta.url)(CORE);

// حجم الجزء قبل الضغط (ك.ب): نحو 100–170 ك.ب منقولة، فتكتمل اللغة كلها اليوم في نحو 30 طلبًا
const SIZE = { docs: 600, words: 230, lists: 300, more: 600 };
// لغة بياناتها أكبر من هذا الحد (م.ب، نصوصها وفوائدها قبل الضغط؛ العربية اليوم 10.4) لا تُحفظ كاملة في الهاتف:
// تُقسَّم أجزاء أصغر، ويُحفظ منها ما فتحه القارئ فقط
const WHOLE_MB = 30, SMALL = { docs: 64, words: 128, lists: 64, more: 64 };

const die = t => { console.error("✗ " + t); process.exit(1); };
const sha = b => crypto.createHash("sha256").update(b).digest("hex");
const PRE = "وفبلك";                                                       // حروف تتصل بأول الكلمة العربية
const key = (lang, w) => lang === "ar" && w.length > 2 && PRE.includes(w[0]) ? w.slice(1) : w;
const CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
function num(n) { let s = ""; while (n > 31) { s += CH[32 + (n & 31)]; n >>>= 5; } return s + CH[n]; }

// ---------------------------------------------------------------- السجلات كما كُتبت في الملف: موضع أول بايت وآخره لكل واحد
function records(file) {
  const b = fs.readFileSync(file), out = [];
  const end = i => {
    for (let depth = 0, str = false; i < b.length; i++) {
      const c = b[i];
      if (str) { if (c === 92) i++; else if (c === 34) str = false; }
      else if (c === 34) str = true;
      else if (c === 123 || c === 91) depth++;
      else if ((c === 125 || c === 93) && --depth === 0) return i + 1;
    }
    die("ملف بيانات ناقص: " + file);
  };
  if (b.toString("latin1", 0, 8) !== '{"meta":') die("بنية غير متوقعة في " + file);
  let i = end(8); if (b.toString("latin1", i, i + 9) !== ',"docs":[') die("بنية غير متوقعة في " + file);
  for (i += 9; b[i] === 123;) { const e = end(i); out.push([i, e]); i = e + (b[e] === 44 ? 1 : 0); }
  if (b.toString("latin1", i, i + 2) !== "]}") die("بنية غير متوقعة في آخر " + file);
  return { sha: sha(b), n: out.length, raw: k => b.subarray(out[k][0], out[k][1]), size: k => out[k][1] - out[k][0] };
}

// ---------------------------------------------------------------- كتابة الأجزاء
const files = new Map();
function put(lang, kind, bufs) {
  const b = Buffer.concat(bufs.map(x => typeof x === "string" ? Buffer.from(x) : x)), name = `${lang}-${kind}-${sha(b).slice(0, 10)}.json`;
  if (!CHECK) fs.writeFileSync(path.join(TMP, name), b);
  files.set(name, b.length); return name;
}
// كتل متتالية بترتيب المصدر. حدودها تتبع المعرّفات لا العدد: إضافة حديث أو تعديله تغيّر كتلته، ولا تزيح ما بعدها
function blocks(lang, kind, R, ids, kb) {
  const max = kb * 1024, out = [];
  for (let a = 0, e; a < R.n; a = e) {
    let sum = 0, low = Infinity; e = R.n;
    for (let i = a; i < R.n; i++) {
      if (sum >= max * .75) { const h = Math.imul(ids[i], 2654435761) >>> 0; if (h < low) { low = h; e = i; } }
      sum += R.size(i); if (sum > max * 1.25) break; if (i === R.n - 1) e = R.n;
    }
    if (e === a) e = a + 1;
    const bufs = ['{"docs":[']; for (let i = a; i < e; i++) { if (i > a) bufs.push(","); bufs.push(R.raw(i)); } bufs.push("]}");
    out.push([put(lang, kind, bufs), ids[a], ids[e - 1], e - a]);
  }
  return out;
}

// ---------------------------------------------------------------- فهرس الكلمات بمواضعها
// لكل كلمة سجلّ: لكل حديث رمز (في أي حقل وردت، وهل وردت مرة واحدة) ثم الفرق عن المعرّف السابق، ثم مواضعها في كل حقل.
// الكلمات مرتبة بمفتاحها: الكلمة بلا الحرف المتصل بأولها، فتقع «العلم» و«والعلم» و«بعلم» متجاورة، ويكفي للبحث جزء واحد غالبًا.
const FIELDS = ["title", "hadith_text", "explanation"];
function indexWords(lang, R, ids, kb) {
  const tokf = lang === "ar" ? C.tokAr : C.tokTr, no = new Map(), words = [], start = [];
  let tok = new Int32Array(1 << 20), n = 0; const rows = [];
  for (let i = 0; i < R.n; i++) {
    const d = JSON.parse(R.raw(i).toString("utf8")); rows.push([d.id, d.title, d.grade]);
    for (const f of FIELDS) {
      start.push(n);
      for (const t of tokf(d[f] || "")) {
        let x = no.get(t); if (x === undefined) { x = words.length; no.set(t, x); words.push(t); }
        if (n === tok.length) { const t2 = new Int32Array(n * 2); t2.set(tok); tok = t2; }
        tok[n++] = x;
      }
    }
  }
  start.push(n);
  const first = new Int32Array(words.length + 1); for (let i = 0; i < n; i++) first[tok[i] + 1]++; for (let i = 0; i < words.length; i++) first[i + 1] += first[i];
  const occ = new Int32Array(n), at = first.slice(); for (let i = 0; i < n; i++) occ[at[tok[i]]++] = i;
  const keys = words.map(w => key(lang, w)), order = words.map((_, i) => i).sort((a, b) => keys[a] < keys[b] ? -1 : keys[a] > keys[b] ? 1 : words[a] < words[b] ? -1 : 1);
  const posting = x => {
    let out = "", prev = 0, k = 0, i = first[x]; const last = first[x + 1];
    while (i < last) {
      let f = [null, null, null], doc = -1;
      for (; i < last; i++) {
        let lo = k, hi = start.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (start[m] <= occ[i]) lo = m; else hi = m; }
        const d = Math.floor(lo / 3); if (doc >= 0 && d !== doc) break;
        doc = d; k = lo; (f[lo % 3] = f[lo % 3] || []).push(occ[i] - start[lo]);
      }
      let mask = 0, one = 0, pos = "";
      f.forEach((p, j) => { if (!p) return; mask |= 1 << j; if (p.length === 1) one |= 1 << j; else pos += num(p.length); let q = 0; for (const v of p) { pos += num(v - q); q = v; } });
      out += CH[mask | one << 3] + num(ids[doc] - prev) + pos; prev = ids[doc];
    }
    return out;
  };
  const post = order.map(posting), sizes = order.map((x, i) => Buffer.byteLength(words[x]) + post[i].length + 2);
  const total = sizes.reduce((a, b) => a + b, 0), want = total / Math.max(1, Math.round(total / (kb * 1024))), out = [];
  for (let a = 0, e; a < order.length; a = e) {                             // كلمات المفتاح الواحد لا تتفرق في جزأين
    let s = 0; for (e = a; e < order.length && (s < want || keys[order[e]] === keys[order[e - 1]]); e++) s += sizes[e];
    out.push([put(lang, "words", [JSON.stringify({ w: order.slice(a, e).map(x => words[x]).join(" "), p: post.slice(a, e).join(" ") })]), keys[order[a]]]);
  }
  return { words: out, rows };
}

// ---------------------------------------------------------------- الأبواب: شجرة واحدة صغيرة، وقوائم الأحاديث بعناوينها في ملفات قليلة
function buildLists(lang, cats, rows, kb) {
  const pos = new Map(rows.map((r, i) => [r[0], i]));
  const gaps = a => { let q = 0; return a.map(v => { const g = v - q; q = v; return g; }); };
  const ids = gaps(rows.map(r => Number(r[0])));
  if (!cats) return { tree: put(lang, "tree", [JSON.stringify({ cats: null, ids })]), lists: [] };
  // عدد كل باب وترتيبه كما كانت الصفحة تحسبهما: الموجود في البيانات فقط، بترتيب ملف المصدر
  const list = new Map(cats.cats.map(c => [c.id, (cats.lists[c.id] || []).filter(id => pos.has(id)).map(id => pos.get(id)).sort((a, b) => a - b)]));
  const kids = new Map(); for (const c of cats.cats) { const p = c.parent || ""; kids.set(p, [...(kids.get(p) || []), c.id]); }
  const order = [], seen = new Set(); (function walk(p) { for (const id of kids.get(p) || []) if (!seen.has(id)) { seen.add(id); order.push(id); walk(id); } })("");
  for (const c of cats.cats) if (!seen.has(c.id)) order.push(c.id);       // باب لا يصل إليه أصله
  const max = kb * 1024, out = [], inFile = new Map(); let cur = [], have = new Set(), size = 0;
  const flush = () => {
    if (!cur.length) return;
    const at = [...have].sort((a, b) => a - b), no = new Map(at.map((p, i) => [p, i]));
    for (const id of cur) inFile.set(id, out.length);
    out.push(put(lang, "lists", [JSON.stringify({ rows: at.map(p => rows[p]), cats: Object.fromEntries(cur.map(id => [id, gaps(list.get(id).map(p => no.get(p)))])) })]));
    cur = []; have = new Set(); size = 0;
  };
  for (const id of order) {
    const l = list.get(id); if (!l.length) continue;
    const add = l.reduce((s, p) => s + 3 + (have.has(p) ? 0 : Buffer.byteLength(JSON.stringify(rows[p]))), 0);
    if (size && size + add > max) flush();
    const extra = l.reduce((s, p) => s + 3 + (have.has(p) ? 0 : Buffer.byteLength(JSON.stringify(rows[p]))), 0);
    cur.push(id); l.forEach(p => have.add(p)); size += extra;
  }
  flush();
  const tree = cats.cats.map(c => [c.id, c.parent || null, c.title, list.get(c.id).length, inFile.has(c.id) ? inFile.get(c.id) : -1]);
  return { tree: put(lang, "tree", [JSON.stringify({ cats: tree, ids })]), lists: out };
}

// ---------------------------------------------------------------- التشغيل
const manPath = path.join(DATA, "manifest.json"), man = JSON.parse(fs.readFileSync(manPath, "utf8")), had = JSON.stringify(man.parts || null);
const OUT = path.join(DATA, "parts"), TMP = OUT + ".new", t0 = Date.now(), report = {};
if (!CHECK) { fs.rmSync(TMP, { recursive: true, force: true }); fs.mkdirSync(TMP, { recursive: true }); }
const catFile = man.cats && man.cats.file ? fs.readFileSync(path.join(DATA, man.cats.file)) : null, cats = catFile && JSON.parse(catFile.toString("utf8"));
if (catFile && sha(catFile) !== man.cats.sha256) die("ملف الأبواب لا يطابق بصمته في manifest.json: " + man.cats.file);
const parts = { v: 1, core: sha(fs.readFileSync(CORE)).slice(0, 10), langs: {} };
const readIds = (R, name) => {
  const ids = []; for (let i = 0; i < R.n; i++) {
    const m = /^\{"id":"(0|[1-9]\d{0,6})"/.exec(R.raw(i).toString("latin1", 0, 20)); if (!m) die(`معرّف غير متوقع في ${name} (السجل ${i + 1})`);
    if (i && +m[1] <= ids[i - 1]) die(`الأحاديث في ${name} ليست مرتبة بمعرّفاتها تصاعديًّا (${ids[i - 1]} ثم ${m[1]})، والأجزاء تعتمد على هذا الترتيب`);
    ids.push(+m[1]);
  } return ids;
};
for (const lang of ["ar", "tr"]) {
  const m = man.files[lang], R = records(path.join(DATA, m.file)), M = records(path.join(DATA, m.more_file));
  if (R.sha !== m.sha256 || M.sha !== m.more_sha256) die(`ملف بيانات ${lang} لا يطابق بصمته في manifest.json؛ أعد توليد البيانات بـ build_data.py`);
  if (R.n !== m.count) die(`عدد أحاديث ${lang} (${R.n}) يخالف manifest.json (${m.count})`);
  const whole = m.bytes + m.more_bytes <= WHOLE_MB * 1048576, S = whole ? SIZE : SMALL, ids = readIds(R, m.file), W = indexWords(lang, R, ids, S.words);
  const T = buildLists(lang, cats && cats.langs && cats.langs[lang] || null, W.rows, S.lists);
  // ترتيب الأسماء هنا هو ترتيب حفظها في الخلفية: ما يخدم أول بحث أولًا
  parts.langs[lang] = { n: R.n, whole, src: [m.sha256, m.more_sha256, man.cats ? man.cats.sha256 : ""].map(x => x.slice(0, 10)).join(" "),
    tree: T.tree, words: W.words, docs: blocks(lang, "docs", R, ids, S.docs), lists: T.lists, more: blocks(lang, "more", M, readIds(M, m.more_file), S.more).map(x => x.slice(0, 3)) };
  const p = parts.langs[lang]; report[lang] = { docs: p.docs.length, words: p.words.length, lists: p.lists.length, tree: 1, more: p.more.length, whole };
}
const total = [...files.values()].reduce((a, b) => a + b, 0);
if (CHECK) {
  const disk = fs.existsSync(OUT) ? fs.readdirSync(OUT) : [], bad = [];
  if (had !== JSON.stringify(parts)) bad.push("قائمة الأجزاء في manifest.json قديمة");
  for (const f of files.keys()) if (!disk.includes(f)) bad.push("جزء ناقص: " + f); else if (sha(fs.readFileSync(path.join(OUT, f))).slice(0, 10) !== f.slice(-15, -5)) bad.push("جزء محتواه لا يطابق اسمه: " + f);
  for (const f of disk) if (!files.has(f)) bad.push("ملف لا يخص هذه البيانات: " + f);
  if (bad.length) { console.error("✗ أجزاء الموسوعة لا تطابق البيانات أو نواة البحث:\n  - " + bad.slice(0, 8).join("\n  - ") + "\nشغّل: node hadith-finder/tools/build_index.mjs"); process.exit(1); }
  console.log(`✓ أجزاء الموسوعة مطابقة للبيانات ونواة البحث (${files.size} جزءًا)`);
} else {
  man.parts = parts; fs.rmSync(OUT, { recursive: true, force: true }); fs.renameSync(TMP, OUT); fs.writeFileSync(manPath, JSON.stringify(man));
  console.log(JSON.stringify({ parts: files.size, mb: +(total / 1048576).toFixed(1), seconds: +((Date.now() - t0) / 1000).toFixed(1), ...report }));
}
