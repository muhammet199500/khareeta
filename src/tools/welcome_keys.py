# -*- coding: utf-8 -*-
"""Personal entry codes with a welcome by name.
Each line of NAMES.txt is one person: «الاسم بالعربية|Türkçe ad» or «…|…|f» for a woman (feminine welcome),
or «…|…|f|key» for a personal welcome text taken from PRIVATE_DIR/../custom-welcome.json;
the same name twice = two people, two codes.
PBKDF2-SHA256 of the code gives 64 bytes: the first 32 are the AES-GCM key for the name, the next 16 (hex) are the id.
Nothing goes into the site: the id and the encrypted name go to the server table welcome_codes, through the SQL
written to PRIVATE_DIR/welcome-seed.sql (re-running keeps who has already used a code).

    python3 src/tools/welcome_keys.py NAMES.txt PRIVATE_DIR [--renew]
Codes are 8 digits (12345678). --renew issues new codes to everyone (old ones stop working).
Photo: PRIVATE_DIR/../voice/out/{line}-img.jpg, if present, is shown on that person's welcome screen (encrypted the same way, {id}-img.bin).
Voice: PRIVATE_DIR/../voice/out/{line}-{ar|tr}.mp3, if present, is encrypted with the same key into
PRIVATE_DIR/w-held/<id>-<lang>.bin. Security (2026-12-02): these files are NEVER written into the site; they wait
there until a server-side delivery replaces the old public folder.
Codes already issued (PRIVATE_DIR/welcome-codes.json) are kept for the same line number; keep PRIVATE_DIR outside the repo.
"""
import sys, os, json, secrets, hashlib, base64, csv
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITER = 200000
def norm(c): return ''.join(ch for ch in c if ch.isdigit())
def newcode(): return f'{secrets.randbelow(10**8):08d}'
def clean(s): return ' '.join(s.replace('‏', '').replace('‎', '').split())
def b64(b): return base64.b64encode(b).decode()
def main(names_path, priv, renew=False):
    rows = []
    # ترحيب خاص لشخص بعينه: «الاسم|Ad|f|مفتاح»، ونصّه في PRIVATE_DIR/../custom-welcome.json تحت المفتاح نفسه
    # ({"مفتاح": {"ar": [سطر، سطر، سطر], "tr": [...]}})، فيحل محل نص الترحيب العام
    cp = os.path.join(os.path.dirname(os.path.abspath(priv)), 'custom-welcome.json')
    custom = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else {}
    for l in open(names_path, encoding='utf-8'):
        l = clean(l)
        if not l: continue
        ar, _, rest = l.partition('|'); tr, _, rest = rest.partition('|'); sx, _, mk = rest.partition('|')
        r = {'ar': clean(ar), 'tr': clean(tr) or clean(ar)}
        if clean(sx) == 'f': r['g'] = 'f'   # «الاسم|Ad|f» = مؤنث
        if clean(mk): r['m'] = custom[clean(mk)]
        rows.append(r)
    pj = os.path.join(priv, 'welcome-codes.json')
    old = json.load(open(pj, encoding='utf-8')) if os.path.exists(pj) and not renew else []
    used = {r['code'] for r in old}
    out = []
    for i, r in enumerate(rows):
        c = old[i]['code'] if i < len(old) else None
        while not c or (c in used and (i >= len(old))):
            c = newcode()
        used.add(c); out.append(dict(r, code=c))
    gp = os.path.join(ROOT, 'gate.json'); g = json.load(open(gp, encoding='utf-8'))
    if renew: g['wsalt'] = secrets.token_hex(8); g['iter'] = ITER
    ws = g.setdefault('wsalt', secrets.token_hex(8)); it = g.setdefault('iter', ITER)
    vdir = os.path.join(os.path.dirname(os.path.abspath(priv)), 'voice', 'out'); wdir = os.path.join(os.path.abspath(priv), 'w-held')  # security: never inside the site (2026-12-02)
    os.makedirs(wdir, exist_ok=True); keep = set()
    g['keys'] = {k: v for k, v in g.get('keys', {}).items() if not k.startswith('w')}
    json.dump(g, open(gp, 'w', encoding='utf-8'), indent=1)
    rows_sql = []
    for r in out:
        dk = hashlib.pbkdf2_hmac('sha256', norm(r['code']).encode(), (ws + ':v2').encode(), it, 64)
        r['kid'] = dk[32:48].hex()
        fid = hashlib.sha256(dk[:32] + b'audio').hexdigest()[:24]
        for lang in ('ar', 'tr'):
            src = os.path.join(vdir, f"{out.index(r) + 1}-{lang}.mp3")
            if os.path.exists(src):
                iv = secrets.token_bytes(12); name = f'{fid}-{lang}.bin'; keep.add(name)
                open(os.path.join(wdir, name), 'wb').write(iv + AESGCM(dk[:32]).encrypt(iv, open(src, 'rb').read(), None))
        img = os.path.join(vdir, f"{out.index(r) + 1}-img.jpg")   # صورة اختيارية تظهر في شاشة الترحيب لصاحبها وحده
        if os.path.exists(img):
            iv = secrets.token_bytes(12); name = f'{fid}-img.bin'; keep.add(name); r['p'] = 1
            open(os.path.join(wdir, name), 'wb').write(iv + AESGCM(dk[:32]).encrypt(iv, open(img, 'rb').read(), None))
        iv = secrets.token_bytes(12)
        pt = json.dumps({k: r[k] for k in ('ar', 'tr', 'g', 'm', 'p') if k in r}, ensure_ascii=False).encode()
        rows_sql.append(f"('{r['kid']}','{b64(iv)}','{b64(AESGCM(dk[:32]).encrypt(iv, pt, None))}')")
    for fn in os.listdir(wdir):
        if fn.endswith('.bin') and fn not in keep: os.remove(os.path.join(wdir, fn))
    kids = ','.join(f"'{r['kid']}'" for r in out)
    sql = (f'delete from public.welcome_codes where kid not in ({kids});\n' + 'insert into public.welcome_codes (kid, iv, ct) values\n' + ',\n'.join(rows_sql) +
           '\non conflict (kid) do update set iv = excluded.iv, ct = excluded.ct;\n')
    os.makedirs(priv, exist_ok=True)
    json.dump(out, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(priv, 'welcome-seed.sql'), 'w', encoding='utf-8').write(sql)
    with open(os.path.join(priv, 'welcome-codes.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['#', 'الاسم', 'Türkçe', 'الرمز', 'الرابط العربي', 'Türkçe bağlantı'])
        for i, r in enumerate(out, 1): w.writerow([i, r['ar'], r['tr'], r['code'], f"https://tevhidim.com/?c={r['code']}", f"https://tevhidim.com/tr/?c={r['code']}"])
    print(len(out), 'codes')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], '--renew' in sys.argv)
