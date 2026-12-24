#!/usr/bin/env node
// يثبت أن الموسوعة بالأجزاء تعطي ما كان يعطيه الفهرس الكامل، بلا أي فرق:
//   node hadith-finder/tools/check_same.mjs [--data DIR] [--n 2500]
// المرجع: المحرك الذي يحمّل اللغة كاملة ويبني فهرسها (hadith-finder/src/engine.js مع النواة نفسها).
// يقارن لكل لغة: نتائج آلاف الاستعلامات (المعرّفات والترتيب والدرجات والتظليل)، وقوائم الأبواب وأعدادها، والسابق والتالي،
// وحديث اليوم لـ400 يوم، ونص كل حديث وفوائده حرفًا حرفًا. يخرج برمز 1 عند أول فرق.
import fs from "node:fs"; import path from "node:path"; import vm from "node:vm"; import assert from "node:assert/strict";
import { createRequire } from "node:module"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, "..", "..");
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const DATA = path.resolve(arg("data", path.join(ROOT, "hadith-finder", "data"))), WANT = Number(arg("n", "2500"));
const C = createRequire(import.meta.url)(path.join(ROOT, "src", "assets", "hadith-core.js"));

// ---- المحركان في Node بالملفات نفسها التي يحمّلها المتصفح، وfetch يقرأ من القرص ويعدّ الأجزاء المطلوبة
export const asked = [];
globalThis.fetch = async u => {
  const f = path.join(DATA, decodeURIComponent(new URL(u).pathname)); asked.push(path.basename(f));
  return fs.existsSync(f) ? new Response(fs.readFileSync(f)) : new Response("", { status: 404 });
};
function engine(file, name) {
  vm.runInThisContext(fs.readFileSync(path.join(ROOT, file), "utf8"), { filename: file });
  const wait = new Map(); let n = 0;
  const E = globalThis[name](C, m => { const p = wait.get(m.id); if (!p) return; wait.delete(m.id); m.ok ? p[0](m.result) : p[1](new Error(m.error)); });
  return (cmd, x) => new Promise((ok, no) => { wait.set(++n, [ok, no]); E.handle({ id: n, cmd, ...x }); });
}
const old = engine("hadith-finder/src/engine.js", "makeEngine"), now = engine("src/assets/hadith-parts.js", "makePartsEngine");
let s = 20261224; const rnd = () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff, at = a => a[Math.floor(rnd() * a.length)];
const url = "http://x/manifest.json", man = await old("init", { url }); await now("init", { url });
const noMarks = t => t.replace(/[\u064B-\u0652\u0670\u0640]/g, ""), words = t => t.split(/\s+/).filter(Boolean), report = {};

function queries(lang, docs) {
  const Q = new Set(["", " ", "ا", "a", "و", "؟!", "...", "12", "في", "من", "bu", "ve"]), F = ["title", "hadith_text", "explanation"], tok = lang === "ar" ? C.tokAr : C.tokTr;
  const phrase = (n, f = at(F)) => { for (;;) { const w = words(at(docs)[f]); if (w.length < n) continue; const i = Math.floor(rnd() * (w.length - n + 1)); return w.slice(i, i + n); } };
  const some = (k, make) => { for (let i = 0; i < Math.ceil(k * WANT); i++) { const q = make(i); Q.add(i % 2 ? noMarks(q) : q); } };
  const freq = new Map(); for (const d of docs) for (const t of new Set(F.flatMap(f => tok(d[f])))) freq.set(t, (freq.get(t) || 0) + 1);
  const top = [...freq].sort((a, b) => b[1] - a[1]).map(x => x[0]), odd = lang === "ar" ? ["ظغظغ", "خخشث", "ضطظغذ"] : ["qxzw", "wxqq", "zzqxw"];
  top.slice(0, 80).forEach(t => Q.add(t)); for (let i = 0; i < 40; i++) Q.add(at(top.slice(0, 30)) + " " + at(top.slice(0, 30)) + (i % 2 ? " " + at(top.slice(0, 60)) : ""));
  some(.16, () => phrase(1)[0]);                                                        // كلمة
  for (const n of [2, 3, 4, 5, 6]) some(.075, () => phrase(n).join(" "));                // عبارة متتالية
  some(.08, () => { const w = phrase(1)[0]; return w.slice(0, 2 + Math.floor(rnd() * 3)); });       // أول الكلمة
  some(.06, () => phrase(1)[0].slice(0, 3) + " " + phrase(1)[0].slice(0, 4));
  some(.09, i => { const w = phrase(3 + i % 4); w[Math.floor(rnd() * w.length)] = i % 3 ? at(odd) : phrase(1)[0]; return w.join(" "); });   // كلمة لا توافق
  some(.07, () => { const w = phrase(6); return [w[0], w[2], w[5]].join(" "); });         // متفرقة
  some(.05, () => phrase(1)[0] + " " + phrase(1)[0]); some(.03, () => [1, 2, 3, 4].map(() => phrase(1)[0]).join(" "));
  some(.03, () => phrase(13 + Math.floor(rnd() * 6)).join(" "));                          // أطول من 12 كلمة
  some(.02, () => at(odd) + " " + at(odd)); some(.01, () => at(odd) + phrase(1)[0]);
  if (lang === "ar") some(.09, i => "وفبلك"[i % 5] + (i % 3 ? "" : "ال") + noMarks(phrase(1)[0])); else some(.06, i => i % 2 ? phrase(2).join(" ").toUpperCase() : phrase(1)[0].normalize("NFD"));
  while (Q.size < WANT) Q.add(phrase(1 + Math.floor(rnd() * 4)).join(" "));
  return [...Q];
}

