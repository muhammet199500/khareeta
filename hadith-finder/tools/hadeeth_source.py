"""قراءة ملفات HadeethEnc الرسمية (CSV). مشتركة بين أداة البناء وأداة التحقق.

لا تعدّل أي نص: تنقله كما ورد. شكل الملف (كما فُحص في الإصدارين العربي 1.8.0 والتركي 1.71.0):
  السجل الأول: خلية واحدة متعددة الأسطر هي ترويسة المصدر (فيها الإصدار ورابط التحديث وعبارة عدم الحذف).
  السجل الثاني: أسماء الأعمدة.  ثم سجل لكل حديث.
"""
import csv
import hashlib
import re

csv.field_size_limit(10 ** 8)

DONT_REMOVE = "PLEASE DON'T REMOVE THIS IMPORTANT INFORMATION!"
LANGS = ("ar", "tr")

# أعمدة الملف الأساسي (الذي يُحمَّل للبحث): المتن والعنوان والشرح والدرجة والتخريج والرابط
IMPORT_COLUMNS = {
    "ar": ["id", "title", "hadith_text", "explanation", "grade", "takhrij", "link"],
    "tr": ["id", "title", "hadith_text", "explanation", "grade", "takhrij", "link", "hadith_text_ar"],
}
# أعمدة ملف التفاصيل (يُحمَّل عند الحاجة فقط): الفوائد ومعاني الكلمات. تُنقل كما وردت، ولا تُولَّد ولا تُترجم.
# معاني الكلمات غير موجودة في المصدر التركي أصلًا، والفوائد التركية ليست لكل حديث؛ فلا يُدرج إلا ما ورد.
EXTRA_COLUMNS = {
    "ar": ["word_meanings", "benefits"],
    "tr": ["benefits"],
}
NOT_IMPORTED = {
    "ar": [],
    "tr": ["title_ar", "explanation_ar", "benefits_ar", "grade_ar", "takhrij_ar", "lang"],
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_header(header, lang):
    """يستخرج من نص الترويسة: الإصدار والتاريخ والمصدر ورابط التحديث. يرفع ValueError إن نقص شيء."""
    m_ver = re.search(r"Last update:\s*(\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}:\d{2}))?\s*\(v(\d+(?:\.\d+)*)\)", header)
    m_src = re.search(r"Source:\s*(\S+)", header)
    m_chk = re.search(r"Check for updates:\s*(\S+)", header)
    if not (m_ver and m_src and m_chk):
        raise ValueError("ترويسة المصدر ناقصة (الإصدار أو المصدر أو رابط التحديث)")
    if DONT_REMOVE not in header:
        raise ValueError("ترويسة المصدر لا تحوي عبارة عدم الحذف")
    return {
        "version": m_ver.group(3), "updated": m_ver.group(1), "updated_time": m_ver.group(2) or "",
        "source": m_src.group(1), "check_url": m_chk.group(1),
    }


def read_source(path, lang):
    """يعيد {'header', 'info', 'columns', 'rows'}؛ rows قائمة قواميس بالترتيب نفسه في الملف."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        records = list(csv.reader(f))
    if len(records) < 3 or len(records[0]) < 1:
        raise ValueError("الملف أقصر من المتوقع")
    header = records[0][0]
    columns = records[1]
    for need in IMPORT_COLUMNS[lang] + EXTRA_COLUMNS[lang]:
        if need not in columns:
            raise ValueError("العمود المطلوب غير موجود في المصدر: " + need)
    rows = []
    for i, r in enumerate(records[2:], start=3):
        if len(r) != len(columns):
            raise ValueError("سجل رقم %d عدد أعمدته %d وليس %d" % (i, len(r), len(columns)))
        rows.append(dict(zip(columns, r)))
    return {"header": header, "info": parse_header(header, lang), "columns": columns, "rows": rows}
