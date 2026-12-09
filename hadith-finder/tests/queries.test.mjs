// اختبار مُحقِّق صيغة الاستعلامات البشرية على أمثلة اصطناعية (ليست استعلامات حقيقية).
import { test } from "node:test";
import assert from "node:assert/strict";
import { validate } from "../queries/lib.mjs";
const ok = (o = {}) => ({ id: "AR-001", lang: "ar", query: "اختبار اصطناعي", category: "exact", expected_ids: ["1"], review: { scientific: "pending", linguistic: "pending", reviewer: "" }, ...o });
const V = (qs, opt) => validate({ schema: 1, queries: qs }, opt);

test("مستند صحيح بلا أخطاء، وتنبيه عدم النهائية", () => { const r = V([ok()]); assert.deepEqual(r.errors, []); assert.equal(r.notFinal, 1); assert.ok(r.warnings.length); });
test("id مكرر", () => assert.ok(V([ok(), ok()]).errors.some((m) => m.includes("مكرر"))));
test("بادئة id لا تطابق lang", () => assert.ok(V([ok({ id: "TR-001" })]).errors.some((m) => m.includes("بادئة"))));
test("إيجابي بلا expected_ids", () => assert.ok(V([ok({ expected_ids: [] })]).errors.length));
test("سلبي بـ expected_ids", () => assert.ok(V([ok({ category: "negative" })]).errors.length));
test("معرّف غير رقمي", () => assert.ok(V([ok({ expected_ids: ["abc"] })]).errors.length));
test("فئة غير معروفة", () => assert.ok(V([ok({ category: "x" })]).errors.length));
test("الاعتماد بلا اسم مراجع مرفوض", () => assert.ok(V([ok({ review: { scientific: "approved", linguistic: "pending", reviewer: "" } })]).errors.length));
test("require-complete يشترط 60+60", () => { const r = V([ok()], { requireComplete: true }); assert.equal(r.errors.filter((m) => m.includes("المطلوب")).length, 2); });
test("require-final يجعل غير المعتمد خطأ", () => assert.ok(V([ok()], { requireFinal: true }).errors.some((m) => m.includes("ليست نهائية"))));
test("اكتمال: 60+60 معتمدة تمر", () => {
  const qs = []; for (const [l, P] of [["ar", "AR"], ["tr", "TR"]]) for (let i = 1; i <= 60; i++) qs.push(ok({ id: `${P}-${String(i).padStart(3, "0")}`, lang: l, review: { scientific: "approved", linguistic: "approved", reviewer: "م" } }));
  assert.deepEqual(V(qs, { requireComplete: true, requireFinal: true }).errors, []);
});
test("جذر غير صالح", () => assert.ok(validate(null).errors.length));
