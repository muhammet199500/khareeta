#!/usr/bin/env python3
"""قياس صفحة الباحث الحديثي في متصفح حقيقي على موقع مبني (prepare_site.py)، بالخطوات نفسها قبل التغيير وبعده.
  python3 measure.py --site DIR --probe probe.json --out result.json [--lang ar] [--net slow4g|fast] [--cpu 4] [--site2 DIR2] [--port 8840] [--deadline 600]
الشبكة: خادم محلي يحاكي 4G بطيئًا (slow_server.py). المعالج: تُوقَف عمليات المتصفح وتُطلَق بالتناوب فتعمل ربع الوقت،
لأن تخنيق أدوات المتصفح (CDP) يشمل الخيط الرئيسي وحده ولا يشمل خيط Worker حيث الفهرس. ليس هاتفًا حقيقيًا."""
import argparse, json, os, platform, shutil, signal, statistics, sys, tempfile, threading, time
from playwright.sync_api import sync_playwright, Error as PWError
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slow_server import Server
CHROME = '/usr/bin/google-chrome'
NETS = {'slow4g': (1600, 150), 'fast': (0, 0)}
INIT = """try{localStorage.setItem('tvh_w','{"k":"test"}')}catch(e){}
(function(){var m=window.__m={},sel={day:'.hadday',card:'#hadOut .hadcard-r',failed:'#hadOut[data-state="data-load-failed"]'};
function look(){for(var k in sel)if(!(k in m)&&document.querySelector(sel[k]))m[k]=performance.now()}
new MutationObserver(look).observe(document,{childList:true,subtree:true,attributes:true,attributeFilter:['data-state']})})()"""
# ms: تمام صفحة النتائج، وfirst: ظهور أول نتيجة جديدة
QUERY = """async text => {const q=document.getElementById('hadQ'),out=document.getElementById('hadOut'),want=text.replace(/\\s+/g,' ').trim(),C='.hadcard-r,.hadempty';
 out.removeAttribute('data-q');out.removeAttribute('data-state');const t0=performance.now(),now=()=>Math.round((performance.now()-t0)*10)/10;let first=0;q.value=text;document.getElementById('hadForm').requestSubmit();
 return await new Promise(res=>{const end=l=>{if(!first&&l&&l.some(m=>[...m.addedNodes].some(n=>n.nodeType===1&&(n.matches(C)||n.querySelector(C)))))first=now();const s=out.getAttribute('data-state');
 if(out.getAttribute('data-q')===want||s==='data-load-failed'){o.disconnect();const ms=now();res({ms,first:first||ms,state:s,cards:out.querySelectorAll('.hadcard-r').length,count:(out.querySelector('.hadrh small')||{}).textContent||''})}};
 const o=new MutationObserver(end);o.observe(out,{attributes:true,childList:true,subtree:true});end()})}"""
VIEW = """async ([hash,sel]) => {const t0=performance.now();document.querySelectorAll('#hadVBrowse,#hadVRead').forEach(b=>{b.textContent='';b.removeAttribute('data-key')});location.hash=hash;
 return await new Promise(res=>{const chk=()=>{const e=document.querySelector(sel);if(e){o.disconnect();res(Math.round((performance.now()-t0)*10)/10)}};const o=new MutationObserver(chk);o.observe(document.body,{childList:true,subtree:true});chk()})}"""


class Slow(threading.Thread):
    """عمليات العرض في المتصفح (ومنها Worker وService Worker) تعمل 1/rate من الوقت"""
    def __init__(self, root_pid, rate, tick=.04): super().__init__(daemon=True); self.root, self.rate, self.tick, self.on, self.pids = root_pid, rate, tick, True, []
    def scan(self):
        kids = {}
        for p in os.listdir('/proc'):
            if p.isdigit():
                try:
                    s = open(f'/proc/{p}/stat').read(); kids.setdefault(int(s.rsplit(')', 1)[1].split()[1]), []).append(int(p))
                except OSError: pass
        out, todo = [], [self.root]
        while todo:
            for k in kids.get(todo.pop(), []):
                todo.append(k)
                try:
                    if b'--type=renderer' in open(f'/proc/{k}/cmdline', 'rb').read(): out.append(k)
                except OSError: pass
        return out
    def sig(self, s):
        for p in self.pids:
            try: os.kill(p, s)
            except OSError: pass
    def run(self):
        last = 0
        while self.on:
            if time.time() - last > .4: self.pids = self.scan(); last = time.time()
            self.sig(signal.SIGSTOP); time.sleep(self.tick * (1 - 1 / self.rate)); self.sig(signal.SIGCONT); time.sleep(self.tick / self.rate)
    def stop(self): self.on = False; self.join(); self.sig(signal.SIGCONT)


