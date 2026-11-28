# -*- coding: utf-8 -*-
"""Personal entry codes with a welcome by name.
Each line of NAMES.txt is one person: «الاسم بالعربية|Türkçe ad» (same name twice = two people, two codes).
The name is encrypted (AES-GCM, key = PBKDF2-SHA256 of the person's own code), so only the code reveals it;
the code's salted hash is added to src/gate.json so it opens the site.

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
    pubp = os.path.join(ROOT, 'assets', 'welcome.json')
    salt = json.load(open(pubp))['salt'] if os.path.exists(pubp) else secrets.token_hex(8)
    pub = {'salt': salt, 'iter': ITER, 'k': {}}
    for r in out:
        nc = norm(r['code'])
        kid = hashlib.sha256((salt + ':id:' + nc).encode()).hexdigest()[:20]
        key = hashlib.pbkdf2_hmac('sha256', nc.encode(), (salt + ':key').encode(), ITER, 32)
        iv = secrets.token_bytes(12)
        pt = json.dumps({'ar': r['ar'], 'tr': r['tr']}, ensure_ascii=False).encode()
        pub['k'][kid] = {'iv': b64(iv), 'ct': b64(AESGCM(key).encrypt(iv, pt, None))}
    json.dump(pub, open(pubp, 'w', encoding='utf-8'), separators=(',', ':'))
    gp = os.path.join(ROOT, 'gate.json'); g = json.load(open(gp, encoding='utf-8'))
    g['keys'] = {k: v for k, v in g['keys'].items() if not k.startswith('w')}
    for j, r in enumerate(out):
        g['keys'][f'w{j+1:03d}'] = hashlib.sha256(f"{g['salt']}:{norm(r['code'])}".encode()).hexdigest()
    json.dump(g, open(gp, 'w', encoding='utf-8'), indent=1)
    os.makedirs(priv, exist_ok=True)
    json.dump(out, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(priv, 'welcome-codes.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['#', 'الاسم', 'Türkçe', 'الرمز', 'الرابط العربي', 'Türkçe bağlantı'])
        for i, r in enumerate(out, 1): w.writerow([i, r['ar'], r['tr'], r['code'], f"https://tevhidim.com/?c={r['code']}", f"https://tevhidim.com/tr/?c={r['code']}"])
    print(len(out), 'codes')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
