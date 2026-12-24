#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""رحلة الطالب كلها في متصفح حقيقي: يبني الموقع، ويشغّل كل مجموعات الاختبار (group_*.py) متوازية، ثم يلخّص.
  python3 tests/e2e/run.py [--lang ar|tr] [--only quiz,cards] [--site مجلد] [--jobs 3] [--out نتائج.json]
يخرج برمز 1 إن أخفق اختبار. وما أخفق يُعاد مرة واحدة: فإن نجح قيل «غير مستقر» ولم يُخفَ، وإن أخفق ثانية فهو خلل.
كل شيء على هذا الجهاز: لا يصل المتصفح إلى الإنترنت، والبيانات مصنوعة. يحتاج: playwright، وmarkdown وsegno للبناء، وnode لخدمة التذكير."""
import argparse, concurrent.futures as cf, glob, json, os, queue, re, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from sites import build
GROUPS = sorted(re.sub(r'^group_|\.py$', '', os.path.basename(f)) for f in glob.glob(os.path.join(HERE, 'group_*.py')))
FIRST = ('upgrade', 'offline', 'pages', 'a11y', 'quiz', 'maps', 'media')   # الأطول أولًا، فلا يُنتظر آخرها وحده
LIMIT = 600   # ثانية: مجموعة لا تنتهي تُوقَف وتُحسب إخفاقًا

p = argparse.ArgumentParser(description='كل اختبارات الموقع في المتصفح')
p.add_argument('--lang', choices=('ar', 'tr'), help='لغة واحدة (وإلا فاللغتان)')
p.add_argument('--only', default='', help='مجموعات بأسمائها، بينها فاصلة: ' + ' '.join(GROUPS))
p.add_argument('--site', default='', help='مجلد موقع مولَّد (وإلا بُني من المصدر في مجلد مؤقت)')
p.add_argument('--jobs', type=int, default=3, help='كم مجموعة معًا')
p.add_argument('--port', type=int, default=0, help='أول منفذ للخوادم المحلية (وإلا فأي منفذ خالٍ)')
p.add_argument('--out', default='', help='ملف JSON للنتائج، وبجانبه الملخص نصًّا')
A = p.parse_args()
only = [x for x in A.only.replace(' ', ',').split(',') if x]
if bad := set(only) - set(GROUPS): p.error(f"لا مجموعة بهذا الاسم: {', '.join(bad)}. الموجود: {' '.join(GROUPS)}")
ports, talk = queue.Queue(), threading.Lock()
for k in range(A.jobs): ports.put(A.port + k if A.port else 0)


def group(name, lang, site, tmp, k=''):
    """مجموعة بلغة واحدة في عملية مستقلة. ترجع نتائج اختباراتها، أو اختبارًا مخفقًا واحدًا إن انهارت أو لم تنته أو لم يكن فيها اختبار."""
    port, t0, out = ports.get(), time.time(), os.path.join(tmp, f'{name}-{lang}-{k}.json')
    cmd = [sys.executable, os.path.join(HERE, f'group_{name}.py'), '--site', site, '--lang', lang, '--port', str(port), '--out', out] + (['-k', k] if k else [])
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=LIMIT); said = r.stdout
    except subprocess.TimeoutExpired: said = f'لم تنته في {LIMIT} ثانية'
    finally: ports.put(port)
    r = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else None
    if r and r['cases']: return r
    why = 'لا اختبار فيها بهذه اللغة' if r else 'انهارت: ' + said.strip()[-600:]
    return {'group': name, 'lang': lang, 'seconds': round(time.time() - t0, 1), 'cases': [{'name': 'المجموعة كلها', 'id': '', 'lang': lang, 'status': 'fail', 'at': '', 'error': why, 'seconds': 0}]}


def one(job, site, tmp):
    """المجموعة، ثم كل ما أخفق فيها مرة ثانية وحده."""
    r = group(*job, site, tmp)
    for c in r['cases']:
        if c['status'] != 'fail': continue
        second = group(*job, site, tmp, c['id'])['cases']; again = [x for x in second if x['id'] == c['id']]
        if not c['id'] and not again: c['status'] = 'unstable'; r['cases'] += second   # انهارت المجموعة ثم عملت: تُحسب نتائجها، ويبقى الانهيار مذكورًا
        elif again and again[0]['status'] == 'ok': c['status'] = 'unstable'
        elif again: c['again'] = again[0].get('error', '')[:600]
    n = {s: sum(c['status'] == s for c in r['cases']) for s in ('fail', 'unstable', 'known', 'fixed', 'skip')}
    with talk: print(f"  {'✗' if n['fail'] else '~' if n['unstable'] else '✓'} {r['group']} {r['lang']}: {len(r['cases'])} اختبارًا" + ''.join(f'، {NAMES[s]} {v}' for s, v in n.items() if v) + f" · {r['seconds']} ث", flush=True)
    return r


NAMES = {'fail': 'أخفق', 'unstable': 'غير مستقر', 'known': 'عيب معروف', 'fixed': 'أُصلح ولم تُحذف علامته', 'skip': 'تُخطّي'}
TITLES = {'fail': 'ما أخفق (مرتين)', 'unstable': 'غير مستقر: أخفق ثم نجح في الإعادة، فلا يُهمل', 'known': 'عيوب معروفة تنتظر قرارًا', 'fixed': 'أُصلح: تُحذف علامة known من الاختبار', 'skip': 'لم يُشغَّل'}


def summary(runs, seconds):
    cases = [(r['group'], c) for r in runs for c in r['cases']]
    out = [f"{len(cases)} اختبارًا في {len({r['group'] for r in runs})} مجموعة، في {seconds // 60:.0f} د و{seconds % 60:.0f} ث: نجح {sum(c['status'] == 'ok' for _, c in cases)}" + ''.join(f"، {NAMES[s]} {n}" for s in NAMES if (n := sum(c['status'] == s for _, c in cases)))]
    for s, title in TITLES.items():
        rows = [(g, c) for g, c in cases if c['status'] == s]
        if rows: out.append(f'\n{title}:')
        for g, c in rows:
            out.append(f"  {g} · {c['name']} [{c['lang'] or 'اللغتان'}]" + (f": {c['known']}" if s in ('known', 'fixed') else f": {c.get('error', '')[:200]}" if s == 'skip' else ''))
            if s in ('fail', 'unstable'): out.append(f"      {c.get('at', '')} {c.get('error', '')[:1200]}" + (f"\n      وفي الإعادة: {c['again']}" if c.get('again') and c['again'][:80] != c.get('error', '')[:80] else ''))
    return '\n'.join(out)


def main():
    t0, langs = time.time(), [A.lang] if A.lang else ['ar', 'tr']
    names = [g for g in FIRST if g in GROUPS] + [g for g in GROUPS if g not in FIRST]
    jobs = [(g, l) for g in names if not only or g in only for l in langs]
    with tempfile.TemporaryDirectory(prefix='e2e-') as tmp:
        site = os.path.abspath(A.site) if A.site else build(os.path.join(tmp, 'site'))
        if not os.path.exists(os.path.join(site, 'sw.js')): sys.exit(f'لا موقع في {site}')
        print(f"{len(jobs)} مجموعة ({' و'.join(langs)})، {A.jobs} معًا:", flush=True)
        with cf.ThreadPoolExecutor(A.jobs) as pool: runs = list(pool.map(lambda j: one(j, site, tmp), jobs))
    text = summary(runs, time.time() - t0); print('\n' + text)
    if os.environ.get('GITHUB_ACTIONS'):               # التشغيل يبقى أخضر، فيُقال في أول صفحته ما أخفق مرة ونجح في الإعادة
        for r in runs:
            for c in r['cases']:
                if c['status'] == 'unstable': print(f"::warning title=اختبار غير مستقر::{r['group']} · {c['name']} [{c['lang'] or 'اللغتان'}]: {c.get('error', '').splitlines()[0][:200] if c.get('error') else ''}")
    if A.out:
        json.dump({'seconds': round(time.time() - t0, 1), 'browser': next((r['browser'] for r in runs if r.get('browser')), ''), 'groups': runs}, open(A.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(os.path.splitext(A.out)[0] + '.txt', 'w', encoding='utf-8').write(text + '\n')
    return 1 if not runs or any(c['status'] == 'fail' for r in runs for c in r['cases']) else 0


if __name__ == '__main__': sys.exit(main())
