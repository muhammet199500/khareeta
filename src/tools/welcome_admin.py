# -*- coding: utf-8 -*-
"""Manage personal welcome codes (v3) through the server's admin function. Nothing secret is printed.

Setup (once, on the owner's computer — never inside the repository):
  WELCOME_ADMIN_URL         = full address of the welcome-admin function
  WELCOME_ADMIN_TOKEN_FILE  = path of a private file that holds the admin token (one line)

Commands:
  init-admin NEW_TOKEN_FILE        first setup or lost admin token: make a token locally, save it to NEW_TOKEN_FILE,
                                   and print the one SQL line to run in the Supabase SQL editor (it holds only a hash)
  issue PEOPLE.csv PRIVATE_DIR     issue a code per row; each code is written AT ONCE to PRIVATE_DIR/codes-<time>.csv
                                   columns: name_ar,name_tr,gender(m/f),msg_ar,msg_tr,audio_ar,audio_tr,photo
                                   (audio files: .mp3, photo: .jpg; empty cells are fine)
  list                             everyone: id, names, date, revoked, active devices (no codes)
  status                           paused?, counts, failures in the last 15 minutes, alerts of the last 7 days
  revoke ID                        shut a person out at once (all devices)
  delete ID                        remove a person completely, with their audio and photo files
  devices ID                       list that person's devices (dates only)
  reset-devices ID                 sign out all devices (the person enters the code again)
  rotate-admin NEW_TOKEN_FILE      make a new admin token, write it to NEW_TOKEN_FILE (the old one stops working)
  pause | resume                   stop / restart all new entries (emergency switch)
"""
import base64, csv, hashlib, json, os, secrets, socket, stat, sys, time, urllib.error, urllib.request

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
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, ValueError) as e:
        return {'ok': False, 'network': type(e).__name__}


def new_private_file(path):
    """Check and create the private file BEFORE anything changes on the server (refuses an existing file)."""
    path = private_path(path)
    if not os.path.isdir(os.path.dirname(path)):
        die('folder does not exist: ' + os.path.dirname(path))
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, stat.S_IRUSR | stat.S_IWUSR)
    except FileExistsError:
        die('file already exists (choose a new name): ' + path)
    return path, os.fdopen(fd, 'w', encoding='utf-8')


def write_now(f, text):
    f.write(text); f.flush(); os.fsync(f.fileno())


def b64file(p):
    return base64.b64encode(open(p, 'rb').read()).decode() if p else None


COLUMNS = ['name_ar', 'name_tr', 'gender', 'msg_ar', 'msg_tr', 'audio_ar', 'audio_tr', 'photo']
FILES = {'audio_ar': ('.mp3',), 'audio_tr': ('.mp3',), 'photo': ('.jpg', '.jpeg')}
FILE_MAX = 2_000_000


def read_people(people_csv):
    """Read and check the whole sheet BEFORE anything is issued. Accepts Excel's 'CSV UTF-8' (with BOM) and ; or , ."""
    text = open(people_csv, encoding='utf-8-sig').read()
    first = text.splitlines()[0] if text else ''
    delim = ';' if first.count(';') > first.count(',') else ','
    rd = csv.DictReader(text.splitlines(), delimiter=delim)
    cols = [c.strip() for c in (rd.fieldnames or [])]
    if 'name_ar' not in cols or 'name_tr' not in cols or set(cols) - set(COLUMNS):
        die('the first line of the sheet must be exactly these column names: ' + ','.join(COLUMNS))
    rows, problems = [], []
    for i, raw in enumerate(rd, start=2):
        r = {(k or '').strip(): (v or '').strip() for k, v in raw.items()}
        if not r.get('name_ar') or not r.get('name_tr'):
            problems.append(f'line {i}: name_ar and name_tr are required')
        if (r.get('gender') or 'm') not in ('m', 'f'):
            problems.append(f'line {i}: gender must be m or f')
        for col, exts in FILES.items():
            fp = r.get(col)
            if fp:
                if not os.path.isfile(fp):
                    problems.append(f'line {i}: file not found: {fp}')
                elif not fp.lower().endswith(exts):
                    problems.append(f'line {i}: {col} must be ' + ' or '.join(exts))
                elif os.path.getsize(fp) > FILE_MAX:
                    problems.append(f'line {i}: {col} is larger than 2 MB')
        rows.append(r)
    if problems:
        die('nothing was issued. Fix the sheet first:\n  ' + '\n  '.join(problems))
    return rows


