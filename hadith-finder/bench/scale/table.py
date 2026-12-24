#!/usr/bin/env python3
"""جدول «قبل وبعد» من نتائج القياس (results-scale/before و after).
  python3 hadith-finder/bench/scale/table.py [--write]     # --write: يكتب الجدول في results-scale/README.md بين علامتيه"""
import json, os, re, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results-scale')
sec = lambda v: f'{v / 1000:.1f} ث' if v >= 1000 else f'{v:.0f} م.ث'
size = lambda v: f'{v / 1024:.1f} م.ب' if v >= 1024 else f'{v:.0f} ك.ب'
mb = lambda v: f'{v:.0f} م.ب'
worst = lambda S, *names: max(S[n]['ms'] for n in names)
ROWS = [
    ('أول زيارة: يظهر «حديث اليوم» بعد', lambda S: sec(S['first_visit']['ms'])),
    ('ونُقل له من البيانات', lambda S: size(S['first_visit']['data_kb'])),
    ('رابط بحث يُفتح على جهاز لا شيء فيه: أول النتائج بعد', lambda S: sec(S['cold_query']['ms'])),
    ('ونُقل له من البيانات (بعدد ملفاتها)', lambda S: f"{size(S['cold_query']['data_kb'])} ({S['cold_query']['data_requests']})"),
    ('38 بحثًا في أول زيارة، حتى أول نتيجة: الوسيط / أبطأ 5%', lambda S: f"{sec(S['searches']['first_p50_ms'])} / {sec(S['searches']['first_p95_ms'])}"),
    ('وحتى تمام الصفحة (20 نتيجة)', lambda S: f"{sec(S['searches']['p50_ms'])} / {sec(S['searches']['p95_ms'])}"),
    ('فتح الأبواب أول مرة، ثم باب، ثم حديث (الأبطأ)', lambda S: ' ، '.join(sec(x) for x in (S['browse']['ms'], worst(S, 'category_1', 'category_2', 'category_3'), worst(S, 'read_1', 'read_2', 'read_3')))),
    ('ذاكرة محرك البحث', lambda S: mb(S['memory']['worker_heap_mb'])),
    ('أعلى ما بلغته ذاكرة الصفحة كلها', lambda S: mb(S['memory']['renderer_peak_mb'])),
    ('حتى تعمل بلا إنترنت: ملفات البيانات وحجمها', lambda S: f"{S['total_until_complete']['data_requests']} ، {size(S['total_until_complete']['data_kb'])}"),
    ('زيارة تالية: يظهر المحتوى بعد', lambda S: sec(S['return_visit']['ms'])),
    ('و38 بحثًا فيها، حتى تمام الصفحة: الوسيط / أبطأ 5%', lambda S: f"{sec(S['return_searches']['p50_ms'])} / {sec(S['return_searches']['p95_ms'])}"),
    ('زيارة بعد تحديث البيانات: يظهر المحتوى بعد', lambda S: sec(S['update_visit']['ms'])),
    ('وما نُقل من البيانات بعد التحديث (بعدد ملفاتها)', lambda S: f"{size(S['update_total']['data_kb'])} ({S['update_total']['data_requests']})"),
]
def load(label, name):
    p = os.path.join(OUT, label, name + '.json'); return json.load(open(p, encoding='utf-8'))['steps'] if os.path.exists(p) else None
def cell(S, f):
    if S is None: return 'لم يُقس'
    try: return f(S)
    except KeyError: return '—'
def table():
    out = []
    for name, title in (('x1-ar', 'حجم اليوم ×1، العربية'), ('x1-tr', '×1، التركية'), ('x10-ar', '×10، العربية (35,820 حديثًا)'), ('x10-tr', '×10، التركية (21,500)'), ('x100-ar', '×100، العربية (358,200)، والشبكة بلا إبطاء')):
        B, A = load('before', name), load('after', name)
        if B or A: out += [f'**{title}**', '', '| | قبل | بعد |', '|---|---|---|'] + [f'| {t} | {cell(B, f)} | {cell(A, f)} |' for t, f in ROWS if (cell(B, f), cell(A, f)) != ('—', '—')] + ['']
    return '\n'.join(out).strip()
if __name__ == '__main__':
    t = table(); print(t)
    if '--write' in sys.argv:
        p = os.path.join(OUT, 'README.md'); s = open(p, encoding='utf-8').read(); n = re.sub(r'(<!-- الجدول -->\n).*?(\n<!-- نهاية الجدول -->)', lambda m: m.group(1) + t + m.group(2), s, flags=re.S)
        if n == s and t not in s: sys.exit('لم توجد علامتا الجدول في README.md')
        open(p, 'w', encoding='utf-8').write(n)
