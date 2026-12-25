/* بيانات الدروس مقسومة بالدرس (src/lesson_data.py): كل قسم يطابق الملف الكامل data.js حرفًا بحرف، ولا صفحة تحمّل الملف الكامل.

       python3 src/build.py /tmp/site && SITE_DIR=/tmp/site node --test tests/unit/*.test.mjs                               */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const SITE = process.env.SITE_DIR || new URL('../../docs', import.meta.url).pathname;
const read = f => fs.readFileSync(path.join(SITE, f), 'utf8');
const run = js => { const w = {}; new Function('window', js)(w); return w; };
const slug = n => n > 100 ? 'f' + (n - 100) : 'l' + n;
const script = (html, id) => { const m = new RegExp(`<script[^>]*id="${id}"[^>]*>([\\s\\S]*?)</script>`).exec(html); assert.ok(m, 'لا وسم ' + id); return m[1]; };
/* الدوال (نصوص واجهة الاختبار) تُقارن بنصها، وأزرار معاني الكلمات تُنزع */
const plain = x => JSON.parse(JSON.stringify(x, (k, v) => typeof v === 'function' ? String(v) : typeof v === 'string' ? v.replace(/<button type="button" class="gl"[^>]*>([^<]*)<\/button>/g, '$1') : v));

for (const [lang, pre, file] of [['ar', '', 'data.js'], ['tr', 'tr/', 'tr/data_tr.js']]) {
  const ALL = run(read(file)).LESSONS; ALL.forEach((x, i) => { x.n ??= i + 1; x.series ??= 'taghut'; });

  test(`${lang}: ملف خريطة كل درس هو درسه من الملف الكامل`, () => {
    let marked = 0;
    for (const L of ALL) {
      const js = read(`${pre}${slug(L.n)}/map.js`), w = run(js);
      assert.equal(w.LESSONS.length, 1); assert.deepEqual(plain(w.LESSONS[0]), plain(L), 'الدرس ' + L.n);
      marked += (js.match(/class=\\"gl\\"/g) || []).length;
    }
    assert.ok(marked > 10, 'أزرار معاني الكلمات غابت من بطاقات الخرائط');
  });

  test(`${lang}: أسئلة كل درس داخل صفحة اختباره كما هي`, () => {
    for (const L of ALL) {
      const [Q] = run(script(read(`${pre}${slug(L.n)}/quiz.html`), 'quizData')).LESSONS;
      assert.deepEqual(plain(Q), plain({ n: L.n, series: L.series, ui: L.ui, quiz: L.quiz }), 'الدرس ' + L.n);
      assert.equal(Q.ui.qOf(Q.ui.digits(3), 9), L.ui.qOf(L.ui.digits(3), 9)); assert.equal(Q.ui.letters.length, 4);
    }
  });

  test(`${lang}: اختبار القسم الجامع فيه أسئلة كل دروس القسم`, () => {
    const got = run(script(read(pre + 'quiz-all.html'), 'quizData')).LESSONS, want = ALL.filter(L => L.series === 'taghut');
    assert.ok(want.length >= 3); assert.deepEqual(plain(got), plain(want.map(L => ({ n: L.n, series: L.series, ui: L.ui, quiz: L.quiz }))));
  });

  test(`${lang}: العبارة الجامعة لكل درس بين البطاقات، بالمعرّف الذي تُحفظ به مواعيدها`, () => {
    const D = JSON.parse(script(read(pre + 'cards.html'), 'cardData')), j = D.cards.filter(c => c.j);
    assert.deepEqual(j, ALL.map(L => ({ id: 'j' + L.n, n: L.n, q: D.t.jamiaQ, a: L.jamia, j: 1 })));
    assert.equal(new Set(D.cards.map(c => c.id)).size, D.cards.length); assert.ok(D.cards.every(c => D.lessons[c.n]));
  });
}

test('الأسئلة وجوابها الصحيح بالعدد نفسه في اللغتين (شرط زر اللغة داخل الاختبار)', () => {
  const A = run(read('data.js')).LESSONS, B = run(read('tr/data_tr.js')).LESSONS;
  assert.deepEqual(A.map(L => L.quiz.map(q => q.a)), B.map(L => L.quiz.map(q => q.a)));
});

test('لا صفحة تحمّل الملف الكامل، وهو باقٍ للصفحات القديمة، وليس فيما يُحفظ في الخلفية', () => {
  const pages = fs.readdirSync(SITE, { recursive: true }).map(String).filter(f => f.endsWith('.html'));
  assert.ok(pages.length > 50);
  for (const p of pages) assert.ok(!/src="[^"]*data(_tr)?\.js"/.test(read(p)), p);
  const REV = JSON.parse(/const REV = (\{[\s\S]*?\});/.exec(read('sw.js'))[1]);
  assert.ok(fs.existsSync(path.join(SITE, 'data.js')) && fs.existsSync(path.join(SITE, 'tr/data_tr.js')));
  assert.ok(!REV['data.js'] && !REV['tr/data_tr.js'] && REV['l1/map.js'] && REV['tr/f1/map.js']);
});
