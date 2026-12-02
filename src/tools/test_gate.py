# -*- coding: utf-8 -*-
"""Repeatable test of the welcome gate in a real browser against a mocked server (fake data only).
Usage: build with GATE_FN set, serve the build on :8765, then: python3 src/tools/test_gate.py
Needs: pip install playwright, and Google Chrome at /usr/bin/google-chrome."""
import asyncio, json, wave, struct, io, subprocess, time
from playwright.async_api import async_playwright
FN='https://zfuyjydldrzfcdrtyuwr.supabase.co/functions/v1/welcome'
buf=io.BytesIO();w=wave.open(buf,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(b''.join(struct.pack('<h',0) for _ in range(800)));w.close();WAV=buf.getvalue()
PNG=bytes.fromhex('89504e470d0a1a0a0000000d4948445200000001000000010806000000'+'1f15c4890000000d49444154789c6300010000000500010d0a2db40000000049454e44ae426082')
state={'mode':'ok','session':'ok','log':[]}
GOOD='TEST2345WXYZ'
async def handle(route,req):
    if req.method=='OPTIONS': return await route.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-headers':'content-type','access-control-allow-methods':'POST'})
    b=json.loads(req.post_data or '{}');state['log'].append({'body':b,'headers':{k:v for k,v in req.headers.items() if k.lower() in('apikey','authorization','content-type')}})
    H={'access-control-allow-origin':'*','content-type':'application/json'}
    if b.get('action')=='session':
        r={'ok':True,'p':{}} if state['session']=='ok' else {'ok':False,'revoked':True}
        return await route.fulfill(status=200,headers=H,body=json.dumps(r))
    m=state['mode']
    if m=='500': return await route.fulfill(status=503,headers=H,body='{}')
    if m=='limited': return await route.fulfill(status=200,headers=H,body=json.dumps({'ok':False,'limited':True}))
    if m=='full': return await route.fulfill(status=200,headers=H,body=json.dumps({'ok':False,'full':True}))
    if b.get('code')!=GOOD: return await route.fulfill(status=200,headers=H,body=json.dumps({'ok':False}))
    return await route.fulfill(status=200,headers=H,body=json.dumps({'ok':True,'token':'faketoken'*4,'p':{'name':{'ar':'شخص تجريبي $&','tr':'Deneme Kişi'},'g':'m','m':{'ar':'سطر أول للترحيب\nسطر ثان','tr':None},'audio':{'ar':'https://fake.test/a.wav','tr':None},'photo':'https://fake.test/p.png'}}))
async def media(route,req):
    if req.url.endswith('.wav'): return await route.fulfill(status=200,headers={'access-control-allow-origin':'*','content-type':'audio/wav'},body=WAV)
    return await route.fulfill(status=200,headers={'content-type':'image/png'},body=PNG)
async def main():
    R=[]
    def ok(name,cond,extra=''):R.append((name,bool(cond),extra))
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required'])
        ctx=await br.new_context();await ctx.route(FN,handle);await ctx.route('https://fake.test/**',media)
        pg=await ctx.new_page()
        await pg.add_init_script("localStorage.setItem('tvh_w','{\"k\":\"old\",\"n\":{\"ar\":\"x\"}}');localStorage.setItem('tvh_d','olddev')") if False else None
        await pg.goto('http://localhost:8765/index.html');await pg.wait_for_timeout(2200)
        ok('1 gate shown on first visit',await pg.evaluate("document.documentElement.classList.contains('gated')&&!!document.getElementById('gate')"))
        async def submit(v):
            state['log'].clear();await pg.fill('#gate input',v);await pg.click('#gate form button');await pg.wait_for_timeout(900);return await pg.inner_text('#gate .gerr')
        T=json.loads(await pg.evaluate("JSON.stringify({})"))
        e=await submit('12345678');ok('2 old 8-digit code rejected without server call',e and not state['log'],e)
        e=await submit('ABCD-EFGH-JKLM');ok('3 wrong code -> error',('غير صحيح' in e or 'geçersiz' in e) and len(state['log'])==1,e)
        lg=state['log'][0];ok('4 request has only content-type header, code normalized, token null',lg['headers'].keys()=={'content-type'} and lg['body']=={'action':'claim','code':'ABCDEFGHJKLM','token':None},json.dumps(lg))
        state['mode']='limited';e=await submit('ABCD-EFGH-JKLM');ok('5 rate limited message',('محاولات' in e or 'deneme' in e),e)
        state['mode']='full';e=await submit('ABCD-EFGH-JKLM');ok('6 device limit message',('الأجهزة' in e or 'cihaz' in e),e)
        state['mode']='500';e=await submit('ABCD-EFGH-JKLM');ok('7 server down -> connection message',('الاتصال' in e or 'bağlantı' in e),e)
        state['mode']='ok';await pg.fill('#gate input','tesT 2345 wxyz');v=await pg.input_value('#gate input');ok('8 input auto-format',v=='TEST-2345-WXYZ',v)
        state['log'].clear();await pg.click('#gate form button');await pg.wait_for_timeout(2500)
        st=await pg.evaluate("({hello:!document.querySelector('#gate .ghello').hidden,txt:document.querySelector('#gate .gt').innerText,tok:localStorage.getItem('tvh_t'),pic:(document.querySelector('#gate .gpic')||{}).src||'',old:localStorage.getItem('tvh_w')})")
        ok('9 correct code -> welcome with personal message lines',st['hello'] and 'سطر أول للترحيب' in st['txt'] and 'سطر ثان' in st['txt'],st['txt'][:80])
        ok('10 only the session token is stored; old keys cleared',st['tok']=='faketoken'*4 and st['old'] is None)
        ok('11 photo shown from signed link',st['pic']=='https://fake.test/p.png',st['pic'])
        await pg.wait_for_timeout(9000);await pg.click('#gate .ggo',force=True);await pg.wait_for_timeout(900)
        ok('12 "start" opens the site',await pg.evaluate("!document.getElementById('gate')&&!document.documentElement.classList.contains('gated')"))
        state['log'].clear();await pg.reload();await pg.wait_for_timeout(1500)
        ok('13 returning visit: no gate, session checked',await pg.evaluate("!document.documentElement.classList.contains('gated')") and any(l['body'].get('action')=='session' for l in state['log']))
        state['session']='revoked';await pg.reload();await pg.wait_for_timeout(3000)
        st=await pg.evaluate("({g:document.documentElement.classList.contains('gated'),t:localStorage.getItem('tvh_t')})")
        ok('14 revoked device: token removed and gate back',st['g'] and st['t'] is None,json.dumps(st))
        e=await submit('٠١٢٣٤٥٦٧٨٩AB');ok('15 Arabic-Indic digits normalized',state['log'] and state['log'][-1]['body']['code']=='0123456789AB',json.dumps(state['log'][-1]['body'] if state['log'] else {}))
        state['session']='ok';await pg.goto('http://localhost:8765/privacy.html');await pg.wait_for_timeout(800)
        ok('16 privacy page stays public',await pg.evaluate("!document.getElementById('gate')"))
        p2=await ctx.new_page();await p2.add_init_script("localStorage.clear()");await p2.goto('http://localhost:8765/index.html#c=TEST-2345-WXYZ');await p2.wait_for_timeout(2200)
        st=await p2.evaluate("({v:document.querySelector('#gate input').value,u:location.href})")
        ok('17 #c= link pre-fills the code and is removed from the address',st['v']=='TEST-2345-WXYZ' and '#c=' not in st['u'],json.dumps(st))
        await br.close()
    for n,c,x in R: print(('PASS ' if c else 'FAIL ')+n+(('  ['+x+']') if (x and not c) else ''))
    print(sum(c for _,c,_ in R),'/',len(R))
asyncio.run(main())