def memory(pg, pids):
    o = {}
    try: o['page_heap_mb'] = round(pg.evaluate("(window.gc&&gc(),performance.memory.usedJSHeapSize)") / 1e6, 1)
    except PWError: pass
    # ذاكرة خيط Worker: لا تظهر في الصفحة، فتُسأل عنها جلسة منفصلة مرتبطة به
    cdp = pg.context.new_cdp_session(pg); got = {}
    cdp.on('Target.receivedMessageFromTarget', lambda e: got.update({json.loads(e['message']).get('id'): json.loads(e['message'])}))
    cdp.on('Target.attachedToTarget', lambda e: got.setdefault('sessions', []).append((e['targetInfo']['type'], e['sessionId'])))
    cdp.send('Target.setAutoAttach', {'autoAttach': True, 'waitForDebuggerOnStart': False, 'flatten': False}); pg.wait_for_timeout(300)
    for kind, sid in got.get('sessions', []):
        if kind != 'worker': continue
        for i, m in ((1, 'HeapProfiler.collectGarbage'), (2, 'Runtime.getHeapUsage')):
            cdp.send('Target.sendMessageToTarget', {'sessionId': sid, 'message': json.dumps({'id': i, 'method': m})}); end = time.time() + 60
            while i not in got and time.time() < end: pg.wait_for_timeout(50)
        if 'result' in got.get(2, {}): o['worker_heap_mb'] = round(got[2]['result']['usedSize'] / 1e6, 1)
    cdp.detach()
    rss, peak = 0, 0
    for p in pids:
        try:
            st = dict(l.split(':', 1) for l in open(f'/proc/{p}/status').read().splitlines() if ':' in l); rss += int(st['RssAnon'].split()[0]); peak = max(peak, int(st['VmHWM'].split()[0]))
        except (OSError, KeyError): pass
    o.update(renderer_private_mb=round(rss / 1024), renderer_peak_mb=round(peak / 1024)); return o


