# -*- coding: utf-8 -*-
"""Personal entry codes with a welcome by name.
Each line of NAMES.txt is one person: «الاسم بالعربية|Türkçe ad» (same name twice = two people, two codes).
PBKDF2-SHA256 of the code gives 64 bytes: the first 32 are the AES-GCM key for the name, the next 16 (hex) are the id.
Nothing goes into the site: the id and the encrypted name go to the server table welcome_codes, through the SQL
written to PRIVATE_DIR/welcome-seed.sql (re-running keeps who has already used a code).

    python3 src/tools/welcome_keys.py NAMES.txt PRIVATE_DIR
Codes already issued (PRIVATE_DIR/welcome-codes.json) are kept for the same line number; keep PRIVATE_DIR outside the repo.
"""
import sys, os, json, secrets, hashlib, base64, csv
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
ITER = 60000
def norm(c): return ''.join(ch for ch in c.upper() if ch.isalnum())
def clean(s): return ' '.join(s.replace('‏', '').replace('‎', '').split())
def b64(b): return base64.b64encode(b).decode()
def main(names_path, priv):
    rows = []
    for l in open(names_path, encoding='utf-8'):
        l = clean(l)
        if not l: continue
        ar, _, tr = l.partition('|'); rows.append({'ar': clean(ar), 'tr': clean(tr) or clean(ar)})
    pj = os.path.join(priv, 'welcome-codes.json')
    old = json.load(open(pj, encoding='utf-8')) if os.path.exists(pj) else []
    used = {r['code'] for r in old}
    out = []
    for i, r in enumerate(rows):
        c = old[i]['code'] if i < len(old) else None
        while not c or (c in used and (i >= len(old))):
            c = ''.join(secrets.choice(ABC) for _ in range(4)) + '-' + ''.join(secrets.choice(ABC) for _ in range(4))
        used.add(c); out.append(dict(r, code=c))
    gp = os.path.join(ROOT, 'gate.json'); g = json.load(open(gp, encoding='utf-8'))
    ws = g.setdefault('wsalt', secrets.token_hex(8)); it = g.setdefault('iter', ITER)
    g['keys'] = {k: v for k, v in g.get('keys', {}).items() if not k.startswith('w')}
    json.dump(g, open(gp, 'w', encoding='utf-8'), indent=1)
    rows_sql = []
    for r in out:
        dk = hashlib.pbkdf2_hmac('sha256', norm(r['code']).encode(), (ws + ':v2').encode(), it, 64)
        r['kid'] = dk[32:48].hex()
        iv = secrets.token_bytes(12)
        pt = json.dumps({'ar': r['ar'], 'tr': r['tr']}, ensure_ascii=False).encode()
        rows_sql.append(f"('{r['kid']}','{b64(iv)}','{b64(AESGCM(dk[:32]).encrypt(iv, pt, None))}')")
    sql = ('insert into public.welcome_codes (kid, iv, ct) values\n' + ',\n'.join(rows_sql) +
           '\non conflict (kid) do update set iv = excluded.iv, ct = excluded.ct;\n')
    os.makedirs(priv, exist_ok=True)
    json.dump(out, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(priv, 'welcome-seed.sql'), 'w', encoding='utf-8').write(sql)
    with open(os.path.join(priv, 'welcome-codes.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['#', 'الاسم', 'Türkçe', 'الرمز', 'الرابط العربي', 'Türkçe bağlantı'])
        for i, r in enumerate(out, 1): w.writerow([i, r['ar'], r['tr'], r['code'], f"https://tevhidim.com/?c={r['code']}", f"https://tevhidim.com/tr/?c={r['code']}"])
    print(len(out), 'codes')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
