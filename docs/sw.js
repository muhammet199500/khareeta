/* وتواصوا بالحق · إغلاق مؤقت.
   هذا العامل يحذف كل نسخة محفوظة من الموقع في جهاز الزائر، ثم يلغي نفسه ويعيد فتح الصفحة،
   فتظهر رسالة الإغلاق بدل النسخة القديمة. عند إعادة فتح المنصة يُستعاد العامل الأصلي من البناء. */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil((async function () {
    var keys = await caches.keys();
    await Promise.all(keys.map(function (k) { return caches.delete(k); }));
    await self.registration.unregister();
    var cs = await self.clients.matchAll({ type: 'window' });
    cs.forEach(function (c) { try { c.navigate(c.url); } catch (x) {} });
  })());
});