def issue(people_csv, outdir):
    outdir = private_path(outdir)
    if not os.path.isdir(outdir):
        die('private folder does not exist: ' + outdir)
    rows = read_people(people_csv)
    path, f = new_private_file(os.path.join(outdir, time.strftime('codes-%Y%m%d-%H%M%S.csv')))
    w = csv.writer(f)
    w.writerow(['name_ar', 'name_tr', 'id', 'code']); f.flush()
    with f:
        for r in rows:
            body = {'action': 'issue', 'name_ar': r['name_ar'], 'name_tr': r['name_tr'], 'gender': r.get('gender') or 'm',
                    'msg_ar': r.get('msg_ar') or None, 'msg_tr': r.get('msg_tr') or None}
            for k, col in (('ar', 'audio_ar'), ('tr', 'audio_tr'), ('photo', 'photo')):
                if r.get(col):
                    body[k] = b64file(r[col])
            res = call(body)
            if res.get('network'):
                print('STOPPED (network problem) at:', r['name_ar'], '— codes issued so far are saved in', path)
                print('The person at which it stopped may or may not have been issued: check with "list" before retrying.')
                return
            if not res.get('ok'):
                print('FAILED:', r['name_ar'], res)
                continue
            w.writerow([r['name_ar'], r['name_tr'], res['id'], res['code']]); f.flush(); os.fsync(f.fileno())
            print('issued:', r['name_ar'])
    print('codes saved (private):', path, '— back this file up somewhere safe.')


def init_admin(token_file):
    path, f = new_private_file(token_file)
    token = secrets.token_hex(32)
    with f:
        write_now(f, token + '\n')
    h = hashlib.sha256(token.encode()).hexdigest()
    print('admin token saved (private):', path)
    print('Run this ONE line in the Supabase SQL editor of the project (it contains only a hash, not the token):')
    print(f"select public.welcome_admin_set_token('{h}');")


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == 'issue' and len(a) == 3:
        issue(a[1], a[2])
    elif cmd == 'init-admin' and len(a) == 2:
        init_admin(a[1])
    elif cmd in ('list', 'status') and len(a) == 1:
        print(json.dumps(call({'action': cmd}), ensure_ascii=False, indent=1))
    elif cmd in ('revoke', 'delete', 'devices', 'reset-devices') and len(a) == 2:
        res = call({'action': cmd.replace('-', '_'), 'id': a[1]})
        if res.get('found') is False or res.get('status') == 404:
            die('no person with this id — check it with "list"')
        if res.get('files_left'):
            print('WARNING: the person was removed but these files could not be deleted; send this list to the helper:')
        print(json.dumps(res, ensure_ascii=False, indent=1))
    elif cmd == 'rotate-admin' and len(a) == 2:
        path, f = new_private_file(a[1])          # checked and created BEFORE the server changes anything
        with f:
            res = call({'action': 'rotate_admin'})
            if res.get('network'):
                f.close(); os.remove(path)
                die('network problem: it is UNKNOWN whether the server changed the admin token. Run "status": '
                    'if it answers 401, the old token no longer works — then use init-admin with a new file.')
            if not res.get('ok'):
                f.close(); os.remove(path)
                die(str(res) + ' — the server refused; nothing changed')
            write_now(f, res['token'] + '\n')
        print('new admin token saved (private):', path)
        print('now point WELCOME_ADMIN_TOKEN_FILE to it and delete the old file.')
    elif cmd in ('pause', 'resume'):
        print(json.dumps(call({'action': cmd})))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
