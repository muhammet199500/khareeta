# خطواتك أنت على GitHub (مرتّبة، وكل خطوة تحتاج صلاحيتك)

لا أستطيع تنفيذها بنفسي لأنها إعدادات حسابك. اتبعها بالترتيب، وأخبرني بعد كل خطوة لأتحقق من أثرها.

## 1) تفعيل التحقق بخطوتين (2FA) لحسابك
GitHub ← صورتك ← Settings ← Password and authentication ← Two-factor authentication ← تفعيل (يُفضَّل تطبيق مصادقة أو مفتاح مرور).
- احفظ **رموز الاسترداد** في مدير كلمات المرور أو حاوية مشفّرة، لا في مجلد المشروع ولا في المحادثة.
- لماذا أولًا؟ لأن كل ما بعده يحميه حسابك؛ وإن سُرق الحساب فلا قيمة لبقية الحماية.

## 2) فحص الأسرار وحماية الدفع (مجاني للمستودعات العامة)
المستودع ← Settings ← Code security (أو Advanced Security) ←
- **Secret scanning**: فعّله (قد يكون مفعّلًا افتراضيًا).
- **Push protection**: فعّله (يمنع رفع مفتاح سري بالخطأ).
- Dependabot alerts: **اقتراح فقط**، فعّله إن وافقت (تنبيهات لا تغيّر شيئًا).
نتيجة فحصي (gitleaks) أنه لا أسرار حقيقية في التاريخ الحالي؛ هذا الإعداد يحميك مستقبلًا.

## 3) أثبتُّ لك أن الفحوص تعمل
على طلب الدمج التجريبي رقم 6: الفحصان `tests` و`docs-in-sync` نجحا، ثم فشلا عند كسرٍ مقصود، ثم نجحا بعد التراجع. فيمكنك الآن جعلهما إلزاميين.

## 4) حماية فرع main (القرار لك، وفيه أثر على طريقة عملنا)
Settings ← Rules ← Rulesets ← New ruleset ← New branch ruleset:
- Target: `main`.
- **Require a pull request before merging**.
- **Require status checks to pass**: أضف `tests` و`docs-in-sync` (تظهر في القائمة لأنها عملت مؤخرًا).
- **Block force pushes** و**Restrict deletions**.
تنبيه مهم: اليوم تُنشر تعديلات الموقع بالدمج في `main`. بعد هذه القاعدة لن يُدمج شيء في `main` إلا عبر طلب دمج ناجح الفحص، وهذا أبطأ قليلًا وأكثر أمانًا. إن أردت استثناءك أنت (Bypass) لحالات الطوارئ فأضف نفسك في Bypass list، لكنه يُضعف الحماية.
لا تُفعّل «الإلزام» قبل أن تتأكد أنك موافق على تغيّر هذا المسار.

## 5) صلاحيات Actions
Settings ← Actions ← General:
- Workflow permissions: **Read repository contents** (القراءة فقط).
- Allow actions: اجعلها **GitHub-owned actions فقط** (ما نستعمله كله من GitHub: checkout وsetup-python وsetup-node).

## 6) Cloudflare (ملاحظة اكتشفتها)
ظهر على طلب الدمج التجريبي فحص باسم «Workers Builds: khareeta» من Cloudflare، أي أن Cloudflare يبني تلقائيًا فروعًا غير `main`.
- الأرجح أنه لا ينشر إلى الإنتاج من فرع تجريبي، **لكني لا أرى لوحة Cloudflare ولا أستطيع الجزم**.
- افتح Cloudflare ← Workers ← khareeta ← Settings ← Builds ← Branch control، وتأكد أن «Non-production branch builds» لا تنفّذ أمر نشر (deploy) للإنتاج، أو عطّلها إن لم تحتجها.
- هذا يخص عامل التذكيرات (remind/worker.js) لا صفحات الموقع.

## 7) لاحقًا (لا تفعله الآن)
- M9 حماية الفرع تكتمل بعد الخطوات أعلاه.
- التحديث الشهري (M8) وربط الدرر (M11) ينتظران حسم شروط HadeethEnc وتوكن الدرر.
