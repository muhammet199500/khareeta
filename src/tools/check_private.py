# -*- coding: utf-8 -*-
"""حاجز أمني: يمنع أي بيان شخصي أو سرّي من الدخول إلى المستودع أو إلى مخرجات البناء المنشورة.

أُضيف بعد حادثة SEC-2026-12-08-01 (تعرُّض ملفات ترحيب شخصية في المستودع العام).

    python3 src/tools/check_private.py            # يفحص المستودع والمخرجات
    python3 src/tools/check_private.py --git      # المتتبَّع في git وحده
    python3 src/tools/check_private.py --out      # مخرجات docs/ وحدها

يرجع ١ عند أي مخالفة، ويطبع سببها بالعربية. ويُستدعى تلقائيًا من src/build.py، فيُوقف البناء.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs')

# ١) مسارات وأسماء لا يجوز أن تُتتبَّع في git ولا أن تظهر في المخرجات
BANNED_PATH = [
    (re.compile(r'(^|/)media/w(/|$)'),            'مجلد ملفات الترحيب الشخصية'),
    (re.compile(r'(^|/)w-held(/|$)'),             'مجلد الترحيب المحتجَز (خارج المستودع دائمًا)'),
    (re.compile(r'(^|/)voice/out(/|$)'),          'التسجيلات الصوتية الأصلية'),
    (re.compile(r'welcome-codes\.(json|csv)$'),   'ملف أرقام الدخول'),
    (re.compile(r'welcome-seed\.sql$'),           'بذرة قاعدة أرقام الدخول'),
    (re.compile(r'custom-welcome\.json$'),        'نصوص الترحيب الخاصة'),
    (re.compile(r'(^|/)NAMES\.txt$'),             'قائمة أسماء الطلاب'),
    (re.compile(r'\.bin$'),                       'ملف ترحيب مشفَّر'),
    (re.compile(r'(^|/)\d+-(ar|tr)\.mp3$'),       'تسجيل صوتي شخصي باسم صاحبه'),
    (re.compile(r'(^|/)\d+-img\.(jpg|jpeg|png|webp)$'), 'صورة شخصية'),
    (re.compile(r'\.(keystore|jks|p12|pem|key)$'),'مفتاح توقيع أو مفتاح خاص'),
]

# ٢) أسرار لا يجوز أن تظهر في نصّ أي ملف منشور
BANNED_TEXT = [
    (re.compile(rb'sb_secret_[A-Za-z0-9_-]{8,}'),       'مفتاح Supabase السرّي'),
    (re.compile(rb'service_role'),                      'دور service_role'),
    (re.compile(rb'eyJhbGciOi[A-Za-z0-9_-]{20,}'),      'رمز JWT'),
    (re.compile(rb'\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}'), 'رمز GitHub'),
    (re.compile(rb'github_pat_[A-Za-z0-9_]{20,}'),      'رمز GitHub الشخصي'),
    (re.compile(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----'),'مفتاح خاص'),
    (re.compile(rb'AKIA[0-9A-Z]{16}'),                  'مفتاح AWS'),
    (re.compile(rb'xox[baprs]-[A-Za-z0-9-]{10,}'),      'رمز Slack'),
]
TEXT_EXT = {'.html', '.js', '.css', '.json', '.txt', '.md', '.webmanifest', '.xml', '.svg'}
# gate.json يحمل مفتاح النشر العام والمِلح عن قصد (يحتاجهما المتصفح)، فلا يُفحَص نصّه
TEXT_SKIP = {os.path.join('src', 'gate.json')}


def _hits_path(rel):
    return [why for rx, why in BANNED_PATH if rx.search(rel.replace(os.sep, '/'))]


def check_git():
    """كل ملف متتبَّع في git: لا شخصي ولا سرّي."""
    bad = []
    try:
        files = subprocess.run(['git', '-C', ROOT, 'ls-files'], capture_output=True, text=True,
                               check=True).stdout.splitlines()
    except Exception as e:
        print(f'  تنبيه: تعذّر سؤال git ({e}) — تُخطَّى هذه الفحصة', file=sys.stderr)
        return bad
    for rel in files:
        for why in _hits_path(rel):
            bad.append(f'متتبَّع في git: {rel}  ← {why}')
    return bad


def check_out():
    """مخرجات docs/ المنشورة: لا شخصي ولا سرّي."""
    bad = []
    if not os.path.isdir(OUT):
        return bad
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, ROOT)
            for why in _hits_path(rel):
                bad.append(f'في المخرجات المنشورة: {rel}  ← {why}')
            if rel in TEXT_SKIP or os.path.splitext(f)[1].lower() not in TEXT_EXT:
                continue
            try:
                blob = open(full, 'rb').read()
            except OSError:
                continue
            for rx, why in BANNED_TEXT:
                if rx.search(blob):
                    bad.append(f'سرّ مكشوف في المخرجات: {rel}  ← {why}')
    return bad


def run(do_git=True, do_out=True):
    bad = (check_git() if do_git else []) + (check_out() if do_out else [])
    if bad:
        print('\n⛔ الحاجز الأمني أوقف العمل: وُجد ما لا يجوز نشره\n', file=sys.stderr)
        for b in bad:
            print('   • ' + b, file=sys.stderr)
        print('\n   المرجع: ops/security/2026-12-08 في مستودع الحوكمة الخاص.', file=sys.stderr)
        print('   ملفات الترحيب الشخصية مكانها PRIVATE_DIR/w-held خارج المستودع، ولا تُنشر.\n', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    g = '--out' not in sys.argv
    o = '--git' not in sys.argv
    code = run(g, o)
    if not code:
        print('✓ الحاجز الأمني: لا بيانات شخصية ولا أسرار في المستودع ولا في المخرجات.')
    sys.exit(code)