def main():
    ap = argparse.ArgumentParser()
    for k in ('site', 'probe', 'out'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--site2'); ap.add_argument('--lang', default='ar'); ap.add_argument('--net', default='slow4g'); ap.add_argument('--cpu', type=float, default=4); ap.add_argument('--port', type=int, default=8840)
    ap.add_argument('--deadline', type=int, default=600); ap.add_argument('--label', default=''); ap.add_argument('--steps', default='cold_query,visit,update'); ap.add_argument('--tmp', default=None)
    A = ap.parse_args(); probe = json.load(open(A.probe, encoding='utf-8'))[A.lang]; D = A.deadline * 1000
    tmp = tempfile.mkdtemp(prefix='measure-', dir=A.tmp or os.path.dirname(os.path.abspath(A.out))); srv = Server(A.site, A.port, *NETS[A.net], cache_dir=os.path.join(tmp, 'gz'))
    for dp, _, fs in os.walk(os.path.join(A.site, 'hadith')): [srv.file(os.path.join(dp, f)) for f in fs]   # الضغط مسبقًا فلا يدخل في القياس
    page_url = srv.url + ('tr/' if A.lang == 'tr' else '') + 'hadith.html'
    R = {'label': A.label, 'lang': A.lang, 'net': A.net, 'cpu_slowdown': A.cpu, 'when': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'machine': f'{platform.machine()} {os.cpu_count()} cores', 'limits': 'محاكاة على حاسوب، لا هاتف حقيقي', 'steps': {}}
    S = R['steps']
    def save(): json.dump(R, open(A.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with sync_playwright() as p:
        def browser(name):
            c = p.chromium.launch_persistent_context(os.path.join(tmp, name), **({'executable_path': CHROME} if os.path.exists(CHROME) else {}), viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True,
                args=['--no-sandbox', '--enable-precise-memory-info', '--js-flags=--expose-gc', '--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',   # لا طلب يخرج من الجهاز (إحصاء الزيارات في الصفحات)
                       '--disable-background-networking', '--disable-component-update'])
            c.add_init_script(INIT); c.set_default_timeout(D)
            pid = int(os.readlink(os.path.join(tmp, name, 'SingletonLock')).rsplit('-', 1)[1])
            slow = Slow(pid, A.cpu) if A.cpu > 1 else None
            if slow: slow.start()
            return c, slow, pid
        def step(name, fn):
            n = len(srv.log); t = time.time()
            try: r = fn() or {}
            except PWError as e: r = {'error': str(e).splitlines()[0][:200], 'after_s': round(time.time() - t, 1)}
            except Exception as e: r = {'error': type(e).__name__ + ': ' + str(e)[:200], 'after_s': round(time.time() - t, 1)}
            r.update(srv.since(n)); S[name] = r; print(name, json.dumps(r, ensure_ascii=False)[:300], flush=True); save(); return r
        def opened(pg, key, url):
            crash = []; pg.on('crash', lambda *_: crash.append(1)); pg.goto(url, wait_until='commit'); end = time.time() + A.deadline
            while time.time() < end:
                if crash: return {'error': 'انهارت الصفحة (نفدت الذاكرة)', 'after_s': round(A.deadline - (end - time.time()), 1)}
                try: m = pg.evaluate('window.__m')
                except PWError: time.sleep(.2); continue
                if m and key in m: return {'ms': round(m[key])}
                if m and 'failed' in m: return {'error': 'ظهرت رسالة «تعذّر تحميل بيانات الباحث»', 'ms': round(m['failed'])}
                time.sleep(.1)
            return {'error': f'لم يظهر شيء خلال {A.deadline} ث'}

        if 'cold_query' in A.steps:
            from urllib.parse import quote
            c, slow, pid = browser('cold'); pg = c.new_page()
            step('cold_query', lambda: opened(pg, 'card', page_url + '?q=' + quote(probe['first'])))
            if slow: slow.stop()
            c.close()
        if 'visit' in A.steps:
            c, slow, pid = browser('main'); pg = c.new_page(); start = len(srv.log)
            ok = 'error' not in step('first_visit', lambda: opened(pg, 'day', page_url))
            if ok:
                step('first_search', lambda: pg.evaluate(QUERY, probe['first']))
                def many():
                    ms, fs, rq, kb, states = [], [], [], [], {}
                    for t in probe['queries']:
                        n = len(srv.log); r = pg.evaluate(QUERY, t); x = srv.since(n); ms.append(r['ms']); fs.append(r['first']); rq.append(x['data_requests']); kb.append(x['data_kb']); states[r['state']] = states.get(r['state'], 0) + 1
                    q = lambda a, f: sorted(a)[min(len(a) - 1, int(len(a) * f))]
                    return {'n': len(ms), 'p50_ms': q(ms, .5), 'p95_ms': q(ms, .95), 'max_ms': max(ms), 'first_p50_ms': q(fs, .5), 'first_p95_ms': q(fs, .95), 'requests_p50': q(rq, .5), 'requests_p95': q(rq, .95), 'states': states, 'all_ms': ms, 'all_requests': rq}
                step('searches', many)
                step('browse', lambda: {'ms': pg.evaluate(VIEW, ['#browse', '#hadVBrowse .hadcats .hadcat'])})
                for i, cid in enumerate(probe['leafs'][:3]): step(f'category_{i + 1}', lambda: {'ms': pg.evaluate(VIEW, [f'#browse/c{cid}', '#hadVBrowse .hadrow'])})
                step('category_root_all', lambda: {'ms': pg.evaluate(VIEW, [f'#browse/c{probe["root"]}/all', '#hadVBrowse .hadrow'])})
                step('browse_all', lambda: {'ms': pg.evaluate(VIEW, ['#browse/all', '#hadVBrowse .hadrow'])})
                for i, hid in enumerate(probe['ids']): step(f'read_{i + 1}', lambda: {'ms': pg.evaluate(VIEW, [f'#h/{hid}/all', f'.hadread[data-id="{hid}"]'])})
                if slow: slow.stop()
                step('memory', lambda: memory(pg, slow.scan() if slow else Slow(pid, 1).scan()))
                def finish(): return {'quiet': srv.quiet(26, A.deadline)}   # الحفظ في الخلفية يبدأ بعد هدوء طلبات القارئ (حتى 20 ث)
                step('background', finish)
                S['total_until_complete'] = srv.since(start); save()
                pg.close(); slow = Slow(pid, A.cpu) if A.cpu > 1 else None
                if slow: slow.start()
                pg = c.new_page(); step('return_visit', lambda: opened(pg, 'day', page_url)); step('return_search', lambda: pg.evaluate(QUERY, probe['first'])); step('return_searches', many); pg.close(); srv.quiet(3, 60)
                if A.site2 and 'update' in A.steps:
                    srv.root = os.path.abspath(A.site2); [srv.file(os.path.join(dp, f)) for dp, _, fs in os.walk(os.path.join(A.site2, 'hadith')) for f in fs]; start = len(srv.log)
                    pg = c.new_page(); step('update_visit', lambda: opened(pg, 'day', page_url)); step('update_search', lambda: pg.evaluate(QUERY, probe['first'])); step('update_background', finish)
                    S['update_total'] = srv.since(start); save()
            else:
                try: S['memory'] = memory(pg, (slow or Slow(pid, 1)).scan())
                except Exception as e: S['memory'] = {'error': str(e)[:100]}
            if slow: slow.stop()
            c.close()
    srv.close(); shutil.rmtree(tmp, ignore_errors=True); save(); print('→', A.out)


if __name__ == '__main__': main()
