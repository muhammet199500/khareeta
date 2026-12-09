// اختبارات نواة البحث على بيانات اصطناعية (ليس فيها نص من HadeethEnc). تعمل في CI دون أي بيانات حقيقية.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const C = createRequire(import.meta.url)("../src/core.js");

const AR = [
  { id: "1", title: "باب الماء الطاهر", hadith_text: "الماء الطهور يطهر ما أصابه", explanation: "شرح مبسط عن الطهارة" },
  { id: "2", title: "باب الصدق", hadith_text: "الصدق يهدي إلى البر", explanation: "ذكر الماء في الشرح فقط" },
  { id: "3", title: "باب العلم", hadith_text: "طلب العلم فريضة على كل مسلم", explanation: "" },
  { id: "4", title: "عنوان آخر", hadith_text: "والعلم نور والجهل ظلمة", explanation: "" },
];
const TR = [
  { id: "1", title: "Su temizdir", hadith_text: "Su temizleyicidir", explanation: "Kısa açıklama" },
  { id: "2", title: "Doğruluk", hadith_text: "Doğruluk iyiliğe götürür", explanation: "Su sadece açıklamada geçer" },
  { id: "3", title: "İlim", hadith_text: "İlim öğrenmek farzdır", explanation: "" },
];
const ar = new C.Index(AR, C.tokAr, { pre: ["و", "ف", "ب", "ل", "ك"] });
const tr = new C.Index(TR, C.tokTr);
const ids = (r) => r.map((h) => h.id);

test("تطبيع عربي: همزات وتاء مربوطة وتشكيل", () => {
  assert.equal(C.normAr("أَلْعِلْمُ").replace(/\s/g, ""), "العلم");
  assert.equal(C.normAr("مدرسة"), C.normAr("مدرسه"));
});
test("تطبيع تركي: İ ı ş ğ", () => {
  assert.equal(C.normTr("İLİM ŞEKER"), "ilim seker");
  assert.equal(C.normTr("Doğruluk"), "dogruluk");
});
test("كلمة واحدة: يجد في العنوان والمتن", () => {
  assert.deepEqual(ids(ar.search("العلم")).sort(), ["3", "4"]);
});
test("تطابق جزء الكلمة (بادئة) وحروف العطف", () => {
  assert.ok(ids(ar.search("علم")).includes("4"));  // «والعلم» تُلتقط بـ«علم»
  assert.ok(ids(ar.search("ظلمة")).includes("4"));
});
test("حالة الورود في الشرح فقط تُعلَّم where=explanation", () => {
  const r = ar.search("الماء");
  const h2 = r.find((h) => h.id === "2");
  assert.equal(h2.where, "explanation");
  const h1 = r.find((h) => h.id === "1");
  assert.notEqual(h1.where, "explanation");
  assert.ok(h1.score > h2.score);
});
test("تطابق العبارة المتتالية يتقدم على تطابق الكلمات المتفرقة", () => {
  const r = ar.search("طلب العلم");
  assert.equal(r[0].id, "3");
  assert.equal(r[0].phrase, true);
});
test("بلا نتيجة: مصفوفة فارغة وليست partial", () => {
  const r = ar.search("كلمةغيرموجودة");
  assert.equal(r.length, 0);
  assert.equal(r.partial, false);
});
test("استعلام فارغ أو رموز فقط لا يرمي خطأ", () => {
  assert.equal(ar.search("").length, 0);
  assert.equal(ar.search("!!! ؟؟").length, 0);
});
test("قصّ الاستعلام الأطول من الحد الأقصى ويُعلَّم truncated", () => {
  const q = Array.from({ length: C.MAXQ + 3 }, (_, i) => "كلمه" + "ابجدهوزحطيكلمن"[i]).join(" ");
  assert.equal(ar.search(q).truncated, true);
});
test("تطابق جزئي (كل الكلمات إلا واحدة) يُعلَّم partial عند ثلاث كلمات فأكثر", () => {
  const r = ar.search("طلب العلم قطعا");
  assert.equal(r.partial, true);
  assert.ok(ids(r).includes("3"));
});
test("التركي: بلا حروف خاصة يجد الكلمة ذات الحروف الخاصة", () => {
  assert.deepEqual(ids(tr.search("dogruluk")), ["2"]);
  assert.deepEqual(ids(tr.search("ILIM")), ["3"]);
});
test("اختيار اللغة بحروف الاستعلام", () => {
  assert.equal(C.isArabicQuery("العلم"), true);
  assert.equal(C.isArabicQuery("ilim"), false);
});
test("الإبراز: matcher يطابق الكلمات الموسَّعة نفسها التي طابقها البحث", () => {
  const m = ar.matcher("علم");
  assert.equal(m("والعلم"), true);
  assert.equal(m("الجهل"), false);
});
test("matchSets + makeMatcher تعطي نفس matcher", () => {
  const sets = ar.matchSets("علم");
  const m = C.makeMatcher(sets, ar.tokf);
  assert.equal(m("والعلم"), ar.matcher("علم")("والعلم"));
});
test("الترتيب حتمي: نفس الاستعلام نفس النتيجة تمامًا", () => {
  assert.deepEqual(ar.search("الماء"), ar.search("الماء"));
});
test("ترتيب العبارة: العبارة المتتالية أعلى من المتفرقة حتى لو كان رقمها أكبر", () => {
  const idx = new C.Index([
    { id: "5", title: "", hadith_text: "الصبر طيب والامل جميل", explanation: "" },
    { id: "9", title: "", hadith_text: "قال الصبر جميل دائما", explanation: "" },
  ], C.tokAr);
  const r = idx.search("الصبر جميل");
  assert.deepEqual(r.map((h) => h.id), ["9", "5"]);
  assert.equal(r[0].phrase, true);
  assert.equal(r[1].phrase, false);
});

