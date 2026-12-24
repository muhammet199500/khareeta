"""نموذج تجريبي (غير منشور): ورقة حفظ من خريطة الموقع نفسها، صفحتان A4 بالعرض:
الصفحة 1 الخريطة بالأمور المهمة فقط، والصفحة 2 الخريطة نفسها بمربعات فارغة («اختبر حفظك»).
المسائل تُكتب يدويًا في src/hifz/<slug>.json (ar و tr)، ولا تُؤخذ من بيانات الخريطة.
الاستعمال: ابنِ الموقع وشغّل الخادم، ثم:
  python3 src/tools/gen_hifz.py ar FIQH5 105 f5 f5a [مجلد الإخراج]
يحتاج: playwright و segno. انظر guide/hifz-maps.md."""
import asyncio, sys, json, segno, re, os
from playwright.async_api import async_playwright
lang, var, n, slug = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
HZ = sys.argv[5]
OUT = (sys.argv[6] if len(sys.argv) > 6 else '.') + '/'
AR = lang == 'ar'
base = 'http://localhost:8765/' + ('' if AR else 'tr/')
s = open(SRC + 'maps/' + ('data.js' if AR else 'data_tr.js'), encoding='utf-8').read()
i = s.index(f'window.{var} = ') + len(f'window.{var} = '); obj, _ = json.JSONDecoder().raw_decode(s[i:])
url = f'https://tevhidim.com/{"" if AR else "tr/"}map.html#l{n}'  # الباركود يفتح الخريطة الأصلية
qr = segno.make(url, error='m').svg_inline(dark='#14181A', border=2, omitsize=True)
D = '0123456789'
num = lambda k: ''.join(D[int(c)] for c in str(k))
T = dict(
 ar=dict(p1='الخريطة', p2='اختبر حفظك', hot='مسألة يكثر فيها الخطأ', cnt='عدد المسائل',
   how1='احفظ الفروع بأرقامها، ثم مسائل كل فرع بعددها.', how2='غطِّ الصفحة الأولى، واكتب كل مسألة في مكانها، ثم صحّح منها.',
   jam='العبارة الجامعة', jamw='اكتب العبارة الجامعة من حفظك', rev='راجعها', days=['اليوم', 'غدًا', 'بعد 3 أيام', 'بعد أسبوع', 'بعد شهر'],
   scan='امسح الرمز لتفتح الخريطة التفاعلية', score='صحيح: ____ من'),
 tr=dict(p1='Harita', p2='Ezberini sına', hot='Sık hata yapılan mesele', cnt='Mesele sayısı',
   how1='Önce dalları numaralarıyla, sonra her dalın meselelerini sayısıyla ezberle.', how2='İlk sayfayı kapat, her meseleyi yerine yaz, sonra ondan kontrol et.',
   jam='Ezberlenecek özet', jamw='Özeti ezberinden yaz', rev='Tekrar et', days=['Bugün', 'Yarın', '3 gün sonra', '1 hafta sonra', '1 ay sonra'],
   scan='Etkileşimli haritayı açmak için okutun', score='Doğru: ____ /'))[lang]
