/* كل صفحة تعلن خطوطها في أول أسطرها، فتصل قبل أن يظهر النص ولا يقفز بعد ظهوره. فحص السرعة لا يرى غيابها دائمًا: القفزة
   قد تبقى تحت الحد على جهاز وتظهر على آخر بحسب خطوطه.

       python3 src/build.py /tmp/site && SITE_DIR=/tmp/site node --test tests/unit/*.test.mjs                               */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const SITE = process.env.SITE_DIR || new URL('../../docs', import.meta.url).pathname;
const NEED = { ar: ['readex-pro-arabic', 'noto-naskh-arabic-arabic'], tr: ['readex-pro-latin', 'readex-pro-latin-ext'],
  'map.html': ['readex-pro-arabic', 'readex-pro-latin', 'noto-naskh-arabic-arabic'] };   // مسافات الخريطة العربية وأرقامها من ملف الخط اللاتيني

test('كل صفحة تعلن خطوط لغتها مبكرًا، والمعلن هو الملف الذي في fonts.css فلا يُنزَّل مرتين', () => {
  const css = fs.readFileSync(path.join(SITE, 'assets/fonts.css'), 'utf8'), bad = []; let pages = 0;
  for (const f of fs.readdirSync(SITE, { recursive: true })) {
    if (!f.endsWith('.html')) continue;
    const h = fs.readFileSync(path.join(SITE, f), 'utf8'); if (!/<link rel="stylesheet" href="[^"]*assets\/fonts\.css/.test(h)) continue;
    pages++;
    const lang = /<html[^>]*lang="(\w+)"/.exec(h)[1], links = h.match(/<link rel="preload"[^>]*as="font"[^>]*>/g) || [], files = links.map(l => /assets\/(fonts\/[^"]+)"/.exec(l)?.[1]);
    const names = files.map(x => /fonts\/(.+)-wght/.exec(x || '')?.[1]), want = NEED[f] || NEED[lang];
    if (String([...names].sort()) !== String([...want].sort())) bad.push(`${f}: يعلن [${names}] والمطلوب [${want}]`);
    for (const x of files) if (!css.includes(`url(${x})`)) bad.push(`${f}: ${x} ليس في fonts.css`);
    if (links.some(l => !/ crossorigin/.test(l))) bad.push(`${f}: خط معلن بلا crossorigin، فيُنزَّل مرتين`);
    if (h.indexOf('rel="preload"') > h.indexOf('rel="stylesheet"')) bad.push(`${f}: الخطوط معلنة بعد ملفات الشكل`);
  }
  assert.ok(pages > 100, `فُحصت ${pages} صفحة فقط`); assert.deepEqual(bad, []);
});
