# -*- coding: utf-8 -*-
"""يمنع نشر فهرس بحث قديم: يتحقق أن أجزاء الموسوعة (hadith-finder/data/parts) هي أجزاء بياناتها الحالية ونواة البحث الحالية.

    python3 src/tools/hadith_parts.py        # يطبع النتيجة، ويرجع 1 عند أي مخالفة

ويستدعيه src/build.py قبل البناء فيوقفه. أما توليد الأجزاء فبالأمر: node hadith-finder/tools/build_index.mjs
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIX = 'شغّل: node hadith-finder/tools/build_index.mjs ثم أعد البناء.'
NAME = re.compile(r'^(ar|tr)-(docs|words|lists|tree|more)-([0-9a-f]{10})\.json$')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def problems(data, core):
    """قائمة المخالفات بالعربية، وفارغة إن كان كل شيء مطابقًا."""
    try:
        man = json.load(open(os.path.join(data, 'manifest.json'), encoding='utf-8'))
    except (OSError, ValueError) as e:
        return [f'تعذّرت قراءة manifest.json: {e}']
    parts = man.get('parts')
    if not isinstance(parts, dict): return ['لم تُقسَّم البيانات إلى أجزاء بعد آخر تحديث لها']
    bad, names = [], set()
    if parts.get('core') != sha(core)[:10]: bad.append('نواة البحث (hadith-core.js) تغيّرت بعد توليد الأجزاء')
    cats = (man.get('cats') or {}).get('file')
    cat_sha = sha(os.path.join(data, cats)) if cats else ''
    for lang, P in parts['langs'].items():
        m = man['files'][lang]; full = [sha(os.path.join(data, m['file'])), sha(os.path.join(data, m['more_file'])), cat_sha]
        if P['src'].split(' ') != [x[:10] for x in full]: bad.append(f'بيانات اللغة ({lang}) أو أبوابها تغيّرت بعد توليد الأجزاء')
        if [m['sha256'], m['more_sha256']] != full[:2]: bad.append(f'ملفات بيانات ({lang}) لا تطابق بصماتها في manifest.json')
        names.update([P['tree']] + P['lists'] + [x[0] for k in ('words', 'docs', 'more') for x in P[k]])
    folder = os.path.join(data, 'parts'); there = set(os.listdir(folder)) if os.path.isdir(folder) else set()
    for f in sorted(names - there): bad.append('جزء ناقص: ' + f)
    for f in sorted(there - names): bad.append('ملف لا يخص هذه البيانات: ' + f)
    for f in sorted(names & there):
        m = NAME.match(f)
        if not m or sha(os.path.join(folder, f))[:10] != m.group(3): bad.append('جزء محتواه لا يطابق اسمه: ' + f)
    return bad


def require(data, core):
    bad = problems(data, core)
    if bad: sys.exit('✗ توقّف البناء: أجزاء الموسوعة الحديثية لا تطابق بياناتها.\n  - ' + '\n  - '.join(bad[:8]) + '\n' + FIX)


if __name__ == '__main__':
    require(os.path.join(ROOT, 'hadith-finder', 'data'), os.path.join(ROOT, 'src', 'assets', 'hadith-core.js'))
    print('✓ أجزاء الموسوعة الحديثية مطابقة لبياناتها ونواة البحث.')