for (const lang of ["ar", "tr"]) {
  const R = report[lang] = {}, src = JSON.parse(fs.readFileSync(path.join(DATA, man.files[lang].file), "utf8")).docs, IDX = (await old("index", { lang })).rows, pos = new Map(IDX.map((x, i) => [x.id, i]));
  // البحث
  const Q = queries(lang, src), t = { old: 0, now: 0 }, kinds = { results: 0, none: 0, partial: 0, truncated: 0, over1000: 0, explanationOnly: 0 };
  for (const q of Q) {
    const a0 = performance.now(), a = await old("search", { lang, q }), a1 = performance.now(), b = await now("search", { lang, q }); t.old += a1 - a0; t.now += performance.now() - a1;
    assert.deepEqual(b, a, `اختلفت نتيجة البحث (${lang}): «${q}»`);
    kinds[a.hits.length ? "results" : "none"]++; if (a.partial) kinds.partial++; if (a.truncated) kinds.truncated++; if (a.hits.length > 1000) kinds.over1000++; if (a.hits.length && !a.nMain) kinds.explanationOnly++;
  }
  Object.assign(R, { queries: Q.length, ...kinds, avg_ms_old: +(t.old / Q.length).toFixed(2), avg_ms_now: +(t.now / Q.length).toFixed(2) });
  // النصوص والفوائد حرفًا حرفًا، وجملة ما في الأجزاء هو ما في المصدر بترتيبه
  const need = [lang], ids = src.map(d => d.id), P = man.parts.langs[lang], raw = f => fs.readFileSync(path.join(DATA, f), "utf8");
  for (const [kind, file] of [["docs", man.files[lang].file], ["more", man.files[lang].more_file]]) {
    const whole = raw(file), body = whole.slice(whole.indexOf(',"docs":[') + 9, -2);
    assert.equal(P[kind].map(b => raw("parts/" + b[0]).slice(9, -2)).join(","), body, `نصوص الأجزاء (${kind}) تخالف ملف المصدر ${file}`);
  }
  for (let i = 0; i < ids.length; i += 300) assert.deepEqual((await now("docs", { ids: ids.slice(i, i + 300), need })).map(x => x[lang]), src.slice(i, i + 300));
  for (let i = 0; i < ids.length; i += 300) assert.deepEqual(await now("more", { lang, ids: ids.slice(i, i + 300) }), await old("more", { lang, ids: ids.slice(i, i + 300) }));
  assert.deepEqual(await now("docs", { ids: ["0", "9999999", "00" + ids[0], ids[3]], need }), [["0"], ["9999999"], ["00" + ids[0]], [ids[3], src[3]]].map(([id, d]) => ({ id, ar: null, tr: null, [lang]: d || null })));
  R.texts = ids.length;
  // «جميع الأحاديث» والأبواب: العدد والسطور بترتيبها، والسابق والتالي في كل قائمة
  const cats = (await old("cats", { lang })) || { cats: [], lists: {} }, tree = await now("cats", { lang });
  const lists = new Map([["all", IDX.map(x => x.id)], ...cats.cats.map(c => ["c" + c.id, (cats.lists[c.id] || []).filter(id => pos.has(id)).sort((a, b) => pos.get(a) - pos.get(b))])]);
  assert.deepEqual(tree && tree.cats, cats.cats.length ? cats.cats.map(c => ({ id: c.id, parent: c.parent || null, title: c.title, n: lists.get("c" + c.id).length })) : null);
  let near = 0;
  for (const [ctx, l] of lists) {
    const got = []; let total = 0; for (let i = 0; i === 0 || i < l.length; i += 40) { const r = await now("list", { lang, ctx, from: i, to: i + 40 }); total = r.total; got.push(...r.rows); }
    assert.equal(total, l.length); assert.deepEqual(got, l.map(id => IDX[pos.get(id)]), "قائمة " + ctx);
    const step = ctx === "all" ? 1 : Math.max(1, Math.floor(l.length / 25));
    for (let i = 0; i < l.length; i = i + step < l.length || i === l.length - 1 ? i + step : l.length - 1) { near++; assert.deepEqual(await now("near", { lang, ctx, near: l[i] }), { i, n: l.length, prev: l[i - 1] || null, next: l[i + 1] || null }, `السابق والتالي في ${ctx} للحديث ${l[i]}`); }
  }
  const out = l => IDX.find(x => !l.includes(x.id)); for (const [ctx, l] of [...lists].slice(1, 30)) { const x = out(l); if (x) assert.equal((await now("near", { lang, ctx, near: x.id })).i, -1); }
  assert.deepEqual(await now("list", { lang, ctx: "c999999", from: 0, to: 40 }), { total: 0, rows: [] });
  Object.assign(R, { categories: cats.cats.length, near });
  // حديث اليوم لـ400 يوم متتالية، والمفضلة (الموجود فقط)
  const day0 = Math.floor(Date.UTC(2026, 11, 1) / 864e5);
  for (let d = day0; d < day0 + 400; d++) { const i = (d * 2654435761 % 4294967296) % IDX.length; assert.deepEqual((await now("rows", { lang, at: [i] })).rows, [IDX[i]]); }
  const fav = [...Array(200)].map((_, i) => i % 4 ? at(ids) : String(1 + Math.floor(rnd() * 70000)));
  assert.deepEqual((await now("has", { lang, ids: fav })).has, fav.map(id => pos.has(id)));
  assert.deepEqual((await now("rows", { lang, ids: fav })).rows, fav.map(id => pos.has(id) ? IDX[pos.get(id)] : null));
  R.days = 400;
}
console.log(JSON.stringify(report, null, 1)); console.log("✓ لا فرق بين الموسوعة بالأجزاء والفهرس الكامل");