HJ = json.load(open(SRC + f'hifz/{HZ}.json', encoding='utf-8')); H = HJ[lang]
PART = HJ.get('part', {}).get(lang, '')
obj['branches'] = H
total = sum(len(b['children']) for b in obj['branches'])
HF = "'Markazi Text','Noto Sans Arabic',serif" if AR else "'Source Serif 4',Georgia,serif"
UF = "'Noto Sans Arabic',sans-serif" if AR else "'IBM Plex Sans',Arial,sans-serif"
AF = "'Amiri','Noto Sans Arabic',serif" if AR else "'Source Serif 4',Georgia,serif"
# before the page lays out the map: wider leaf boxes (room to write) and one font for all leaves
INIT = """(()=>{const H=__H__;let v;Object.defineProperty(window,"__V__",{configurable:true,get(){return v},set(x){x.branches=H;v=x}})})();
document.addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent=`
.node.d1{font-family:${document.documentElement.lang==='ar'?"'Markazi Text',serif":"'Source Serif 4',Georgia,serif"}!important;font-weight:700!important;font-size:44px!important} .node.d2{min-width:230px;font-family:${document.documentElement.lang==='ar'?"'Noto Sans Arabic',sans-serif":"'IBM Plex Sans',Arial,sans-serif"}!important;font-weight:600!important;font-size:34px!important;line-height:1.35!important;padding:12px 26px!important} ${document.documentElement.lang==='ar'?"":""}`;document.head.appendChild(st)});"""
COMMON = f'''
#top,#card,#tools,#bar,#prog,.wm,#orn,.node .more,.node.hascard::after{{display:none!important}}
body,#stage{{background:#F5F4EF!important}} #stage::before,#stage::after{{display:none!important}}
#ph{{position:fixed;top:0;inset-inline:0;height:68px;background:#174538;color:#FFFFFF;display:flex;align-items:center;gap:12px;padding:0 24px;z-index:9;font-family:{UF}}}
#ph img{{width:50px}} #ph .eb{{color:#9FD0B8;font-size:13px;font-weight:700;margin:0}}
#ph h1{{margin:0;font-family:{HF};font-size:27px;font-weight:600;line-height:1.2}}
#ph .pg{{background:#FFFFFF;color:#174538;border-radius:3px;padding:3px 12px;font-weight:700;font-size:14px;margin-inline-start:8px}}
#ph .lg{{margin-inline-start:auto;display:flex;gap:14px;align-items:center;font-size:13.5px;font-weight:600;color:#FFFFFF}}
#ph .lg span{{display:flex;align-items:center;gap:6px}}
#ph .sw{{width:20px;height:12px;border-radius:4px;background:linear-gradient(90deg,#1F6B4F 0 33%,#2B4C7E 33% 66%,#8C2F39 66%);border:1.5px solid #FFFFFF;display:inline-block}}
#ph .how{{font-size:13.5px;font-weight:600;color:#FFFFFF;max-width:420px;line-height:1.45}}
.cnt{{font-style:normal;position:absolute;z-index:3;background:#174538;color:#FFFFFF;font-family:{UF};font-weight:700;border-radius:50%;display:grid;place-items:center;border:2px solid #FFFFFF}}
#pf{{position:fixed;bottom:8px;inset-inline:20px;display:flex;gap:10px;z-index:9;font-family:{UF};height:80px}}
#pf .box{{background:#E6EEE9;border-radius:4px;padding:6px 14px;color:#14181A;flex:1;overflow:hidden}}
#pf h4{{margin:0;font-family:{HF};font-size:12px;font-weight:600}}
#pf p{{margin:0;font-family:{AF};font-size:{11.6 if AR else 12}px;line-height:{1.55 if AR else 1.35}}}
#pf .rev{{background:#fff;border:1px solid #E2E0D8;border-radius:4px;padding:6px 12px;color:#14181A;font-size:10px}}
#pf .rev .ds{{display:grid;grid-template-columns:repeat(5,auto);gap:3px 10px;margin-top:4px}}
#pf .rev .ds span{{display:flex;flex-direction:column;align-items:center;gap:2px;white-space:nowrap}}
#pf .rev .ds i{{width:15px;height:15px;border:1.5px solid #CFCCC2;border-radius:2px;display:block}}
#pf .qr{{display:flex;align-items:center;gap:8px;background:#174538;color:#DCE8E2;border-radius:4px;padding:6px 10px;font-size:9.4px}}
#pf .qr svg{{width:64px;height:64px;background:#fff;padding:2px;border-radius:6px;flex:none;box-sizing:content-box}}
#pf .u{{direction:ltr;unicode-bidi:isolate;color:#FFFFFF;font-weight:600}}
#pf .lines{{background:#fff;border:1px solid #E2E0D8;border-radius:4px;padding:5px 14px;flex:1;color:#646C71;font-size:10.5px}}
#pf .lines i{{display:block;border-bottom:1px dashed #CFCCC2;height:19px}}
#pf .score{{background:#174538;color:#FFFFFF;border-radius:4px;padding:6px 14px;display:flex;flex-direction:column;justify-content:center;font-size:12px;font-weight:700}}
'''
BLANK = '''
.node.d2{color:transparent!important;background:#fff!important;border:3px dashed #CFCCC2!important;box-shadow:none!important}
.node.d2.hot{border:3.5px dashed #174538!important;background:#E6EEE9!important}
.node.d2 .ix{color:#646C71;position:absolute;inset-inline-start:10px;top:50%;transform:translateY(-50%);font-size:.8em;font-weight:700;font-family:sans-serif}
.node.d2.hot .ix{color:#174538}
'''
def header(page):
    pl = (T['p1'] if page == 1 else T['p2']) + (f' ({PART})' if PART else '')
    how = T['how1'] if page == 1 else T['how2']
    return (f'<div id="ph"><img src="/media/logo.webp"><div><p class="eb">{obj["eb"]}</p><h1>{obj["h1"]}<span class="pg">{num(page)} · {pl}</span></h1></div>'
            f'<div class="lg"><span class="how">{how}</span>'
            f'<span><i class="cnt" style="position:static;width:22px;height:22px;font-size:12px">{num(6)}</i>{T["cnt"]}</span></div></div>')
