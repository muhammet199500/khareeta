#!/usr/bin/env python3
"""كم ينزل لمن عاد إلى الموسوعة بعد تحديث صغير في بياناتها؟
  python3 hadith-finder/bench/scale/update_cost.py
يعمل على نسخة مؤقتة من البيانات تُحذف بعده، ولا يمسّ الأصل. والكلمات المضافة مصنوعة. يلزم Node، وتأخذ نحو 20 ثانية."""
import glob, gzip, hashlib, json, os, shutil, subprocess, tempfile
KH = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); DATA = os.path.join(KH, 'hadith-finder', 'data')
gz = lambda p: len(gzip.compress(open(p, 'rb').read(), 6)); mb = lambda n: f'{n / 1e6:.2f}'
parts = lambda d, l: {os.path.basename(p): gz(p) for p in glob.glob(f'{d}/parts/{l}-*.json') if f'/{l}-more-' not in p}      # «الفوائد» لا تُحفظ إلا إن فُتحت

def run(tmp, name, l, change):
    d = os.path.join(tmp, 'data'); shutil.rmtree(d, ignore_errors=True); shutil.copytree(DATA, d)
    man = json.load(open(f'{d}/manifest.json', encoding='utf-8')); m = man['files'][l]; p = f"{d}/{m['file']}"; raw = open(p, encoding='utf-8').read(); data = json.loads(raw)
    pack = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')) + raw[len(raw.rstrip('\n')):]
    assert pack(data) == raw, 'شكل ملف البيانات تغيّر: عدّل pack'
    change(data['docs']); open(p, 'w', encoding='utf-8').write(pack(data))
    m['sha256'] = hashlib.sha256(open(p, 'rb').read()).hexdigest(); m['count'] = len(data['docs']); json.dump(man, open(f'{d}/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run(['node', f'{KH}/hadith-finder/tools/build_index.mjs', '--data', d], capture_output=True, text=True); assert r.returncode == 0, r.stderr[:500]
    old, now = parts(DATA, l), parts(d, l); new = [v for k, v in now.items() if k not in old]
    return f'| {name} | {mb(gz(p))} م.ب | {mb(sum(new))} م.ب ({len(new)} من {len(now)} جزءًا) |'

def grade(docs): x = docs[len(docs) // 2]; x['grade'] = (x.get('grade') or '') + ' '
def word(docs): docs[len(docs) // 2]['hadith_text'] += ' كلمةمصنوعة'
def add(docs): last = docs[-1]; docs += [{**last, 'id': str(9900000 + i), 'title': f'كلمات مصنوعة للقياس {i}'} for i in range(10)]

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        print('| ما تغيّر | قبل: ملف اللغة كله | بعد |\n|---|---|---|')
        for l, t in (('ar', 'العربية'), ('tr', 'التركية')):
            for name, f in (('حكم حديث واحد', grade), ('كلمة في حديث واحد', word), ('عشرة أحاديث جديدة', add)): print(run(tmp, f'{name}، {t}', l, f), flush=True)
