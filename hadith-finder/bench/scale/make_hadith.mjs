// يولّد موسوعة اصطناعية بحجم مضاعف لقياس السرعة. كلمات بلا معنى، ليست أحاديث ولا تُنشر ولا تدخل docs.
// الأطوال والتكرار وبنية الأبواب مأخوذة من إحصاء البيانات الحقيقية (أرقام فقط، لا نصوص).
//   node make_hadith.mjs --factor 10 --out DIR [--langs ar,tr] [--rev 2]
// --rev 2: إصدار ثانٍ من البيانات نفسها (تعديل نحو 1% من الأحاديث وإضافة مثل ذلك) لقياس كلفة التحديث.
import fs from "node:fs"; import path from "node:path"; import crypto from "node:crypto"; import { makeProbe } from "./probe.mjs";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const F = Number(arg("factor", "1")), OUT = arg("out"), REV = Number(arg("rev", "1")), LANGS = arg("langs", "ar,tr").split(",");
if (!OUT || !(F > 0)) { console.error("الاستعمال: node make_hadith.mjs --factor 10 --out DIR"); process.exit(2); }
if (/(^|\/)docs(\/|$)|hadith-finder\/data/.test(path.resolve(OUT))) { console.error("البيانات الاصطناعية لا تُكتب في docs ولا في hadith-finder/data"); process.exit(2); }
fs.mkdirSync(OUT, { recursive: true });

function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// قيمة من توزيع معرَّف بنقاطه المئوية (بين كل نقطتين خطّ على مقياس لوغاريتمي)
const PCT = [0, .05, .1, .25, .5, .75, .9, .95, .99, 1];
const quant = (q, u) => { let i = 0; while (i < PCT.length - 2 && u > PCT[i + 1]) i++; const t = (u - PCT[i]) / (PCT[i + 1] - PCT[i]), a = q[i] + 1, b = q[i + 1] + 1; return Math.max(0, Math.round(a * Math.pow(b / a, t) - 1)); };

const P = {
  ar: { docs: 3582, version: "0.0.", vocab: 47929, tokens: 647362, beta: 0.55,
    title: [2, 4, 5, 8, 12, 17, 24, 28, 36, 57], text: [4, 18, 20, 26, 38, 59, 98, 146, 334, 1300], expl: [10, 28, 35, 52, 83, 130, 200, 270, 480, 2000],
    wm: [0, 1, 1, 1, 12, 32, 62, 83, 165, 1080], ben: [0, 13, 17, 29, 50, 88, 138, 177, 287, 1470], benShare: 1, copy: [.13, .05], formula: .013,
    cats: 493, grades: [["مصطنع", .9], ["مصطنع ثان", .08], ["درجة مصطنعة طويلة للقياس فقط", .02]], takhrij: "بيان مصطنع", header: "بيانات اصطناعية لقياس السرعة فقط؛ ليست أحاديث." },
  tr: { docs: 2150, version: "0.0.", vocab: 40556, tokens: 476508, beta: 0.57,
    title: [2, 7, 9, 13, 19, 30, 44, 59, 174, 833], text: [12, 23, 26, 33, 51, 82, 138, 198, 394, 933], expl: [8, 28, 35, 53, 86, 145, 242, 335, 577, 1425],
    wm: null, ben: [4, 30, 40, 65, 100, 175, 270, 335, 500, 790], benShare: .39, copy: [.12, .05], formula: .009,
    cats: 433, grades: [["[Yapay Veri]", .92], ["[Yapay Veri İki]", .08]], takhrij: "Yalnız ölçüm için yapay kayıt", header: "Yalnızca hız ölçümü için yapay veri; hadis değildir." }
};

