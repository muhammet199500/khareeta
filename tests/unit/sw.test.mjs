/* الحفظ بلا إنترنت (src/sw_template.js) في سيناريوهات الحياة: أول زيارة، نشر ملف واحد، انقطاع أثناء التحديث، خادم ما زال يرسل
   النشر السابق، بلا إنترنت بعد التحديث، ومكتبة كبرت عن الحد. الكود هو الحقيقي، والمتصفح والخادم مصنوعان (tests/perf/sw_sim.mjs)،
   والملفات كلمات مصنوعة صغيرة في الذاكرة. لا متصفح ولا شبكة ولا مجلد docs.

       node --test tests/unit/*.test.mjs                                                                                       */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { SimServer, SimBrowser } from '../perf/sw_sim.mjs';

const TEMPLATE = fs.readFileSync(new URL('../../src/sw_template.js', import.meta.url), 'utf8');
const AUTO = +/const AUTO = (\d+);/.exec(TEMPLATE)[1];
const PARTS = ['index', 'text', 'slides', 'qa', 'quiz', 'summary'];
const fp = b => createHash('sha256').update(b).digest('hex').slice(0, 10);

/* موقع مصنوع فيه count درسًا: l1..l3 ثم f1.. كما في الموقع الحقيقي */
function site(count, mark = '1') {
  const f = {}, put = (p, t = p) => { f[p] = Buffer.from(t + ' ' + mark); };
  for (const p of ['index.html', 'tasks.html', 'map.html', 'cards.html', 'quiz-all.html', 'fiqh-muyassar.html']) { put(p); put('tr/' + p); }
  for (const p of ['tasks.json', 'search.json', 'tr/search.json', 'assets/site.css', 'assets/site.js', 'assets/fonts.css', 'assets/fonts/a.woff2', 'media/logo-160.webp', 'media/icon-192.png', 'manifest.webmanifest', 'tr/manifest.webmanifest']) put(p);
  for (let i = 1; i <= count; i++) {
    const s = i <= 3 ? 'l' + i : 'f' + (i - 3), n = i <= 3 ? i : 100 + i - 3;
    for (const pre of ['', 'tr/']) { PARTS.forEach(x => put(`${pre}${s}/${x}.html`)); put(`${pre}${s}/map.js`); }
    put(`assets/lessons/c-${n}.jpg`);
  }
  return f;
}
/* كما يفعل write_app_files في build.py */
function publish(server, files) {
  const rev = {}; for (const p of Object.keys(files).sort()) rev[p] = fp(files[p]);
  const core = ['index.html', 'tr/index.html', 'tasks.json', 'assets/site.css', 'assets/site.js', 'assets/fonts.css', 'media/logo-160.webp', 'media/icon-192.png', 'manifest.webmanifest', 'tr/manifest.webmanifest'];
  const js = TEMPLATE.replace('__VERSION__', fp(JSON.stringify(rev)) + 'ab').replace('__REV__', JSON.stringify(rev)).replace('__CORE__', JSON.stringify(core)).replace('__DATA__', '[]');
  for (const p of server.files.keys()) if (!(p in files)) server.put(p, null);
  for (const [p, b] of Object.entries(files)) server.put(p, b);
  server.put('sw.js', js); return rev;
}
const mineOf = (files, lang) => Object.keys(files).filter(p => lang === 'tr' ? p.startsWith('tr/') || !/\.html$|^[lf]\d+\//.test(p) : !p.startsWith('tr/'));
const start = async (files, lang = 'ar', first) => { const s = new SimServer(null), b = new SimBrowser(s); publish(s, files); await b.register(); await b.warm(lang, first); return { s, b }; };
const slugs = (list, re = /^(?:tr\/)?([lf]\d+)\//) => [...new Set(list.map(p => (re.exec(p) || [])[1]).filter(Boolean))];

test('أول زيارة: مكتبة اللغة كلها تُحفظ، والمرة الثانية لا تنزّل شيئًا', async () => {
  for (const lang of ['ar', 'tr']) {
    const files = site(10), { s, b } = await start(files, lang);
    const want = mineOf(files, lang); assert.ok(want.length > 90 && want.length <= AUTO);
    assert.deepEqual(want.filter(p => !b.saved().includes(p)), []);
    const i = s.mark(); await b.warm(lang); assert.equal(s.since(i).requests, 0);
    s.down = true;                                                   // بلا إنترنت: كل ملف من مكتبة لغته يفتح بمحتواه
    for (const p of want) assert.equal(await (await b.get(p)).text(), files[p].toString(), p);
    assert.equal((await b.get(lang === 'tr' ? 'l1/text.html' : 'tr/l1/text.html')).status, 503);   // اللغة الأخرى: صفحة «لا اتصال» لا خطأ المتصفح
  }
});

test('صفحة قديمة لا ترسل دروس الطالب: تُحفظ المكتبة كما هي', async () => {
  const files = site(10), { b } = await start(files, 'ar', undefined);
  assert.deepEqual(mineOf(files, 'ar').filter(p => !b.saved().includes(p)), []);
});

test('هاتف لا مساحة فيه: كل صفحة تجرّب ملفًا واحدًا لا المكتبة كلها، ويكتمل الحفظ حين تتسع المساحة', async () => {
  const files = site(10), s = new SimServer(null), b = new SimBrowser(s); publish(s, files); await b.register();
  b.quota.full = true;
  for (let n = 0; n < 3; n++) { const i = s.mark(); await b.warm('ar'); assert.equal(s.since(i).requests, 1); }
  b.quota.full = false; await b.warm('ar'); assert.deepEqual(mineOf(files, 'ar').filter(p => !b.saved().includes(p)), []);
});

test('هاتف لا مساحة فيه يوم النشر: تصل النسخة الجديدة ولا يُحبس الطالب على القديمة', async () => {
  const files = site(3), s = new SimServer(null), b = new SimBrowser(s); publish(s, files); await b.register();
  b.quota.full = true; publish(s, { ...files, 'index.html': Buffer.from('رئيسية جديدة') });
  assert.equal(await b.register(), true); assert.equal(await (await b.get('index.html')).text(), 'رئيسية جديدة');
});

test('نشر ملف واحد: لا يُنزَّل إلا هو، والباقي يبقى محفوظًا', async () => {
  const files = site(10), { s, b } = await start(files);
  const next = { ...files, 'l1/text.html': Buffer.from('نص جديد') }; publish(s, next);
  const i = s.mark(); assert.equal(await b.register(), true); await b.warm('ar');
  assert.deepEqual(s.since(i).paths, ['sw.js', 'l1/text.html']);
  s.down = true; assert.equal(await (await b.get('l1/text.html')).text(), 'نص جديد');
  assert.equal(await (await b.get('l2/text.html')).text(), files['l2/text.html'].toString());
});

test('انقطاع أثناء التحديث: لا خلط بين نشرين، ثم يكمل من حيث وقف', async () => {
  const files = site(10), { s, b } = await start(files), next = site(10, '2'); publish(s, next);
  let n = 0; s.fail = () => ++n > 40;                                // تنقطع الشبكة بعد 40 ملفًا
  await b.register(); await b.warm('ar');
  const got = b.saved().filter(p => p !== '__sw_meta.json'); assert.ok(got.length > 10 && got.length < 60, String(got.length));
  s.down = true;
  for (const p of mineOf(next, 'ar')) { const t = await (await b.get(p)).text(); assert.ok(t === next[p].toString() || !t.includes(files[p].toString()), p); }
  s.down = false; s.fail = null; const i = s.mark(); await b.register(); await b.warm('ar');
  const again = s.since(i).paths.filter(p => p !== 'sw.js'); assert.equal(new Set(again).size, again.length);
  assert.deepEqual(again.filter(p => got.includes(p)), []);          // ما نُزِّل قبل الانقطاع لا يُنزَّل ثانية
  s.down = true; for (const p of mineOf(next, 'ar')) assert.equal(await (await b.get(p)).text(), next[p].toString(), p);
});

test('خادم ما زال يرسل النشر السابق: النسخة القديمة تبقى كاملة حتى يصل الجديد', async () => {
  const files = site(4), { s, b } = await start(files), next = site(4, '2'); publish(s, next);
  const fresh = s.files; s.files = new Map([...fresh].map(([p, v]) => [p, p === 'assets/site.css' ? files[p] : v]));   // ملف واحد متأخر
  assert.equal(await b.register(), false); assert.match(String(b.installError), /previous publish/);
  assert.equal(await (await b.get('assets/site.js')).text(), files['assets/site.js'].toString());
  s.files = fresh; assert.equal(await b.register(), true); await b.warm('ar'); s.down = true;
  for (const p of mineOf(next, 'ar')) assert.equal(await (await b.get(p)).text(), next[p].toString(), p);
});

test('مكتبة كبرت: لا يُصبّ في الهاتف إلا الحد، بدروس كاملة، ودروس الطالب أولًا', async () => {
  const files = site(120);
  for (const lang of ['ar', 'tr']) {
    const { s, b } = await start(files, lang, [105, 2]);             // آخر درس فتحه f5، وله تقدّم في l2
    const got = b.saved().filter(p => mineOf(files, lang).includes(p));
    assert.ok(got.length <= AUTO + 1 && got.length > AUTO - 8, `${got.length}`);                          // +1: رئيسية اللغة الأخرى في الهيكل
    const has = slugs(got); assert.ok(['f5', 'l2', 'f6', 'f7', 'f8', 'f9'].every(x => has.includes(x)), has.join());
    assert.ok(!has.includes('f4') && !has.includes('f90'), has.join());                                     // لا ما قبله ولا البعيد
    for (const x of has) assert.equal(got.filter(p => p.includes('/' + x + '/') || p.startsWith(x + '/')).length, PARTS.length + 1, x);
    assert.equal(slugs(got, /c-(\d+)\.jpg/).length, has.length);                                            // وغلاف كل درس معه
    assert.deepEqual(mineOf(files, lang).filter(p => !/(^|\/)[lf]\d+\/|c-\d+/.test(p) && !got.includes(p)), []);     // الصفحات العامة كلها
    const i = s.mark(); await b.warm(lang, [105, 2]); assert.equal(s.since(i).requests, 0);
  }
});

test('مكتبة كبرت: كل ما يفتحه الطالب يُحفظ ولو لم يكن في الحد، ويبقى بعد نشر لا يغيّره', async () => {
  const files = site(120), { s, b } = await start(files, 'ar', [1]);
  assert.ok(!b.saved().includes('f90/text.html')); await b.get('f90/text.html'); assert.ok(b.saved().includes('f90/text.html'));
  publish(s, { ...files, 'l1/qa.html': Buffer.from('جديد') }); const i = s.mark(); await b.register(); await b.warm('ar', [1]);
  assert.deepEqual(s.since(i).paths, ['sw.js', 'l1/qa.html']);
  s.down = true; assert.equal(await (await b.get('f90/text.html')).text(), files['f90/text.html'].toString());
});

test('أسبوع واجبات في ملفه المستقل: لا يُنزَّل في الخلفية، ويُحفظ إذا طلبته صفحة فيُفتح بلا إنترنت', async () => {
  const files = { ...site(3), 'tasks/2026-12-14.json': Buffer.from('{"days":[1]}'), 'tasks/2026-12-21.json': Buffer.from('{"days":[2]}') };
  const { s, b } = await start(files); assert.deepEqual(b.saved().filter(p => p.startsWith('tasks/')), []);
  await b.get('tasks/2026-12-21.json', { cache: 'no-cache' }); await b.wait(100); s.down = true;
  assert.equal(await (await b.get('tasks/2026-12-21.json', { cache: 'no-cache' })).text(), '{"days":[2]}');
});

test('إشعار الواجب: نص يوم الطالب، ولو كان أسبوعه في ملفه المستقل لأن أسابيع قادمة نُشرت معه', async () => {
  const day = (date, t) => ({ date, segment: { ar: t, tr: t + ' tr' } });
  const files = { ...site(3), 'tasks.json': Buffer.from(JSON.stringify({ weeks: [{ days: [day('2027-01-04', 'قادم')] }, { days: [day('2027-01-11', 'بعده')] }], older: ['2026-12-14', '2026-12-21'] })) };
  const s = new SimServer(null), b = new SimBrowser(s); publish(s, files); await b.register();
  s.put('tasks/2026-12-21.json', JSON.stringify({ days: [day('2026-12-24', 'واجب الخميس')] }));
  const push = async () => { const { settled } = b.fire(b.active, 'push', {}); await b.run(settled()); return b.notes.pop().body; };
  assert.equal(await push(), 'واجب الخميس');
  s.put('tasks.json', JSON.stringify({ weeks: [{ days: [day('2026-12-24', 'اليوم')] }] })); assert.equal(await push(), 'اليوم');
  s.down = true; assert.equal(await push(), 'افتح واجب اليوم.');
});

test('شبكة بطيئة: حفظ الموسوعة في الخلفية لا يزاحم بحث الطالب، ثم يكتمل بعد أن يهدأ', async () => {
  const files = site(3), part = (kind, i) => { const t = JSON.stringify([kind, i]), n = `ar-${kind}-${fp(t)}.json`; files['hadith/parts/' + n] = Buffer.from(t); return n; };
  const words = [1, 2, 3].map(i => part('words', i)), docs = [1, 2, 3, 4].map(i => part('docs', i));
  files['hadith/manifest.json'] = Buffer.from(JSON.stringify({ parts: { langs: { ar: { whole: true, words: words.map(n => [n]), docs: docs.map(n => [n]) } } } }));
  const { s, b } = await start(files); await b.get('hadith/manifest.json'); const i = s.mark(), asked = () => s.since(i).paths.map(p => p.split('/').pop());
  const { settled } = b.fire(b.active, 'message', { data: { type: 'hadith', lang: 'ar' } });
  s.late = 5000;                                                     // ملف الكلمات يصل بعد ٥ ثوانٍ، ثم يقرؤه الهاتف ويعرف أي ملفات النصوص يحتاج
  await b.get('hadith/parts/' + words[2]); await b.wait(1200); await b.get('hadith/parts/' + docs[3]); await b.wait(1200);
  assert.deepEqual(asked(), [words[2], docs[3]], 'لم يُطلب أثناء البحث إلا ما يحتاجه البحث');
  await b.run(settled()); assert.deepEqual([...asked()].sort(), [...words, ...docs].sort(), 'ثم حُفظ الباقي، كل ملف مرة واحدة');
});
