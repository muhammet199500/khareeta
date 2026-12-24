/* البحث في الرئيسية: لبّ البحث الحالي في site.js يجب أن يعطي ما أعطته الخوارزمية القديمة تمامًا:
   المواضع نفسها، بالترتيب نفسه، والمقتطف والتظليل نفسيهما، على كل نصوص الموقع الحقيقية بالعربية والتركية.

       node --test tests/unit/*.test.mjs            (الموقع المبني: docs/ أو SITE_DIR)                                   */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { norm as oldNorm, oldChar, reference } from './search-reference.mjs';

const ROOT = new URL('../../', import.meta.url).pathname, SITE = process.env.SITE_DIR || ROOT + 'docs';
const js = fs.readFileSync(ROOT + 'src/assets/site.js', 'utf8');
const between = (a, b) => { const i = js.indexOf(a), j = js.indexOf(b, i); assert.ok(i > 0 && j > i, 'لم أجد ' + a); return js.slice(i, j); };
const core = between('/*<search>*/', '/*</search>*/'), normSrc = between('  const norm = s => s.toLowerCase()', '/* ---- searching inside');
const { norm, flat, normMap, wordsOf, find, hitHTML } = new Function(normSrc + core + '\nreturn { norm, flat, normMap, wordsOf, find, hitHTML };')();

/* كلمات بحث من النصوص نفسها، بصور الكتابة التي يكتبها الناس؛ الاختيار ثابت لا عشوائي */
function queries(rows, tr) {
  const q = new Set(), bare = s => s.normalize('NFD').replace(/[\u0300-\u036f\u064b-\u065f\u0670\u0640]/g, '').normalize('NFC');
  const every = Math.max(1, Math.floor(rows.length / 45));
  for (let i = 0; i < rows.length; i += every) {
    const w = rows[i][3].split(/\s+/).filter(x => x.length > 2), n = w.length; if (n < 4) continue;
    const a = w[(i * 7) % n], b = w[(i * 13 + 3) % n], c = w[(i * 5 + 1) % n], far = rows[(i * 3 + 11) % rows.length][3].split(/\s+/)[2] || '';
    q.add(a); q.add(bare(b)); q.add(bare(a).slice(0, 2)); q.add(bare(b).slice(0, 3)); q.add(bare(c).slice(1, 5));
    q.add(a + ' ' + b); q.add(bare(b) + ' ' + bare(a)); q.add(bare(a) + '  ' + bare(b).slice(0, 3) + ' ' + bare(c)); q.add(bare(a) + ' ' + bare(far)); q.add(w.slice(1, 5).join(' '));
    if (tr) { q.add(a.toLocaleUpperCase('tr')); q.add(b.toLocaleUpperCase('en')); q.add(c.replace(/ı/g, 'i')); q.add(c.replace(/i/g, 'ı')); q.add(bare(c).replace(/['’]/g, '')); }
    else { q.add(bare(a).replace(/ا/g, 'أ')); q.add(bare(b).replace(/[أإآ]/g, 'ا')); q.add(bare(c).replace(/ة/g, 'ه')); q.add(bare(c).replace(/ي/g, 'ى')); q.add('ال' + bare(b)); }
  }
  for (const x of tr ? ['İbadet', 'IBADET', 'ıbadet', 'ibâdet', 'Kur’an', "Kur'an", 'kuran', 'Tâğut', 'tagut', 'su', 'ŞEHÂDET', 'şehadet', 'lâ ilâhe illallah', 'abdest alma', 'Öğretmen']
    : ['الطاغوت', 'الطَّاغُوت', 'طاغوت', 'عبادة الله', 'عباده الله', 'إله', 'اله', 'آله', 'لا إله إلا الله', 'لا اله الا الله', 'الوضوء من', 'الوُضُوءُ', 'هدى', 'هدي', 'صلاة', 'صلاه', 'ماء طهور', 'مـــاء', 'شيء', 'رؤيا', 'مسألة'])
    q.add(x);
  for (const x of ['', ' ', 'ا', 'a', 'ما', 'و', '1', '12', '&', '<b>', '"', '—', '؟', '«', '﴿', '…', 'zzzz', 'ظظظظ', 'a b', 'ال ال', '  من   ما  ']) q.add(x);
  return [...q];
}

for (const [lang, file] of [['العربية', 'search.json'], ['التركية', 'tr/search.json']]) {
  const rows = JSON.parse(fs.readFileSync(`${SITE}/${file}`, 'utf8')), D = {};
  rows.forEach(r => { D[r[0]] = { t: `درس <${r[0]}> & "عنوان"` }; });          /* عنوان فيه رموز HTML: يجب أن تُهرَّب كما كانت */
  const Q = queries(rows, file.startsWith('tr'));

  test(`${lang}: ${Q.length} كلمة بحث على ${rows.length} موضعًا، النتائج والترتيب والمقتطفات والتظليل كما كانت`, () => {
    const old = reference(rows.map(r => r.slice()), D), now = rows.map(r => [...r.slice(0, 4), flat(r[3])]);
    let total = 0, none = 0;
    for (const q of Q) {
      const t = norm(q); assert.equal(t, oldNorm(q), 'تطبيع كلمة البحث: ' + q);
      const a = old(t), words = wordsOf(t), b = find(now, words);
      assert.equal(b.length, a.length, `عدد المواضع لـ «${q}»`);
      a.forEach((h, i) => {
        const old1 = `<li class="hit"><a href="${h.u}"><span class="hw">${h.w.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]))}</span><span class="hs">${h.s}</span></a></li>`;
        assert.equal(hitHTML(b[i], D[b[i][0]].t, words), old1, `الموضع ${i} لـ «${q}»`);
      });
      total += a.length; none += !a.length;
    }
    assert.ok(Q.length >= 300, 'عدد كلمات البحث قليل: ' + Q.length);
    assert.ok(total > 2000 && none > 5 && none < Q.length / 2, `كلمات البحث لا تمثّل البحث الحقيقي: ${total} موضعًا، و${none} بلا نتيجة`);
  });

  test(`${lang}: النص المطبَّع مرة واحدة هو نفسه نص التطبيع مع المواضع`, () => {
    for (const r of rows) assert.equal(flat(r[3]), normMap(r[3])[0]);
  });
}

test('كل حرف من حروف يونيكود الأساسية (65536) يُطبَّع كما كان', () => {
  const bad = [];
  for (let i = 0; i < 65536; i++) { const c = String.fromCharCode(i); if (flat(c) !== oldChar(c)) bad.push(i.toString(16)); }
  assert.deepEqual(bad, []);
});
