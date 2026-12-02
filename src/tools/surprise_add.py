#!/usr/bin/env python3
"""رسائل لمرة واحدة لأصحاب رموز دخلوا سابقًا (تظهر لهم عند فتح الموقع ثم لا تتكرر).

الاستعمال:
    python3 src/tools/surprise_add.py PEOPLE.json MESSAGE.json OUT_DIR [MEDIA_DIR]

PEOPLE.json : [{"ar":"الاسم","tr":"Ad","code":"12345678"}, ...]   (خاص، خارج المستودع)
MESSAGE.json: {"ar":["سطر","سطر","سطر"], "tr":[...], "img":"x.jpg", "aud":{"ar":"x.mp3","tr":"y.mp3"}}
              النص يحمل {n} فيضع المتصفح اسم صاحبه. img/aud اختياريان، وللشخص أن يملك aud/img خاصة به في PEOPLE.
            "first": true في PEOPLE لمن لم يدخل برمزه بعد: يُستبدل ترحيبه الأول نفسه بالرسالة (update ... where used_at is null)،
              لأنه لا معرّف في متصفحه بعد، ولا يُدرج له سطر في surprises (حتى لا تتكرر له الرسالة).
MEDIA_DIR   : مجلد فيه ملفات img/aud المذكورة؛ تُنسخ إلى src/media/s/ بأسماء عشوائية (ملفات غير مشفّرة، يسمعها من يعرف رابطها).
OUT_DIR     : مجلد خاص يُكتب فيه surprise-seed.sql (إدراج فقط). لا يُكتب أي رمز في المستودع.
"""
import sys, os, json, hashlib, secrets, shutil, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def q(s): return "'" + s.replace("'", "''") + "'"
def main(people_p, msg_p, out, media=None):
    g = json.load(open(os.path.join(ROOT, 'gate.json'), encoding='utf-8'))
    people = json.load(open(people_p, encoding='utf-8')); msg = json.load(open(msg_p, encoding='utf-8'))
    sdir = os.path.join(ROOT, 'media', 's'); os.makedirs(sdir, exist_ok=True)
    cache, rows, firsts = {}, [], []
    def pub(name):
        if not name: return None
        if name not in cache:
            src = os.path.join(media or '.', name)
            if not os.path.exists(src): sys.exit(f'مفقود: {src}')
            cache[name] = secrets.token_hex(8) + os.path.splitext(name)[1].lower()
            shutil.copyfile(src, os.path.join(sdir, cache[name]))
        return cache[name]
    for p in people:
        code = ''.join(c for c in p['code'] if c.isdigit())
        if len(code) != 8: sys.exit('رمز غير صالح لـ ' + p.get('ar', '?'))
        dk = hashlib.pbkdf2_hmac('sha256', code.encode(), (g['wsalt'] + ':v2').encode(), g['iter'], 64)
        kid = dk[32:48].hex()
        if p.get('first'):
            nm = p['ar']; ar_l = [x.replace('{n}', nm) for x in msg['ar']]
            pt = {'ar': p['ar'], 'tr': p.get('tr') or p['ar'], 'm': {'ar': ar_l}}
            if msg.get('tr'): pt['m']['tr'] = [x.replace('{n}', p.get('tr') or nm) for x in msg['tr']]
            if p.get('g'): pt['g'] = 'f'
            iv = secrets.token_bytes(12); ct = AESGCM(dk[:32]).encrypt(iv, json.dumps(pt, ensure_ascii=False).encode(), None)
            firsts.append("update public.welcome_codes set iv=%s, ct=%s where kid=%s and used_at is null;" % (q(base64.b64encode(iv).decode()), q(base64.b64encode(ct).decode()), q(kid)))
            continue
        m = {**msg, **{k: p[k] for k in ('ar_lines', 'tr_lines', 'img', 'aud') if k in p}}
        ar = m.get('ar_lines', msg['ar']); tr = m.get('tr_lines', msg.get('tr'))
        aud = {l: pub(f) for l, f in (m.get('aud') or {}).items() if f}
        rows.append("(%s,%s,%s,%s,%s,%s)" % (q('s' + secrets.token_hex(6)), q(kid), q(json.dumps(ar, ensure_ascii=False)) + '::jsonb',
                    (q(json.dumps(tr, ensure_ascii=False)) + '::jsonb') if tr else 'null',
                    q(pub(m.get('img'))) if m.get('img') else 'null', (q(json.dumps(aud)) + '::jsonb') if aud else 'null'))
    os.makedirs(out, exist_ok=True)
    sql = ('insert into public.surprises (id, kid, ar, tr, img, aud) values\n' + ',\n'.join(rows) + ';\n') if rows else ''
    open(os.path.join(out, 'surprise-seed.sql'), 'w', encoding='utf-8').write(sql + '\n'.join(firsts) + ('\n' if firsts else ''))
    print(len(rows), 'رسائل لمن دخل،', len(firsts), 'ترحيبًا أول؛ لم يُكتب رمز في المستودع')
if __name__ == '__main__':
    if len(sys.argv) not in (4, 5): sys.exit(__doc__)
    main(*sys.argv[1:])
