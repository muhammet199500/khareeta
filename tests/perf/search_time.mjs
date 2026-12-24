/* زمن الضغطة الواحدة في بحث الرئيسية: الكود الحالي في site.js مقابل الخوارزمية القديمة، على الجهاز نفسه وفي اللحظة نفسها.
   النسبة بينهما لا تتغيّر بسرعة الجهاز، فتصلح حدًّا في الفحص الآلي (بخلاف المللي ثانية).

       node tests/perf/search_time.mjs DIR/site            يطبع JSON                                                          */
import fs from 'node:fs';
import { norm, reference } from '../unit/search-reference.mjs';

const site = process.argv[2], js = fs.readFileSync(new URL('../../src/assets/site.js', import.meta.url), 'utf8');
const core = js.slice(js.indexOf('/*<search>*/'), js.indexOf('/*</search>*/'));
const { flat, wordsOf, find, hitHTML } = new Function(core + '\nreturn { flat, wordsOf, find, hitHTML };')();
const med = a => a.sort((x, y) => x - y)[a.length >> 1], ms = f => { const t = performance.now(); f(); return performance.now() - t; };

const out = {};
for (const [lang, file, words] of [['ar', 'search.json', ['الطا', 'الطاغوت', 'عبادة الله', 'الوضوء']], ['tr', 'tr/search.json', ['ibad', 'ibadet', 'abdest', 'su']]]) {
  const rows = JSON.parse(fs.readFileSync(`${site}/${file}`, 'utf8')), D = {}, Q = words.map(norm);
  const now = rows.map(r => r.slice()), prepare = ms(() => now.forEach(r => { r[4] = flat(r[3]); }));
  const key = q => { const w = wordsOf(q); return find(now, w).slice(0, 8).map(r => hitHTML(r, '', w)).join(''); };
  Q.forEach(key);                                                                   // إحماء
  const one = [], old = [];
  for (let k = 0; k < 5; k++) for (const q of Q) one.push(ms(() => key(q)));
  for (const q of Q) old.push(ms(() => reference(rows, D)(q)));                      // مرجع جديد لكل ضغطة: يعيد التطبيع كله كما كان
  const a = med(one), b = med(old), r = x => +x.toFixed(2);
  out[lang] = { rows: rows.length, prepareMs: r(prepare), keyMs: r(a), oldKeyMs: r(b), timesFaster: Math.round(b / Math.max(a, .01)) };
}
console.log(JSON.stringify(out));
