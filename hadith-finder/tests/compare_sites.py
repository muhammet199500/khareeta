#!/usr/bin/env python3
"""يقارن ما يراه القارئ في الباحث الحديثي بين نسختين مبنيتين من الموقع بالبيانات نفسها (قبل تغيير وبعده):
  python3 hadith-finder/tests/compare_sites.py SITE_BEFORE SITE_AFTER [--langs ar,tr] [--queries 150] [--port 8841]
يفعل الأفعال نفسها في النسختين (بحث، عرض المزيد، فتح الأقسام، الأبواب، القراءة والتالي والرجوع، الترجمة، النسخ، المفضلة،
حجم الخط، تغيير لغة الموقع، الأيام)،
ويقارن بعد كل فعل محتوى الصفحة كاملًا حرفًا حرفًا، والعنوان، وموضع التمرير، وموضع التركيز. يخرج برمز 1 إن وجد فرقًا.
وتُبنى النسختان بـ hadith-finder/bench/scale/prepare_site.py (والسابقة بـ --ref)."""
import argparse, json, os, random, re, shutil, sys, tempfile, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'bench', 'scale'))
from slow_server import Server
CHROME = '/usr/bin/google-chrome'
ap = argparse.ArgumentParser(); ap.add_argument('before'); ap.add_argument('after'); ap.add_argument('--langs', default='ar,tr'); ap.add_argument('--queries', type=int, default=150); ap.add_argument('--port', type=int, default=8841)
A = ap.parse_args()
INIT = """try{localStorage.setItem('tvh_w','{"k":"test"}')}catch(e){}
addEventListener('DOMContentLoaded',()=>{document.documentElement.style.scrollBehavior='auto'});   // التمرير الناعم يجعل موضع اللقطة مصادفة
window.__copied=[];try{Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__copied.push(t);return Promise.resolve()}}})}catch(e){}"""
# ما يراه القارئ، بعد أن يستقرّ: لا «جارٍ التحميل» ولا تغيّر بين نظرتين
SNAP = """async () => {const wait=ms=>new Promise(r=>setTimeout(r,ms)),busy=/^(جارٍ|Yükleniyor|Hadisler yükleniyor|.*yükleniyor…$)/;
 const see=()=>{const a=document.activeElement,m=document.getElementById('main').cloneNode(true);m.querySelectorAll('[hidden]').forEach(e=>e.replaceChildren());
  return{main:m.outerHTML,hash:location.hash,y:Math.round(scrollY),h:document.documentElement.scrollHeight,body:document.body.className,
  focus:a&&a!==document.body?a.tagName+'.'+a.className+':'+(a.textContent||'').slice(0,60):'',copied:window.__copied}};
 let x=JSON.stringify(see()),same=0;
 for(let i=0;i<400;i++){await wait(25);const y=JSON.stringify(see()),o=document.getElementById('hadOut'),
   loading=(o.firstChild&&!o.dataset.state)||[...document.querySelectorAll('.hint,.hadmsg:not([hidden])')].some(e=>e.offsetParent&&busy.test(e.textContent.trim()));
  if(y===x&&!loading){if(++same>=3)break}else same=0;x=y}
 return JSON.parse(x)}"""
SEARCH = "text=>{const q=document.getElementById('hadQ');q.value=text;document.getElementById('hadForm').requestSubmit()}"
HASH = "h=>{location.hash=h}"
fails, count = [], 0


