"""بيانات كل درس وحده (خريطته وأسئلة اختباره وعبارته الجامعة)، من الملف الواحد src/maps/data.js و data_tr.js.

المصدر يبقى ملفًا واحدًا لكل لغة كما هو. وهذه الدوال تقسمه عند البناء، فلا تحمّل صفحة الدرس إلا بيانات درسها
مهما كثرت الدروس: خريطة الدرس في ملف map.js داخل مجلده، وأسئلته داخل صفحة الاختبار نفسها.
ومطابقة الأقسام للأصل يفحصها tests/unit/lesson-data.test.mjs.
"""
import functools, json, os, re

MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps')
STR = r'"(?:[^"\\]|\\.)*"'                                   # كل نصوص الملف بين علامتي "…"
TOKEN = re.compile(STR + r'|/\*.*?\*/|[\[\]{}]|\b\w+(?=\s*:)', re.S)

def slug(n): return f'f{n - 100}' if n > 100 else f'l{n}'     # كما في صفحات الدروس: 101 ← f1

def source(lang):
    """نص الملف كما يُنشر"""
    if lang == 'ar': return open(f'{MAPS}/data.js', encoding='utf-8').read().replace('tag: "تنبيه للمعلم"', 'tag: "تنبيه"')
    return open(f'{MAPS}/data_tr.js', encoding='utf-8').read().replace('tag: "Öğretmene not"', 'tag: "Not"')

def value(s, i):
    """القيمة التي يبدأ قوسها عند i، حتى قوسها المغلق (الأقواس داخل النصوص لا تُحسب)"""
    depth = 0
    for m in TOKEN.finditer(s, i):
        t = m.group(0)
        if t in '[{': depth += 1
        elif t in ']}':
            depth -= 1
            if not depth: return s[i:m.end()]
    raise SystemExit('ملف الخرائط: قوس بلا إغلاق')

def top(obj, key):
    """موضع قيمة المفتاح key في المستوى الأول من الكائن، أو None"""
    depth = 0
    for m in TOKEN.finditer(obj):
        t = m.group(0)
        if t in '[{': depth += 1
        elif t in ']}': depth -= 1
        elif depth == 1 and t.strip('"') == key:
            c = re.compile(r'\s*:\s*').match(obj, m.end())
            if c: return c.end()
    return None

@functools.lru_cache(None)
def lessons(lang):
    """{رقم الدرس: var, js (كل جمله), series, quiz, jamia} بترتيب الملف، ومعها واجهة الاختبار المشتركة"""
    s = source(lang); blocks = {}
    for p in re.split(r'^(?=window\.[A-Z0-9]+\b)', s, flags=re.M)[1:]:      # كل جملة تبدأ في أول السطر باسم درسها
        v = re.match(r'window\.([A-Z0-9]+)', p).group(1); blocks[v] = blocks.get(v, '') + p
    names = re.findall(r'window\.([A-Z0-9]+)', blocks.pop('LESSONS')[len('window.LESSONS'):])
    def after(js, head):                                      # قيمة جملة «head = …»
        i = js.find(head + ' = '); return None if i < 0 else value(js, i + len(head) + 3)
    ui, letters = after(blocks['LESSON'], 'window.LESSON.ui'), after(blocks['LESSON'], 'window.LESSON.ui.letters')
    out = {}
    for i, v in enumerate(names):
        js = blocks[v]; obj = value(js, js.index('{'))
        def get(key, d=None):
            k = top(obj, key); m = k is not None and re.compile(STR + r'|\d+').match(obj, k)
            return json.loads(m.group(0)) if m else d
        q = after(js, f'window.{v}.quiz')
        if q is None and top(obj, 'quiz') is not None: q = value(obj, top(obj, 'quiz'))
        if v != 'LESSON' and not re.search(r'\bui"?(?: =|:) window\.LESSON\.ui\b', js): raise SystemExit(f'ملف الخرائط ({lang}): {v} بلا واجهة الاختبار المشتركة')
        if not q or not get('jamia'): raise SystemExit(f'ملف الخرائط ({lang}): {v} بلا أسئلة أو بلا عبارة جامعة')
        n = get('n', i + 1)
        if n in out: raise SystemExit(f'ملف الخرائط ({lang}): الرقم {n} لدرسين')
        out[n] = dict(var=v, js=js, series=get('series', 'taghut'), quiz=q, jamia=get('jamia'))
    return out, f'let u={ui};u.letters={letters};'

def quiz_script(lang, ns):
    """أسئلة هذه الدروس داخل صفحة الاختبار: بلغة الصفحة في LESSONS، وباللغة الأخرى في LESSONS_OTHER لزر اللغة داخل الاختبار"""
    def part(lang, name):
        L, ui = lessons(lang)
        rows = ','.join(f'{{n:{n},series:"{L[n]["series"]}",ui:u,quiz:{L[n]["quiz"]}}}' for n in ns)
        return '{' + (ui + f'window.{name}=[{rows}];').replace('</', '<\\/') + '}'
    return '<script id="quizData">' + part(lang, 'LESSONS') + '\n' + part('tr' if lang == 'ar' else 'ar', 'LESSONS_OTHER') + '</script>'

def map_js(lang, n, mark):
    """ملف خريطة درس واحد. mark(نص بطاقة) ← النص ومعه أزرار معاني الكلمات"""
    L, ui = lessons(lang); x = L[n]; v = x['var']
    js = re.sub(r'(\b(?:body|big): )(' + STR + ')', lambda m: m.group(1) + json.dumps(mark(json.loads(m.group(2))), ensure_ascii=False), x['js'])
    if v != 'LESSON': js = '{' + ui + 'window.LESSON={ui:u};}\n' + js
    return js.rstrip() + f'\nwindow.{v}.n={n};window.{v}.series="{x["series"]}";\nwindow.LESSONS=[window.{v}];\n'
