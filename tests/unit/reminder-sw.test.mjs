/* المتصفح يُعلم الموقع أن عنوان الإشعارات تغيّر (pushsubscriptionchange): يصل العنوان الجديد إلى خدمة التذكير دون أن
   يفتح الطالب الموقع، فلا ينقطع تذكيره بصمت. الكود هو الحقيقي (src/sw_template.js)، والمتصفح والخدمة مصنوعان، ولا شبكة.

       node --test tests/unit/reminder-sw.test.mjs                                                                         */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const CODE = fs.readFileSync(new URL('../../src/sw_template.js', import.meta.url), 'utf8')
  .replace('__VERSION__', 'test').replace('__REV__', '{}').replace('__CORE__', '[]').replace('__DATA__', '[]');
const NEW = { endpoint: 'https://fcm.googleapis.com/fcm/send/made-up-new', toJSON() { return { endpoint: this.endpoint, keys: { p256dh: 'x', auth: 'y' } }; } };
const ON = { api: 'https://reminders.invalid', id: 'abcdefghijklmnop1234', lang: 'tr' };   // ما تحفظه الصفحة للتذكير الشغّال

/* يشغّل عامل الخدمة، ويُعلمه بالتغيّر، ويرجع ما طلبه من المتصفح وما أرسله إلى الخدمة */
async function change(settings, { given = null, down = false } = {}) {
  const sent = [], asked = [], handlers = {}, waits = [];
  const g = {
    URL, Response, Request, Headers, Uint8Array, atob, setTimeout, clearTimeout, console, crypto: globalThis.crypto,
    fetch: async (u, o = {}) => {
      if (down) throw new TypeError('no connection');
      if (String(u) === ON.api + '/key') return new Response(JSON.stringify({ key: 'BAEC_-8' }));
      if (String(u) === ON.api + '/subscribe') { sent.push(JSON.parse(o.body)); return new Response('{}'); }
      throw new Error('طلب غير متوقع: ' + u);
    },
    caches: { open: async () => ({ match: async () => new Response(JSON.stringify(settings)), put: async () => {} }), keys: async () => [] },
    registration: { scope: 'https://tevhidim.com/', pushManager: { getSubscription: async () => null, subscribe: async o => { asked.push([...o.applicationServerKey]); return NEW; } } },
    location: new URL('https://tevhidim.com/'), addEventListener: (t, f) => (handlers[t] ??= []).push(f),
  };
  g.self = g; vm.runInNewContext(CODE, g);
  for (const f of handlers.pushsubscriptionchange || []) f({ newSubscription: given, waitUntil: p => waits.push(p) });
  await Promise.all(waits);                                      // خطأ متروك فيها يُسقط الاختبار
  return { sent, asked };
}

test('أُسقط العنوان والتذكير شغّال: يؤخذ عنوان جديد بمفتاح الخدمة، ويُرسل برقم الطالب نفسه ولغته ومنطقته', async () => {
  const { sent, asked } = await change(ON);
  assert.deepEqual(asked, [[4, 1, 2, 255, 239]]);
  assert.deepEqual(sent, [{ subscription: NEW.toJSON(), id: ON.id, tz: Intl.DateTimeFormat().resolvedOptions().timeZone, lang: 'tr' }]);
});

test('المتصفح أعطى العنوان الجديد بنفسه: يُرسل كما هو', async () => {
  const { sent, asked } = await change(ON, { given: NEW });
  assert.deepEqual([asked.length, sent.map(s => s.subscription.endpoint)], [0, [NEW.endpoint]]);
});

test('التذكير موقوف، أو لم يُشغَّل قط: لا يُطلب عنوان ولا يُرسل شيء', async () => {
  for (const settings of [{ ...ON, id: null }, {}]) assert.deepEqual(await change(settings), { sent: [], asked: [] });
});

test('لا اتصال: لا خطأ، ويُصلحه فتح الموقع بعد ذلك (tests/e2e/group_reminders.py)', async () => {
  assert.deepEqual(await change(ON, { down: true }), { sent: [], asked: [] });
});