def footer(page):
    if page == 1:
        ds = ''.join(f'<span><i></i>{d}</span>' for d in T['days'])
        return (f'<div id="pf"><div class="box"><h4>{T["jam"]}</h4><p>{obj["jamia"]}</p></div>'
                f'<div class="rev"><b>{T["rev"]}</b><div class="ds">{ds}</div></div>'
                f'<div class="qr">{qr}<div>{T["scan"]}<br><span class="u">{url[8:]}</span></div></div></div>')
    return (f'<div id="pf"><div class="lines">{T["jamw"]}<i></i><i></i><i></i></div>'
            f'<div class="score">{T["score"]} {num(total)}</div></div>')
# count badges on branch nodes, and per-branch numbers inside blank boxes
BADGES = """(blank)=>{const W=document.getElementById('world');
 document.querySelectorAll('.node.d1').forEach(b=>{const k=b.dataset.k; });
}"""
def unite(files, out):
    # ضمّ ملفات PDF التي يخرجها Chrome في ملف واحد، بلا برنامج خارجي
    objs, kids, base = {}, [], 2
    for f in files:
        d = open(f, 'rb').read(); x = int(re.search(rb'startxref\s+(\d+)\s+%%EOF\s*$', d)[1])
        head = re.match(rb'xref\s+0 (\d+)\s+', d[x:]); n = int(head[1]); at = x + head.end()
        shift = lambda b: re.sub(rb'(?<![\d.])(\d+) 0 R\b', lambda m: b'%d 0 R' % (int(m[1]) + base), b)
        for i in range(n):
            row = d[at + i * 20:at + i * 20 + 20]
            if row[17:18] != b'n': continue
            p = int(row[:10]); h = re.match(rb'\d+ 0 obj\s*', d[p:p + 40]); p += h.end()
            s = re.compile(rb'stream\r?\n').search(d, p); e = d.index(b'endobj', p)
            if s and s.start() < e:
                dic = d[p:s.start()]; L = int(re.search(rb'/Length (\d+)(?! 0 R)', dic)[1])
                objs[i + base] = shift(dic) + b'stream\n' + d[s.end():s.end() + L] + b'\nendstream'
            else:
                o = d[p:e].strip()
                if re.search(rb'/Type\s*/Page\b(?!s)', o):
                    kids.append(i + base); o = re.sub(rb'/Parent \d+ 0 R', b'/Parent @@', o)
                objs[i + base] = shift(o).replace(b'/Parent @@', b'/Parent 2 0 R')
        base += n
    objs[1] = b'<</Type /Catalog /Pages 2 0 R>>'
    objs[2] = b'<</Type /Pages /Count %d /Kids [%s]>>' % (len(kids), b' '.join(b'%d 0 R' % k for k in kids))
    assert len(kids) == len(files)
    b = b'%PDF-1.4\n%\xd3\xeb\xe9\xe1\n'; pos = {}
    for i in sorted(objs): pos[i] = len(b); b += b'%d 0 obj\n' % i + objs[i] + b'\nendobj\n'
    N = max(objs) + 1; x = len(b)
    b += b'xref\n0 %d\n' % N + b''.join(b'%010d 00000 n \n' % pos[i] if i in pos else b'0000000000 65535 f \n' for i in range(N))
    open(out, 'wb').write(b + b'trailer\n<</Size %d /Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (N, x))
async def render(pg, page, path):
    await pg.goto(base + f'map.html#l{n}', wait_until='networkidle'); await pg.wait_for_timeout(900)
    assert not await pg.evaluate("document.documentElement.classList.contains('gated')"), 'شاشة الدخول ظاهرة'
    await pg.evaluate("document.getElementById('explore').click()"); await pg.wait_for_timeout(1800)
    await pg.add_style_tag(content=COMMON + (BLANK if page == 2 else ''))
    await pg.evaluate("h=>document.body.insertAdjacentHTML('beforeend',h)", header(page) + footer(page))
    counts = [len(b['children']) for b in obj['branches']]
    await pg.evaluate("""([counts,D,blank])=>{const nm=k=>String(k).split('').map(c=>D[+c]).join('');
      const nodes=[...document.querySelectorAll('#world .node')]; let bi=-1, li=0;
      nodes.forEach(e=>{ if(e.classList.contains('d1')){bi++;li=0;
          const c=document.createElement('i'); c.className='cnt'; c.textContent=nm(counts[bi]);
          c.style.cssText+=';width:44px;height:44px;font-size:22px;top:-22px;inset-inline-end:-22px'; e.appendChild(c);}
        else if(e.classList.contains('d2')){li++; if(blank){const x=document.createElement('span');x.className='ix';x.textContent=nm(li);e.appendChild(x);}}});
      const cols=__COLS__; bi=-1;
      const tint=c=>c+'1f';
      let lj=0; const cnt=__CNT__; nodes.forEach(e=>{ if(e.classList.contains('d1')){bi++; lj=0; e.style.setProperty('background',cols[bi],'important'); e.dataset.b=bi;}
        else if(e.classList.contains('d2')){ lj++; e.dataset.b=bi; const c=cols[bi]; e.classList.remove('hot'); if(lj===1||lj===cnt[bi]) e.classList.add('first'); e.style.setProperty('border-color',c,'important');
          if(e.classList.contains('first')){ e.style.setProperty('background', blank?tint(c):c,'important'); e.style.setProperty('color', blank?'transparent':'#fff','important'); const ix=e.querySelector('.ix'); if(ix) ix.style.color=c; }
          else { e.style.setProperty('color', blank?'transparent':'#14181A','important'); const ix=e.querySelector('.ix'); if(ix) ix.style.color=c; } } });
      const pts=nodes.map(e=>({x:parseFloat(e.style.left),y:parseFloat(e.style.top),b:e.dataset.b,d:e.classList.contains('d0')?0:e.classList.contains('d1')?1:2,w:e.offsetWidth}));
      document.querySelectorAll('#links path').forEach(p=>{const n=p.getAttribute('d').match(/-?[\\d.]+/g).map(Number); const ex=n[n.length-2], ey=n[n.length-1];
        let best=null,bd=1e9; pts.forEach(q=>{if(q.d===0)return; const dd=Math.min(Math.hypot(q.x-q.w/2-ex,q.y-ey),Math.hypot(q.x+q.w/2-ex,q.y-ey)); if(dd<bd){bd=dd;best=q}});
        if(best&&best.b!==undefined) p.setAttribute('stroke',cols[+best.b]);});
      document.getElementById('fitb').click();}""".replace('__COLS__', json.dumps([b.get('color','#174538') for b in obj['branches']])).replace('__CNT__', json.dumps(counts)), [counts, D, page == 2])
    await pg.wait_for_timeout(1400)
    await pg.screenshot(path=path + '.png')
    await pg.pdf(path=path + '.pdf', width='297mm', height='210mm', print_background=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost'], **({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {'channel': 'msedge'} if os.name == 'nt' else {})); ctx = await b.new_context(viewport={'width': 1123, 'height': 794}, device_scale_factor=2)   # لا طلب إلى خارج هذا الجهاز: زيارات التوليد لا تصل إلى عدّاد الزوار
        # شاشة الدخول لا تعني هذا التوليد: نفتح الخريطة كأنّ الرمز أُدخل من قبل، وإلا طُبعت شاشة الدخول مكان الورقة
        await ctx.add_init_script("try{localStorage.setItem('tvh_w',JSON.stringify({k:'gen'}))}catch(e){}")
        await ctx.add_init_script(INIT.replace('__H__', json.dumps(H, ensure_ascii=False)).replace('__V__', var))
        for k in (1, 2):
            pg = await ctx.new_page(); await render(pg, k, OUT + f'_hifz-{HZ}-{lang}-{k}'); await pg.close()
        await b.close()
    unite([OUT + f'_hifz-{HZ}-{lang}-{k}.pdf' for k in (1, 2)], OUT + f'hifz-{HZ}-{lang}.pdf')
    print('ok', total)
asyncio.run(main())
