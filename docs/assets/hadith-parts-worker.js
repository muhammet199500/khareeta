// عامل الخلفية: يُحمَّل فيه نفس ملفَّي النواة والمحرك، فيبقى البحث خارج خيط الصفحة فلا تتجمّد
importScripts("hadith-core.js", "hadith-parts.js");
var E = makePartsEngine(self.HadithCore, function (m) { self.postMessage(m); });
self.onmessage = function (e) { E.handle(e.data); };
