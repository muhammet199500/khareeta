// بنية استعلامات الاختبار البشرية (120: ستون عربيًا وستون تركيًا). هذا الملف يتحقق من الصيغة فقط؛ لا يحوي أي استعلام.
// الاستعلامات يكتبها صاحب المشروع وChatGPT ويراجعها مراجع علمي ولغوي مستقل عن المحرك، ولا تُعدّ نهائية قبل المراجعتين.
export const CATEGORIES = ["exact", "partial", "title", "morphology", "negative"];
export const REVIEW_STATES = ["pending", "approved", "rejected"];
const ID = /^[0-9]{1,7}$/;

export function validate(doc, { requireComplete = false, requireFinal = false } = {}) {
  const errors = [], warnings = [];
  const e = (m) => errors.push(m);
  if (!doc || typeof doc !== "object" || Array.isArray(doc)) return { errors: ["الجذر يجب أن يكون كائنًا فيه schema وqueries"], warnings, counts: {} };
  if (doc.schema !== 1) e("schema يجب أن يساوي 1");
  if (!Array.isArray(doc.queries)) return { errors: errors.concat("queries يجب أن تكون مصفوفة"), warnings, counts: {} };
  const seen = new Set(), counts = { ar: 0, tr: 0 };
  doc.queries.forEach((q, i) => {
    const w = `الاستعلام #${i + 1}${q && q.id ? " (" + q.id + ")" : ""}`;
    if (!q || typeof q !== "object") return e(w + ": ليس كائنًا");
    if (typeof q.id !== "string" || !/^(AR|TR)-\d{3}$/.test(q.id)) e(w + ": id يجب أن يكون AR-001 أو TR-001 ...");
    else if (seen.has(q.id)) e(w + ": id مكرر"); else seen.add(q.id);
    if (q.lang !== "ar" && q.lang !== "tr") e(w + ": lang يجب أن يكون ar أو tr");
    else { counts[q.lang]++; if (typeof q.id === "string" && q.id.slice(0, 2).toLowerCase() !== q.lang) e(w + ": بادئة id لا تطابق lang"); }
    if (typeof q.query !== "string" || q.query.trim().length < 2) e(w + ": query فارغ أو قصير");
    if (!CATEGORIES.includes(q.category)) e(w + ": category غير معروفة (" + CATEGORIES.join("|") + ")");
    if (!Array.isArray(q.expected_ids) || q.expected_ids.some((x) => typeof x !== "string" || !ID.test(x))) e(w + ": expected_ids يجب أن تكون مصفوفة معرّفات رقمية نصية");
    else if (q.category === "negative" && q.expected_ids.length) e(w + ": الاستعلام السلبي لا يحوي expected_ids");
    else if (q.category !== "negative" && !q.expected_ids.length) e(w + ": الاستعلام الإيجابي يحتاج expected_ids");
    const r = q.review;
    if (!r || typeof r !== "object") e(w + ": review مفقودة");
    else {
      for (const k of ["scientific", "linguistic"]) if (!REVIEW_STATES.includes(r[k])) e(w + `: review.${k} يجب أن تكون ${REVIEW_STATES.join("|")}`);
      if ((r.scientific === "approved" || r.linguistic === "approved") && !(typeof r.reviewer === "string" && r.reviewer.trim())) e(w + ": الاعتماد يتطلب review.reviewer");
    }
  });
  if (requireComplete) { if (counts.ar !== 60) e(`المطلوب 60 استعلامًا عربيًا والموجود ${counts.ar}`); if (counts.tr !== 60) e(`المطلوب 60 استعلامًا تركيًا والموجود ${counts.tr}`); }
  const notFinal = doc.queries.filter((q) => !(q && q.review && q.review.scientific === "approved" && q.review.linguistic === "approved")).length;
  if (notFinal) (requireFinal ? errors : warnings).push(`${notFinal} استعلامًا لم تكتمل مراجعتاه العلمية واللغوية؛ المجموعة ليست نهائية`);
  return { errors, warnings, counts, notFinal };
}
