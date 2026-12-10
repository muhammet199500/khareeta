# استعادة النسخة الاحتياطية (خطوات)

المطلوب: Python 3.13 و git، وجهاز نظيف.

1) تحقق من بصمة الأرشيف (تُقارَن بالقيمة المسجَّلة في ملف `.sha256` المرافق وفي تقرير النسخة):
```
sha256sum -c tevhidim-backup-YYYY-MM-DD.tar.gz.sha256
```
2) شغّل تجربة الاستعادة الآلية (تفك الأرشيف في مجلد فارغ جديد، وتتحقق من بصمة كل ملف، وتستنسخ المستودع من الحزمة، وتبني الموقع، وتقارنه بـ docs/):
```
python3 -I restore_drill.py --archive tevhidim-backup-YYYY-MM-DD.tar.gz --workdir /مجلد/جديد/فارغ
```
رمز الخروج 0 يعني نجاح الاستعادة؛ أي قيمة أخرى تعني فشلًا مع رسالة السبب.

3) استعادة يدوية (إن لزم):
```
tar -xzf tevhidim-backup-YYYY-MM-DD.tar.gz
git clone tevhidim-backup-YYYY-MM-DD/repo.bundle khareeta
```
ملفات المصدر والبيانات في `tevhidim-backup-YYYY-MM-DD/extra/`، والبيان بالبصمات الكاملة في `MANIFEST.json`.

الأسرار والمفاتيح ورموز الاسترداد ليست في هذا الأرشيف ولا تُوضع فيه.
