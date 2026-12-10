#!/usr/bin/env python3
"""إضافة رموز ترحيب جديدة دون المساس بالرموز القائمة (إضافة فقط، لا حذف ولا تجديد).

الاستعمال:
    python3 src/tools/welcome_add.py ENTRIES.txt VOICE_DIR OUT_DIR

ENTRIES.txt: سطر لكل شخص بالشكل «الاسم بالعربية|Ad|f»، والحرف f اختياري للمؤنث (مثل welcome_keys.py).
VOICE_DIR : voice/{رقم السطر}-{ar|tr}.mp3 (يُشفَّر كل ملف بمفتاح مشتق من رمز صاحبه).
            يكفي صوت لغة واحدة؛ اللغة التي ليس لها ملف يظهر ترحيبها مكتوبًا بلا صوت.
OUT_DIR   : مجلد خاص خارج المستودع، يُكتب فيه:
            added-codes.json  الرموز (سرّية)
            added-seed.sql    إدراج فقط (on conflict do nothing) ينفّذه صاحب المشروع في Supabase
            added-codes.csv   الرموز والروابط
            names-lines.txt   الأسطر التي تُلحق بملف NAMES.txt الخاص

الفرق عن welcome_keys.py: لا يحذف من الجدول ولا من src/media/w شيئًا، ولا يغيّر wsalt،
ولا يلمس gate.json، فتبقى الرموز المُصدَرة سابقًا كما هي.
"""
import sys, os, json, secrets, hashlib, base64, csv
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def newcode(): return f'{secrets.randbelow(10**8):08d}'
def clean(s): return ' '.join(s.replace('‏', '').replace('‎', '').split())
def b64(b): return base64.b64encode(b).decode()

def main(names_path, vdir, out_dir):
    g = json.load(open(os.path.join(ROOT, 'gate.json'), encoding='utf-8'))
    ws, it = g['wsalt'], g['iter']          # للقراءة فقط
    wdir = os.path.join(out_dir, 'w-held')  # أمان (2026-12-02): لا تُكتب ملفات شخصية داخل الموقع أبدًا
    os.makedirs(wdir, exist_ok=True)
    rows = []
    for l in open(names_path, encoding='utf-8'):
        l = clean(l)
        if not l: continue
        ar, _, rest = l.partition('|'); tr, _, sx = rest.partition('|')
        r = {'ar': clean(ar), 'tr': clean(tr) or clean(ar)}
        if clean(sx) == 'f': r['g'] = 'f'
        rows.append(r)
    used, sql_rows, planned = set(), [], []
    for i, r in enumerate(rows, 1):
        code = newcode()
        while code in used: code = newcode()
        used.add(code)
        dk = hashlib.pbkdf2_hmac('sha256', code.encode(), (ws + ':v2').encode(), it, 64)
        r['code'] = code; r['kid'] = dk[32:48].hex()
        fid = hashlib.sha256(dk[:32] + b'audio').hexdigest()[:24]
        files = {}
        for lang in ('ar', 'tr'):
            src = os.path.join(vdir, f'{i}-{lang}.mp3')
            if not os.path.exists(src):
                print(f'لا صوت {lang} للسطر {i}: يظهر ترحيبه مكتوبًا بلا صوت'); continue
            name = f'{fid}-{lang}.bin'
            if os.path.exists(os.path.join(wdir, name)): sys.exit(f'تعارض في اسم الملف {name}؛ أعد التشغيل')
            files[name] = (src, dk[:32])
        if not files: print(f'السطر {i} بلا صوت: يظهر ترحيبه مكتوبًا فقط (الأصوات الشخصية لا تُنشر في الموقع منذ 2026-12-02)')
        iv = secrets.token_bytes(12)
        pt = json.dumps({k: r[k] for k in ('ar', 'tr', 'g') if k in r}, ensure_ascii=False).encode()
        sql_rows.append(f"('{r['kid']}','{b64(iv)}','{b64(AESGCM(dk[:32]).encrypt(iv, pt, None))}')")
        planned.append(files)
    for files in planned:
        for name, (src, key) in files.items():
            iv = secrets.token_bytes(12)
            open(os.path.join(wdir, name), 'wb').write(iv + AESGCM(key).encrypt(iv, open(src, 'rb').read(), None))
    os.makedirs(out_dir, exist_ok=True)
    sql = ('insert into public.welcome_codes (kid, iv, ct) values\n' + ',\n'.join(sql_rows) + '\non conflict (kid) do nothing;\n')
    open(os.path.join(out_dir, 'added-seed.sql'), 'w', encoding='utf-8').write(sql)
    json.dump(rows, open(os.path.join(out_dir, 'added-codes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, 'added-codes.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['#', 'الاسم', 'Türkçe', 'الرمز', 'الرابط العربي', 'Türkçe bağlantı'])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r['ar'], r['tr'], r['code'], f"https://tevhidim.com/?c={r['code']}", f"https://tevhidim.com/tr/?c={r['code']}"])
    with open(os.path.join(out_dir, 'names-lines.txt'), 'w', encoding='utf-8') as f:
        for r in rows: f.write(f"{r['ar']}|{r['tr']}" + ('|f' if r.get('g') == 'f' else '') + '\n')
    print(len(rows), 'رموز جديدة؛ لم يُحذف شيء')

if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit(__doc__)
    main(*sys.argv[1:4])
