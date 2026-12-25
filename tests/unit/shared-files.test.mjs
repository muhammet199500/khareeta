/* ملفات في هذا الموقع يأخذها موقع آخر لصاحب المشروع: صفحة «حصني» (azkar.tevhidim.com، من مستودع hisni). لا يفتح الصوتَ أي صفحة هنا،
   فلو حُذف أو تغيّر اسم واحد منها لنجحت بقية الفحوص كلها، وسكت الصوت هناك أو تغيّر الخط.                                          */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const SITE = process.env.SITE_DIR || new URL('../../docs', import.meta.url).pathname;
const HISNI = ['media/azkar-nawm.mp4', 'assets/fonts/eb-garamond-latin-wght-normal.woff2', 'assets/fonts/amiri-quran-arabic-400-normal.woff2'];

test('الملفات التي تأخذها صفحة «حصني» من هذا الموقع في مكانها وبأسمائها', () => {
  const gone = HISNI.filter(f => !fs.existsSync(path.join(SITE, f)) || fs.statSync(path.join(SITE, f)).size < 5000);
  assert.deepEqual(gone, [], 'إن لزم حذفها أو تغيير أسمائها فغيّر صفحة «حصني» أولًا');
});
