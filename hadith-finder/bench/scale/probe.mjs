// قائمة ثابتة من الاستعلامات والأبواب والأحاديث يقيس بها measure.py (نفسها قبل التغيير وبعده).
//   node probe.mjs DATA_DIR > probe.json      (المولّد الاصطناعي يكتبها بنفسه)
import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";

export function makeProbe(docs, cat) {
  let s = 99; const rnd = () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  const clean = t => t.replace(/[\u064B-\u0652\u0670]/g, "").split(/\s+/).map(w => w.replace(/[^\p{L}]/gu, "")).filter(w => w.length > 2);
  const freq = new Map(); for (const d of docs) for (const w of clean(d.title)) freq.set(w, (freq.get(w) || 0) + 1);
  const top = [...freq].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).map(x => x[0]), out = [];
  const phrase = (f, n) => { for (;;) { const w = clean(docs[Math.floor(rnd() * docs.length)][f]); if (w.length > n) { const a = Math.floor(rnd() * (w.length - n)); return w.slice(a, a + n).join(" "); } } };
  for (let i = 0; i < 10; i++) out.push(phrase("title", 1));
  for (let i = 0; i < 8; i++) out.push(phrase("title", 2));
  for (let i = 0; i < 6; i++) out.push(phrase("hadith_text", 2));
  for (let i = 0; i < 6; i++) out.push(phrase("title", 3));
  for (let i = 0; i < 4; i++) out.push(phrase("explanation", 3));
  out.push(top[0], top[3], top[0] + " " + top[1], phrase("title", 1) + " " + phrase("hadith_text", 1));
  const kids = new Set(cat.cats.map(c => c.parent)), size = c => cat.lists[c.id].length ?? cat.lists[c.id].size, leaf = cat.cats.filter(c => !kids.has(c.id) && size(c) >= 5).sort((a, b) => Math.abs(size(a) - 30) - Math.abs(size(b) - 30) || a.id - b.id);
  return { queries: out, first: out[12], leafs: leaf.slice(0, 5).map(c => c.id), root: cat.cats.filter(c => !c.parent).sort((a, b) => size(b) - size(a))[0].id, ids: [0.2, 0.5, 0.8].map(p => docs[Math.floor(docs.length * p)].id) };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const D = process.argv[2], man = JSON.parse(fs.readFileSync(path.join(D, "manifest.json"), "utf8")), cats = JSON.parse(fs.readFileSync(path.join(D, man.cats.file), "utf8")), out = {};
  for (const l of ["ar", "tr"]) out[l] = makeProbe(JSON.parse(fs.readFileSync(path.join(D, man.files[l].file), "utf8")).docs, cats.langs[l]);
  console.log(JSON.stringify(out));
}