// ---------------------------------------------------------------- كلمات بلا معنى، بلا تكرار، بصرف يشبه العربية والتركية
function makeWords(lang, n, rnd) {
  const words = [], seen = new Set();
  const L = lang === "ar" ? "ندرسمعقحتجخشصضطظغزثذهي" : "aeiklmnrtsydubzgpvhc", V = "aeiou";
  const suf = lang === "ar" ? ["ه", "ها", "هم", "ون", "ين", "ات", "نا", "ته", "وا", "ي", "ان", "تم", ""] : ["lar", "ler", "in", "de", "den", "mis", "dir", "i", "e", "nda", "yla", "siz", "mak", "tigi", "acak", ""];
  const pick = s => s[Math.floor(rnd() * s.length)], nRoot = Math.round((lang === "ar" ? 6500 : 1750) * Math.sqrt(n / 48000)), roots = [];
  while (roots.length < nRoot) { const r = lang === "ar" ? pick(L) + pick(L) + pick(L) : pick("bcdghkmnprstvyz") + pick(V) + pick("bcdghklmnprstvyz"); roots.push(r); }
  const root = () => roots[Math.floor(Math.pow(rnd(), 2.2) * roots.length)];
  const PRE = "وووووووووفففففبببلللك";
  for (let r = 0; words.length < n; r++) {
    let w; const k = words.length;
    if (lang === "ar" && k > 60 && rnd() < .43) {
      const base = rnd() < .66 ? words[Math.floor(Math.pow(rnd(), 1.6) * k)] : root() + pick(suf);
      if (/^[وفبلك]/.test(base) && rnd() < .8) continue; w = pick(PRE) + base;
    } else if (k < 60) w = lang === "ar" ? root().slice(0, 2 + (k % 3 > 0 ? 1 : 0)) : root().slice(0, 2 + (k % 2));
    else { w = root(); const m = k < 2000 ? 1 : k < 12000 ? 1.6 : lang === "ar" ? 1.5 : 2.1; for (let i = 0; i < m; i++) if (rnd() < m - i) w += rnd() < .5 ? pick(L) : pick(suf); }
    if (w.length < 2 || seen.has(w) || (lang === "ar" && /^[وفبكل]?ال|^[وف]?لل/.test(w))) continue;
    seen.add(w); words.push(w);
  }
  return words;
}
const HAR = ["\u064E", "\u0650", "\u064F", "\u0652", "\u064E", "\u0651\u064E"];
function vocalised(w, h) { let s = ""; for (let i = 0; i < w.length; i++) { s += w[i]; h = (h * 31 + 7) >>> 0; if (h % 10 < 8) s += HAR[(h >>> 4) % HAR.length]; } return s; }
const Q = 1.7;   // احتمال الكلمة ذات الرتبة r يتناسب مع 1/(r+Q)، كما في النص الحقيقي
// حجم المعجم الاسمي الذي يعطي عند سحب n كلمة العددَ المطلوب من الكلمات المختلفة
function nominal(n, want) {
  const distinct = v => { const c = 1 / Math.log((v + Q) / Q); let s = 0; for (let r = 0; r < v;) { const nx = Math.min(v, Math.max(r + 1, Math.floor(r * 1.02))); s += (nx - r) * (1 - Math.exp(-n * c / (r + Q))); r = nx; } return s; };
  let lo = want, hi = want * 8; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (distinct(m) < want) lo = m; else hi = m; } return Math.round(lo);
}

// ---------------------------------------------------------------- كتابة ملف JSON كبير على دفعات مع بصمته
function writer(file) {
  const fd = fs.openSync(file, "w"), h = crypto.createHash("sha256"); let buf = [], n = 0, bytes = 0;
  const flush = () => { if (!buf.length) return; const b = Buffer.from(buf.join("")); fs.writeSync(fd, b); h.update(b); bytes += b.length; buf = []; n = 0; };
  return { put(s) { buf.push(s); n += s.length; if (n > 1 << 22) flush(); }, end() { flush(); fs.closeSync(fd); return { sha256: h.digest("hex"), bytes }; } };
}

const N = Math.round(P.ar.docs * F), ids = [], idr = rng(77);
for (let i = 0, id = 1751; i < N; i++) { ids.push(id); id += 1 + (idr() < .8 ? Math.floor(idr() * 6) : Math.floor(idr() * 80)); }
if (ids[N - 1] > 9999999) throw new Error("المعرّف تجاوز سبعة أرقام");
const man = { schema: 1, files: {}, generator: { script: "hadith-finder/bench/scale/make_hadith.mjs", synthetic: true, factor: F, rev: REV } };
const stats = {}, probe = {}, arText = new Map(), cats = { schema: 1, meta: { note: "أبواب اصطناعية للقياس فقط" }, langs: {} };
const changed = i => REV > 1 && i % 100 === 37, extra = REV > 1 ? Math.max(1, Math.round(N / 100)) : 0;

