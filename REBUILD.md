# إعادة بناء المشروع من الصفر

هذا الملف لمن يريد (أو يستعين بمبرمج) أن يعيد بناء الموقع وأدوات الباحث على جهاز نظيف، دون الاعتماد على أي بيئة سابقة.

## ما يلزم
- Python 3.13 (الملف `.python-version`)
- Node.js 22 (الملف `.node-version`) — للاختبارات وأدوات قياس الباحث فقط، لا يحتاجه بناء الموقع نفسه
- git

## 1) جلب المشروع
```
git clone https://github.com/muhammet199500/khareeta.git
cd khareeta
```

## 2) بناء الموقع والتحقق أنه مطابق لما هو منشور
```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/build.py
git status --short docs/      # يجب ألّا يظهر أي فرق
```
إن ظهر فرق في `docs/` فهذا يعني أن `docs/` لا يطابق `src/` ويجب فحص السبب قبل أي نشر.

## 3) اختبارات الباحث (لا تحتاج بيانات حديث)
```
python3 -I -m unittest discover -s hadith-finder/tests -p "test_*.py"
node --test "hadith-finder/tests/*.test.mjs"
```
هذه الاختبارات تستعمل بيانات اصطناعية مكتوبة للاختبار، وليس فيها نص من HadeethEnc.

## 4) بيانات الباحث (محلية فقط، لا تُرفع إلى المستودع العام)
ملفات HadeethEnc الأصلية (ar.csv و tr.csv) لا تُحفظ في المستودع لأن شروط الاستخدام لم تُحسم بعد.
تُبنى الملفات المقسّمة والتحقق منها هكذا (المسارات تُمرَّر صراحةً):
```
python3 -I hadith-finder/tools/build_data.py --ar /path/ar.csv --tr /path/tr.csv --out /path/out
python3 -I hadith-finder/tools/verify_source.py --ar /path/ar.csv --tr /path/tr.csv --data /path/out
```
أداة التحقق تُرجع رمز خروج غير صفري عند أي فرق أو تكرار أو نقص أو زيادة أو رأس ناقص أو رابط مخالف.

## تحديثات الأمان للمكتبات
1. لا تُحدَّث المكتبات المثبّتة تلقائيًا.
2. عند صدور تحديث أمني: يُنشأ فرع مستقل، يُغيَّر الرقم في `requirements.txt` أو ملف القفل، ثم يُشغَّل بناء الموقع ويُقارَن بـ `docs/` وتُشغَّل الاختبارات، ولا يُدمج إلا إذا بقيت النتائج نظيفة.
3. تفعيل Dependabot (تنبيهات تلقائية) مقترح فقط وينتظر موافقة صاحب المشروع.
