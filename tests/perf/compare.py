#!/usr/bin/env python3
"""يقارن سرعة نسختين من الموقع وهما تتناوبان: مرة لهذه ومرة لتلك، في الدقيقة نفسها.

    python3 tests/perf/compare.py before=/tmp/scale-old/x1/site after=/tmp/scale/x1/site --runs 7 --out /tmp/x1.json

measure.py يقيس نسخة كاملة ثم الأخرى بعدها بدقائق، فإن انشغل الجهاز في أحد الوقتين ظهر فرق لا وجود له. الأحجام والطلبات لا
تتأثر بذلك، أما الثواني فتؤخذ من هنا. و«فرق» يُكتب فقط حين يزيد على تذبذب القياس نفسه، وإلا كُتب «متقارب».
الظروف هي ظروف measure.py: Chromium بمقاس هاتف، والمعالج أبطأ أربع مرات، وشبكة 4G بطيئة، ولا طلب واحد إلى خارج الجهاز.
"""
import argparse, json, os, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import Lab, NETS, PAGES, Server                                    # noqa: E402

STEPS = [('home→series', '.scard.live h3 a[href="la-ilaha.html"]'), ('series→lesson', 'a.pill[href="l1/index.html"]'), ('lesson→text', 'a[href="text.html"]'), ('text→quiz', '')]


def first(lab, srv, name):
    """أول زيارة: هاتف لم يفتح الموقع من قبل"""
    ctx = lab.context(srv); page, cdp = lab.page(ctx); i = srv.mark(); lab.open(page, srv, PAGES[name]); v = lab.vitals(page, cdp, srv, i); ctx.close()
    assert not v['errors'], v['errors'][:2]
    return dict(fcp=v['fcp'], lcp=v['lcp'], cls=v['cls'])

def walk(lab, srv):
    """من الضغط على الرابط إلى ظهور الصفحة التالية"""
    ctx = lab.context(srv); page, _ = lab.page(ctx); out = {}
    lab.open(page, srv, PAGES['home']); page.wait_for_function('navigator.serviceWorker.controller', timeout=60000); srv.idle(.6, 5)
    for name, sel in STEPS:
        t0 = page.evaluate('__perf.realNow()')
        page.evaluate('s => { if (s) document.querySelector(s).click(); else location.href = "quiz.html"; }', sel)
        page.wait_for_function('t => performance.timeOrigin > t - 5 && __perf.fcp > 0', arg=t0, timeout=60000, polling=30)
        out[name] = round(page.evaluate('performance.timeOrigin + __perf.fcp') - t0); srv.idle(.6, 6)
    ctx.close(); return out

def verdict(b, a):
    """فرق حقيقي فقط إن لم يتداخل نصفا القياسات الأوسطان"""
    q = lambda v: (sorted(v)[len(v) // 4], sorted(v)[-1 - len(v) // 4]); (b0, b1), (a0, a1) = q(b), q(a); mb, ma = statistics.median(b), statistics.median(a)
    if a1 < b0: return f'أسرع {mb - ma:.0f}'
    if a0 > b1: return f'أبطأ {ma - mb:.0f}'
    return 'متقارب'

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('sites', nargs=2, help='اسم=مجلد موقع مبني (الأول هو «قبل»)'); ap.add_argument('--runs', type=int, default=7); ap.add_argument('--net', choices=NETS, default='slow4g')
    ap.add_argument('--pages', default='home,text,quiz,map,cards,quizAll,tasks'); ap.add_argument('--no-walk', action='store_true'); ap.add_argument('--out')
    a = ap.parse_args(); sites = dict(s.split('=', 1) for s in a.sites); names = list(sites); raw = {n: {} for n in names}
    lab = Lab(sites[names[0]], a.net); srvs = {n: Server(d, NETS[a.net]).start() for n, d in sites.items()}      # متصفح واحد، ولكل نسخة خادمها
    def add(n, row, v): raw[n].setdefault(row, []).append(v)
    try:
        for k in range(a.runs):
            order = names if k % 2 == 0 else names[::-1]
            for p in a.pages.split(','):
                for n in order:
                    for m, v in first(lab, srvs[n], p).items(): add(n, f'{p} {m}', v)
            if not a.no_walk:
                for n in order:
                    for s, v in walk(lab, srvs[n]).items(): add(n, s, v)
            print(f'  دورة {k + 1} من {a.runs}', flush=True)
        assert not lab.leaks, lab.leaks[:3]
    finally:
        lab.close(); [srv.stop() for srv in srvs.values()]
    B, A = names; out = {}
    for row in raw[B]:
        b, c = raw[B][row], raw[A][row]
        out[row] = {B: statistics.median(b), A: statistics.median(c), 'ranges': [[min(b), max(b)], [min(c), max(c)]], 'verdict': '' if row.endswith('cls') else verdict(b, c)}
        print(f"  {row:14s} {out[row][B]:>8g} → {out[row][A]:<8g} {out[row]['verdict']}")
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as f: json.dump(dict(runs=a.runs, net=a.net, order='بالتناوب', rows=out, raw=raw), f, ensure_ascii=False, indent=1); f.write('\n')

if __name__ == '__main__': main()