def go(lang, ctx, A_, B_):
    global count
    rnd = random.Random(20261224); pre = 'tr/' if lang == 'tr' else ''
    P = [ctx.new_page() for _ in (0, 1)]; urls = [s.url + pre + 'hadith.html' for s in (A_, B_)]
    for p in P: p.on('pageerror', lambda e: fails.append(f'خطأ في الصفحة: {e}'))
    def both(fn): return [fn(p, u) for p, u in zip(P, urls)]
    def check(name, skip=''):
        global count
        count += 1; a, b = [p.evaluate(SNAP) for p in P]
        for k in a:
            if k != skip and a[k] != b[k] and not (k == 'y' and abs(a[k] - b[k]) <= 24):   # يزيح المتصفح الموضع بكسلات قليلة من نفسه
                i = next((i for i, (x, y) in enumerate(zip(str(a[k]), str(b[k]))) if x != y), min(len(str(a[k])), len(str(b[k]))))
                fails.append(f'[{lang}] {name} — {k}: …{str(a[k])[max(0, i - 80):i + 120]!r}\n      ≠ …{str(b[k])[max(0, i - 80):i + 120]!r}'); print('✗', fails[-1][:600], flush=True)
        return b
    def do(name, js, *arg): both(lambda p, u: p.evaluate(js, *arg)); return check(name)
    def click(name, sel, nth=0):
        n = [p.locator(sel).count() for p in P]
        if n[0] != n[1]: fails.append(f'[{lang}] {name}: عدد {sel} مختلف {n}'); return False
        if n[0] <= nth: return False
        both(lambda p, u: p.locator(sel).nth(nth).evaluate('e=>e.click()')); check(name); return True
    def load(name, tail='', state=None):
        def one(p, u):
            p.goto('about:blank'); p.goto(u + tail)
        both(one); return check(name)

    man = json.load(open(os.path.join(A_.root, 'hadith', 'manifest.json'), encoding='utf-8'))
    docs = {l: json.load(open(os.path.join(A_.root, 'hadith', man['files'][l]['file']), encoding='utf-8'))['docs'] for l in ('ar', 'tr')}
    cats = json.load(open(os.path.join(A_.root, 'hadith', man['cats']['file']), encoding='utf-8'))['langs'][lang]
    ids = [d['id'] for d in docs[lang]]
    def phrase(l, n):
        while True:
            w = rnd.choice(docs[l])[rnd.choice(['title', 'hadith_text', 'explanation'])].split()
            if len(w) >= n: i = rnd.randrange(len(w) - n + 1); return ' '.join(w[i:i + n])

    load('أول فتح')
    Q = [phrase(lang if i % 4 else ('tr' if lang == 'ar' else 'ar'), 1 + i % 5) for i in range(A.queries)] + ['في', 've', 'a', 'ظغظغ خخشث', 'qxzw', ' '.join(phrase(lang, 7) for _ in range(2)), 'ا', '']
    for i, q in enumerate(Q):
        do(f'بحث «{q}»', SEARCH, q)
        if i % 5 == 0:
            for k in (1, 2): click(f'عرض المزيد {k} «{q}»', '#hadOut .hadmore')
        if i % 7 == 0:
            for k in range(3): click(f'فتح قسم {k} «{q}»', '#hadOut .hadcard-r:first-of-type details:not([open]) summary', 0)
        if i % 9 == 0 and click(f'قراءة من النتائج «{q}»', '#hadOut .hadopen', min(3, i % 4)):
            click('التالي من النتائج', '.hadpn .next'); click('السابق من النتائج', '.hadpn .prev')
            both(lambda p, u: p.go_back()); check('رجوع إلى النتائج')
    do('التصفح', HASH, '#browse')
    C = [c['id'] for c in cats['cats']]; pick = C[:12] + rnd.sample(C, 45) if len(C) > 60 else C
    for i, c in enumerate(pick):
        do(f'باب {c}', HASH, f'#browse/c{c}')
        if i % 3 == 0: do(f'باب {c} كله', HASH, f'#browse/c{c}/all'); click(f'المزيد في باب {c}', '#hadVBrowse .hadmore')
        if i % 6 == 0 and click(f'قراءة من باب {c}', '#hadVBrowse .hadrow', 1): click('التالي في الباب', '.hadpn .next'); both(lambda p, u: p.go_back()); check('رجوع إلى الباب')
    do('جميع الأحاديث', HASH, '#browse/all')
    for k in range(4): click(f'المزيد من جميع الأحاديث {k}', '#hadVBrowse .hadmore')
    for i, h in enumerate(rnd.sample(ids, 30) + [ids[0], ids[-1], '9999999', '0']):
        do(f'حديث {h}', HASH, f'#h/{h}' + ('/all' if i % 2 else ''))
        if i % 5 == 0:
            click('نسخ', '.hadcopy'); click('الترجمة', '.hadtrans'); click('نسخ الترجمة', '.hadcopy'); click('العودة من الترجمة', '.hadtrans')
            for k in range(3): click(f'قسم {k}', '.hadread details:not([open]) summary')
        if i % 4 == 0: click('التالي', '.hadpn .next'); click('السابق', '.hadpn .prev')
    for h, x in ((ids[5], 'fav'), (ids[6], 'c999999'), (ids[7], 'c' + C[3]), (ids[8], 'q')): do(f'حديث {h} في سياق {x}', HASH, f'#h/{h}/{x}')
    do('البحث وفيه «تابع القراءة»', HASH, '#search')
    fav = rnd.sample(ids, 47) + ['9999998']; both(lambda p, u: p.evaluate("([k,v])=>localStorage.setItem(k,JSON.stringify(v))", ['had.fav.' + lang, fav]))
    load('فتح المفضلة مباشرة', '#fav'); click('المزيد من المفضلة', '#hadVFav .hadmore'); click('إزالة من المفضلة', '#hadVFav .hxrm', 4); click('إزالة أخرى', '#hadVFav .hxrm', 0)
    if click('قراءة من المفضلة', '#hadVFav .hadrow', 5): click('إزالة وأنت تقرأ', '.hadread .hadfav'); click('التالي في المفضلة', '.hadpn .next'); both(lambda p, u: p.go_back()); check('رجوع إلى المفضلة')
    both(lambda p, u: p.evaluate("k=>localStorage.setItem(k,'[]')", 'had.fav.' + lang)); load('المفضلة الفارغة', '#fav')
    for tail in ('#browse', '#browse/all', f'#browse/c{C[0]}', f'#browse/c{C[0]}/all', f'#h/{ids[11]}/all', f'#h/{ids[12]}/c{C[5]}', '?q=' + Q[2], '?q=ا', '#h/9999999/all'): load(f'فتح مباشر {tail}', tail)
    # حجم الخط يبقى محفوظًا بين الزيارات، وزر لغة الموقع وأنت تقرأ حديثًا، ثم الرجوع
    load('قبل تكبير الخط', f'#h/{ids[13]}/all')
    for k in range(2): click(f'تكبير الخط {k + 1}', '#hadZoom button', 1)
    load('الخط المكبّر بعد فتح جديد', f'#h/{ids[13]}/all')
    for k in range(4): click(f'تصغير الخط {k + 1}', '#hadZoom button', 0)
    do('بحث بخط مصغّر', SEARCH, Q[3])
    def switch(p, u):
        p.locator('a.lang[hreflang]').first.evaluate('e=>e.click()'); p.wait_for_url(lambda x: ('/tr/' in x) == (lang == 'ar')); p.wait_for_selector('#hadOut', state='attached')
    for tail in (f'#h/{ids[14]}/all', '#browse', '?q=' + Q[2]): load(f'قبل تغيير لغة الموقع {tail}', tail); both(switch); check(f'تغيير لغة الموقع من {tail}')
    # إعادة التحميل على النتائج: تعود النتائج وموضعها (وفي النسخة قبل التقسيم كان الموضع يضيع، فلا يُقارن بها)
    load('الصفحة'); do('بحث قبل إعادة التحميل', SEARCH, Q[1]); both(lambda p, u: p.evaluate('scrollTo(0,900)')); time.sleep(.6); both(lambda p, u: p.reload()); r = check('إعادة التحميل على النتائج', 'y')
    if abs(r['y'] - 900) > 24: fails.append(f'[{lang}] إعادة التحميل: موضع القارئ {r["y"]} بدل 900')
    for d in range(14):
        t = 1798000000 + d * 86400 * 13; both(lambda p, u: p.clock.set_fixed_time(t * 1000)); load(f'حديث اليوم {time.strftime("%Y-%m-%d", time.gmtime(t))}')
    for p in P: p.close()


tmp = tempfile.mkdtemp(prefix='compare-'); S = [Server(d, A.port + i, cache_dir=os.path.join(tmp, str(i))) for i, d in enumerate((A.before, A.after))]; t0 = time.time()
with sync_playwright() as pw:
    b = pw.chromium.launch(**({'executable_path': CHROME} if os.path.exists(CHROME) else {}), args=['--no-sandbox', '--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
    for lang in A.langs.split(','):
        c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', reduced_motion='reduce'); c.add_init_script(INIT); c.set_default_timeout(20000); go(lang, c, *S); c.close()
    b.close()
for s in S: s.close()
shutil.rmtree(tmp, ignore_errors=True)
print(f'{count} مقارنة في {time.time() - t0:.0f} ث، والفروق: {len(fails)}')
sys.exit(1 if fails else 0)
