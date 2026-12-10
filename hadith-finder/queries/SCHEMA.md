# استعلامات الاختبار البشرية (D11)

120 استعلامًا: 60 عربيًا و60 تركيًا، يكتبها صاحب المشروع وChatGPT، وتُراجَع علميًا ولغويًا بمعزل عن المحرك، ولا تُعدّ نهائية قبل المراجعتين. **لم أكتب أي استعلام**؛ هذه البنية فقط.

## الصيغة (`human-queries.json`)
```json
{ "schema": 1,
  "queries": [
    { "id": "AR-001", "lang": "ar", "query": "…", "category": "exact",
      "expected_ids": ["1751"],
      "notes": "اختياري",
      "review": { "scientific": "pending", "linguistic": "pending", "reviewer": "" } } ] }
```
- `id`: `AR-001`…`AR-060` و`TR-001`…`TR-060`، فريد، وبادئته تطابق `lang`.
- `category`: `exact` (عبارة متتالية) | `partial` (كلمات ناقصة) | `title` | `morphology` | `negative` (لا حديث يحوي العبارة).
- `expected_ids`: معرّفات HadeethEnc المقبولة (نصوص رقمية). تُترك فارغة في `negative` فقط.
- `review.scientific` / `review.linguistic`: `pending` | `approved` | `rejected`؛ الاعتماد يستلزم اسم المراجع في `review.reviewer`.

## التشغيل
```
node hadith-finder/queries/run_human_queries.mjs --queries human-queries.json --data-dir /مسار/البيانات [--require-complete] [--final]
```
- بلا أعلام: يتحقق من الصيغة ويشغّل المحرك ويطبع الملخص (مسودة إن بقيت مراجعات).
- `--require-complete`: يشترط 60+60.
- `--final`: يشترط اعتماد المراجعتين لكل استعلام.
- رمز الخروج 1 عند: صيغة خاطئة، `expected_ids` غير موجودة في البيانات، إيجابي لم يظهر ضمن أول 20، أو سلبي ادّعت إحدى نتائجه (أيًّا كان موضعها) أنها عبارة متتالية.
- الناتج: `results/human_queries_result.json` (ترتيب كل استعلام وإنجازه). المحرك لا يُستعمل لتحديد المتوقع إطلاقًا.

## قيد على المستودع العام
الاستعلامات تحوي مقاطع من نصوص HadeethEnc؛ فلا تُرفع إلى المستودع العام قبل حسم شروط الاستخدام. يُحفظ الملف محليًا ويدخل في النسخة الاحتياطية.