// ------- عيوب أُثبتت في المراجعة المستقلة (E01 القسم 5) ثم أُصلحت -------
test("5-أ: «ال» تُقصّ من الكلمات العادية ولا تُحتسب من استثناءات «الله/التي»", () => {
  assert.deepEqual(C.tokAr("التيمم"), ["تيمم"]);
  assert.deepEqual(C.tokAr("تيمم"), ["تيمم"]);
  assert.deepEqual(C.tokAr("للتيمم"), ["تيمم"]);
  assert.deepEqual(C.tokAr("اللهو"), ["لهو"]);
  assert.deepEqual(C.tokAr("لهو"), ["لهو"]);
  // والاستثناءات الحقيقية تبقى كما هي
  assert.deepEqual(C.tokAr("الله"), ["الله"]);
  assert.deepEqual(C.tokAr("اللهم"), ["اللهم"]);
  assert.deepEqual(C.tokAr("الذين"), ["الذين"]);
  assert.deepEqual(C.tokAr("التي"), ["التي"]);
});
test("5-أ: من بحث بـ«تيمم» يجد حديثًا نصُّه «التيمم»", () => {
  const idx = new C.Index([{ id: "1", title: "التيمم", hadith_text: "باب التيمم عند عدم الماء", explanation: "" }], C.tokAr);
  assert.deepEqual(idx.search("تيمم").map((h) => h.id), ["1"]);
  assert.deepEqual(idx.search("التيمم").map((h) => h.id), ["1"]);
});
test("النقطة العلوية المنفصلة لا تقطع الكلمة التركية", () => {
  assert.deepEqual(C.tokTr("i̇stanbul"), ["istanbul"]);
  assert.deepEqual(C.tokTr("İstanbul"), ["istanbul"]);
});
test("أشكال العرض العربية تُعدّ استعلامًا عربيًا", () => {
  assert.equal(C.isArabicQuery("ﷲ"), true);
  assert.equal(C.isArabicQuery("ilim"), false);
});