for (const lang of LANGS) {
  const p = P[lang], rnd = rng(lang === "ar" ? 1001 : 2002), target = Math.round(p.vocab * Math.pow(F, F > 1 ? p.beta : .62));
  const V = nominal(p.tokens * F * .5, target), words = makeWords(lang, V, rng(lang === "ar" ? 11 : 22)), lnV = Math.log((V + Q) / Q);
  const FORMULA = [4, 0, 2, 5];   // عبارة تتكرر في أكثر الأحاديث، كصيغة الصلاة على النبي في النص الحقيقي: أثقل استعلام
  const voc = lang === "ar" ? words.map((w, i) => vocalised(w, i * 2654435761 >>> 0)) : null;
  // «ال» التعريف تظهر في النص وتزيلها النواة
  const show = (w, v, u) => lang === "ar" ? (u < .12 && words[w].length > 2 && !/^[وفبكل]/.test(words[w]) ? "ال" : "") + (v ? voc[w] : words[w]) : words[w];
  const ring = new Int32Array(1 << 20); let rn = 0;
  function field(len, doc, vocal, lines) {
    const from = doc.length, out = []; let run = 0, at = 0, src = null;
    while (doc.length - from < len) {
      let w;
      if (run > 0) { run--; w = src === "f" ? FORMULA[at++] : src === "d" ? doc[at++] : ring[at++ & (ring.length - 1)]; }
      else {
        const u = rnd();
        if (u < p.formula) { src = "f"; run = 4; at = 0; continue; }
        if (u < p.formula + p.copy[0] && from > 8) { src = "d"; run = 2 + Math.floor(rnd() * 9); at = Math.floor(rnd() * Math.max(1, from - run)); continue; }
        if (u < p.formula + p.copy[0] + p.copy[1] && rn > 5000) { src = "g"; run = 2 + Math.floor(rnd() * 9); at = Math.floor(rnd() * Math.min(rn - run, ring.length - 20)); continue; }
        w = Math.min(V - 1, Math.floor(Q * Math.exp(rnd() * lnV) - Q));
      }
      doc.push(w); ring[rn++ & (ring.length - 1)] = w;
      const r = rnd(); out.push(show(w, vocal, rnd()) + (r < .06 ? "،" : r < .1 ? "." : ""));
      if (lines && r > 1 - lines) out[out.length - 1] += "\n";
    }
    return out.join(" ").replace(/\n /g, "\n");
  }
  const every = lang === "ar" ? 1 : P.ar.docs / P.tr.docs, list = []; for (let k = 0; Math.floor(k * every) < N; k++) list.push(Math.floor(k * every));
  const ver = p.version + REV, f1 = `hadith-${lang}.v${ver}.json`, f2 = `hadith-${lang}-more.v${ver}.json`, A = writer(path.join(OUT, f1)), B = writer(path.join(OUT, f2));
  const meta = { header: p.header, synthetic: true, lang, version: ver }; A.put(`{"meta":${JSON.stringify(meta)},"docs":[`); B.put(`{"meta":${JSON.stringify(meta)},"docs":[`);
  let c1 = 0, c2 = 0, wmN = 0; const kept = [], sample = [], every2 = Math.max(1, Math.floor(list.length / 3000));
  const emit = (id, i) => {
    const doc = [], vocal = lang === "ar" && rnd() < .5, pickQ = q => quant(q, rnd());
    const title = field(pickQ(p.title), doc, false, 0), text = field(pickQ(p.text), doc, vocal, .002); let expl = field(pickQ(p.expl), doc, false, .012);
    if (i >= 0 && changed(i)) expl += " " + words[(i * 7) % V] + " " + words[(i * 13) % V];
    let u = rnd(), g = p.grades[0][0]; for (const [name, share] of p.grades) { if (u < share) { g = name; break; } u -= share; }
    const tk = p.takhrij + (rnd() < .25 ? " " + words[Math.floor(rnd() * 200)] + " " + words[Math.floor(rnd() * 200)] : ""), d = { id: String(id), title, hadith_text: text, explanation: expl, grade: g, takhrij: tk, link: `https://synthetic.invalid/${lang}/browse/hadith/${id}` };
    if (lang === "ar") { if (LANGS.includes("tr") && F <= 10) arText.set(id, text); } else d.hadith_text_ar = arText.get(id) || text;
    if (i >= 0 && c1 % every2 === 0) sample.push(d);
    A.put((c1++ ? "," : "") + JSON.stringify(d)); kept.push(id);
    if (rnd() < p.benShare) { const m = { id: String(id) }; if (p.wm) { m.word_meanings = field(pickQ(p.wm), [], false, .1); if (m.word_meanings) wmN++; } m.benefits = field(pickQ(p.ben), [], false, .06); B.put((c2++ ? "," : "") + JSON.stringify(m)); }
  };
  for (const i of list) emit(ids[i], i);
  for (let k = 0, id = ids[N - 1]; k < Math.round(extra * list.length / N); k++) emit(id += 3, -1);
  A.put("]}\n"); B.put("]}\n"); const a = A.end(), b = B.end();
  man.files[lang] = { file: f1, version: ver, updated: "2026-01-0" + REV, count: c1, source: "synthetic", check_url: "synthetic", sha256: a.sha256, bytes: a.bytes, source_sha256: "0".repeat(64), more_file: f2, more_count: c2, more_fields: p.wm ? ["word_meanings", "benefits"] : ["benefits"], more_non_empty: p.wm ? { word_meanings: wmN, benefits: c2 } : { benefits: c2 }, more_sha256: b.sha256, more_bytes: b.bytes };
  // الأبواب: شجرة من 7 أصول، وكل حديث في باب أو بابين، ويُحسب في كل باب فوقهما
  const cr = rng(lang === "ar" ? 5 : 6), nc = Math.round(p.cats * Math.sqrt(F)), cs = [], depth = [], lists = {};
  for (let k = 0; k < nc; k++) { let par = -1; if (k >= 7) do par = Math.floor(Math.pow(cr(), 1.8) * k); while (depth[par] > 3); depth.push(par < 0 ? 0 : depth[par] + 1); cs.push({ id: String(k + 1), parent: par < 0 ? null : String(par + 1), title: [0, 1, 2].slice(0, 2 + (cr() < .5 ? 1 : 0)).map(() => words[Math.floor(cr() * 3000)]).join(" "), n: 0 }); lists[k + 1] = new Set(); }
  for (const id of kept) for (let t = 0, m = 1 + (cr() < .35 ? 1 : 0); t < m; t++) for (let c = cs[Math.floor(Math.pow(cr(), 1.35) * nc)]; c; c = c.parent && cs[c.parent - 1]) lists[c.id].add(String(id));
  for (const c of cs) { lists[c.id] = [...lists[c.id]]; c.n = lists[c.id].length; }
  cats.langs[lang] = { cats: cs, lists }; probe[lang] = makeProbe(sample, cats.langs[lang]); stats[lang] = { docs: c1, vocabNominal: V, vocabTarget: target, bytes: a.bytes, moreBytes: b.bytes, cats: nc };
}
const cf = `hadith-cats.v20260101.${REV}.json`, W = writer(path.join(OUT, cf)); W.put(JSON.stringify(cats)); const cw = W.end();
man.cats = { file: cf, fetched_at: "2026-01-01T00:00:00Z", source: "synthetic", sha256: cw.sha256, bytes: cw.bytes };
fs.writeFileSync(path.join(OUT, "manifest.json"), JSON.stringify(man)); if (LANGS.length === 2) fs.writeFileSync(path.join(OUT, "probe.json"), JSON.stringify(probe));
console.log(JSON.stringify({ out: path.resolve(OUT), factor: F, rev: REV, stats }));
