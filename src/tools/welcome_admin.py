# -*- coding: utf-8 -*-
"""Manage personal welcome codes (v3) through the server's admin function. Nothing secret is printed.

Setup (once, on the owner's computer — never inside the repository):
  WELCOME_ADMIN_URL         = full address of the welcome-admin function
  WELCOME_ADMIN_TOKEN_FILE  = path of a private file that holds the admin token (one line)

Commands:
  issue PEOPLE.csv PRIVATE_DIR     issue a code per row; codes are written ONLY to PRIVATE_DIR/codes-<time>.csv
                                   columns: name_ar,name_tr,gender(m/f),msg_ar,msg_tr,audio_ar,audio_tr,photo
                                   (audio files: .mp3, photo: .jpg; empty cells are fine)
  revoke ID                        shut a person out at once (all devices)
  devices ID                       list that person's devices (dates only)
  reset-devices ID                 sign out all devices (the person enters the code again)
  rotate-admin NEW_TOKEN_FILE      make a new admin token, write it to NEW_TOKEN_FILE (the old one stops working)
  pause | resume                   stop / restart all new entries (emergency switch)
"""
import base64, csv, io, json, os, stat, sys, time, urllib.request

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def die(msg):
    sys.exit('error: ' + msg)


def private_path(p):
    p = os.path.abspath(p)
    if p == REPO or p.startswith(REPO + os.sep):
        die('private files must stay outside the repository folder')
    return p


def call(body):
    url = os.environ.get('WELCOME_ADMIN_URL') or die('set WELCOME_ADMIN_URL')
    tf = os.environ.get('WELCOME_ADMIN_TOKEN_FILE') or die('set WELCOME_ADMIN_TOKEN_FILE')
    token = open(private_path(tf), encoding='utf-8').read().strip()
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST',
                                 headers={'Content-Type': 'application/json', 'X-Admin-Token': token})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {'ok': False, 'status': e.code}


def write_private(path, text):
    path = private_path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, stat.S_IRUSR | stat.S_IWUSR)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(text)
    return path


def b64file(p):
    return base64.b64encode(open(p, 'rb').read()).decode() if p else None


def issue(people_csv, outdir):
    outdir = private_path(outdir)
    rows = list(csv.DictReader(open(people_csv, encoding='utf-8')))
    buf = io.StringIO(); w = csv.writer(buf); w.writerow(['name_ar', 'name_tr', 'id', 'code'])
    for r in rows:
        body = {'action': 'issue', 'name_ar': r['name_ar'], 'name_tr': r['name_tr'], 'gender': r.get('gender') or 'm',
                'msg_ar': r.get('msg_ar') or None, 'msg_tr': r.get('msg_tr') or None}
        for k, col in (('ar', 'audio_ar'), ('tr', 'audio_tr'), ('photo', 'photo')):
            if r.get(col):
                body[k] = b64file(r[col])
        res = call(body)
        if not res.get('ok'):
            print('FAILED:', r['name_ar'], res)
            continue
        w.writerow([r['name_ar'], r['name_tr'], res['id'], res['code']])
        print('issued:', r['name_ar'])
    path = write_private(os.path.join(outdir, time.strftime('codes-%Y%m%d-%H%M%S.csv')), buf.getvalue())
    print('codes saved (private):', path, '— back this file up somewhere safe.')


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == 'issue' and len(a) == 3:
        issue(a[1], a[2])
    elif cmd in ('revoke', 'devices', 'reset-devices') and len(a) == 2:
        print(json.dumps(call({'action': cmd.replace('-', '_'), 'id': a[1]}), ensure_ascii=False, indent=1))
    elif cmd == 'rotate-admin' and len(a) == 2:
        res = call({'action': 'rotate_admin'})
        if not res.get('ok'):
            die(str(res))
        print('new admin token saved (private):', write_private(a[1], res['token'] + '\n'))
        print('now point WELCOME_ADMIN_TOKEN_FILE to it and delete the old file.')
    elif cmd in ('pause', 'resume'):
        print(json.dumps(call({'action': cmd})))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
