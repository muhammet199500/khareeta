# -*- coding: utf-8 -*-
"""Temporary entry gate: the site (and the app, which shows the site) asks for a code.
One code per person. gate.json holds only salted SHA-256 hashes, never the codes themselves.

- Turn off:      set "on": false in gate.json, then build.
- Revoke a code: delete its key (k01, k02…) from gate.json, then build. That person is asked again.
- New codes:     python3 src/tools/gate_keys.py N  (prints the codes once; keep them outside the repo).

This only keeps ordinary visitors out. The site files stay public on GitHub, so it is not real
protection; that needs a server-side gate (planned: Cloudflare + a private repository).
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(ROOT, 'gate.json')
GATE = json.load(open(_P, encoding='utf-8')) if os.path.exists(_P) else {'on': False}
FREE = ('privacy.html', '404.html')   # stay public: the store listing links to the privacy policy
START, END = '<!--gate-->', '<!--/gate-->'

T = dict(
    ar=dict(title='أهلًا بك', prompt='اكتب رمزك الخاص للدخول.', b='دخول', e='الرمز غير صحيح. تأكد منه وأعد المحاولة.',
            hi='بارك الله فيك يا {n}،', body='أنت من أوائل من كُتب لهم أن يستعملوا هذا المشروع، الذي نرجو أن يصير منصّةً شرعيةً تعليميةً متكاملة.',
            ask='ادعُ لنا بالقبول والإخلاص.', go='ابدأ'),
    tr=dict(title='Hoş geldin', prompt='Giriş için sana özel kodu yaz.', b='Giriş', e='Kod geçersiz. Kontrol edip tekrar dene.',
            hi='Allah seni mübarek kılsın, {n}.', body='Bu projeyi ilk kullanma nasibine erenlerdensin. Onun bütüncül bir şer‘î eğitim platformu olmasını umuyoruz.',
            ask='Kabul ve ihlas için bize dua et.', go='Başla'),
)

CSS = """<style>html.gated body>*:not(#gate){display:none!important}html.gated{overflow:hidden}
#gate{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:24px;overflow-y:auto;color:#F7F3EA;background:radial-gradient(ellipse at 50% 42%,#173D38 0%,#0F2E2A 55%,#0A221F 100%);animation:gIn .5s ease both}
#gate.out{animation:gOut .6s ease both}#gate canvas{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}
#gate .gin{position:relative;width:min(420px,92vw);text-align:center;display:flex;flex-direction:column;align-items:center}
#gate svg{position:absolute;top:-18px;left:50%;transform:translateX(-50%);width:min(300px,74vw);height:auto;overflow:visible;-webkit-mask-image:linear-gradient(#000 70%,transparent);mask-image:linear-gradient(#000 70%,transparent)}
#gate svg path{fill:none;stroke:#D9B26A;stroke-width:1.6;stroke-dasharray:1400;stroke-dashoffset:1400;animation:gDraw 1.6s .2s ease forwards}#gate svg path.i{stroke-width:1;opacity:.7;animation-delay:.45s}
#gate .glogo{position:relative;width:min(150px,38vw);margin-top:58px;opacity:0;filter:drop-shadow(0 0 18px rgba(217,178,106,.35));animation:gLogo 1s 1.1s cubic-bezier(.2,.8,.2,1) forwards;transition:filter .8s}
#gate.glow .glogo{filter:drop-shadow(0 0 34px rgba(230,196,131,.75))}
#gate .gask{position:relative;margin-top:24px;width:100%;opacity:0;animation:gW .7s 1.7s ease forwards}
#gate h1{margin:0 0 6px;font-family:var(--hf,serif);color:#D9B26A;font-size:1.7rem;font-weight:600}
#gate .gp{margin:0 0 16px;color:#F7EBD0;opacity:.9;line-height:1.8}
#gate form{display:flex;gap:8px}#gate input{flex:1;min-width:0;box-sizing:border-box;font:600 1.15rem/1 var(--uf,sans-serif);letter-spacing:.12em;text-align:center;direction:ltr;text-transform:uppercase;padding:13px;border-radius:12px;border:1px solid #D9B26A;background:#F7F3EA;color:#0F2E2A}
#gate input::placeholder{letter-spacing:.03em;font-weight:400;color:#8a8270}
#gate button{padding:12px 20px;border:0;border-radius:12px;background:#D9B26A;color:#0F2E2A;font:700 1.05rem var(--uf,sans-serif);cursor:pointer;white-space:nowrap}
#gate .gerr{color:#F2B8A8;min-height:1.6em;margin:10px 0 0}
#gate .gt{position:relative;margin:26px 0 0;font-family:var(--af,serif);font-size:1.12rem;line-height:1.9;color:#F7EBD0}
html[lang=tr] #gate .gt{font-family:var(--uf,sans-serif);font-size:1.05rem;line-height:1.7}
#gate .gln{display:block;margin-bottom:.35em}#gate .ghi{color:#D9B26A;font-family:var(--hf,serif);font-size:1.3em}
#gate .gwd{display:inline-block;opacity:0;filter:blur(6px);transform:translateY(6px);animation:gW .55s ease forwards}
#gate .ggo{margin-top:24px;min-width:150px;opacity:0;animation:gW .6s ease forwards}
@keyframes gIn{from{opacity:0}}@keyframes gOut{to{opacity:0;transform:scale(1.03)}}@keyframes gDraw{to{stroke-dashoffset:0}}
@keyframes gLogo{from{opacity:0;transform:scale(.85)}to{opacity:1;transform:none}}@keyframes gW{to{opacity:1;filter:none;transform:none}}
@media (prefers-reduced-motion:reduce){#gate,#gate *{animation-duration:.01s!important;animation-delay:0s!important}}</style>"""

JS = r"""<script>(function(){var K=%(keys)s,S=%(salt)s,U=%(u)s,T=%(t)s,L='tvh_key',d=document.documentElement,h=null,pre='';
try{var q=new URL(location.href);pre=(q.searchParams.get('c')||'').slice(0,20);if(pre){q.searchParams.delete('c');history.replaceState(null,'',q.pathname+q.search+q.hash)}}catch(e){}
try{h=localStorage.getItem(L)}catch(e){}
if(h&&K.indexOf(h)>-1)return;d.classList.add('gated');
var enc=new TextEncoder();function hx(b){return Array.prototype.map.call(new Uint8Array(b),function(x){return('0'+x.toString(16)).slice(-2)}).join('')}
function b64(s){return Uint8Array.from(atob(s),function(c){return c.charCodeAt(0)})}
function nm(c){return fetch(U+'assets/welcome.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(D){
 return crypto.subtle.digest('SHA-256',enc.encode(D.salt+':id:'+c)).then(function(b){var r=D.k[hx(b).slice(0,20)];if(!r)return null;
 return crypto.subtle.importKey('raw',enc.encode(c),'PBKDF2',false,['deriveKey']).then(function(km){return crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',salt:enc.encode(D.salt+':key'),iterations:D.iter},km,{name:'AES-GCM',length:256},false,['decrypt'])})
 .then(function(k){return crypto.subtle.decrypt({name:'AES-GCM',iv:b64(r.iv)},k,b64(r.ct))}).then(function(p){var s=new TextDecoder().decode(p);try{var o=JSON.parse(s);return o[T.lang]||o.ar}catch(e){return s}})})}).catch(function(){return null})}
function bell(){try{var A=new(window.AudioContext||window.webkitAudioContext)(),t=A.currentTime;[[880,.06],[1760,.025],[2640,.012]].forEach(function(p){var o=A.createOscillator(),g=A.createGain();o.type='sine';o.frequency.value=p[0];g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(p[1],t+.01);g.gain.exponentialRampToValueAtTime(.0001,t+2.4);o.connect(g).connect(A.destination);o.start(t);o.stop(t+2.5)})}catch(e){}}
function dust(g){if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;var cv=g.querySelector('canvas'),r=Math.min(2,devicePixelRatio||1);cv.width=innerWidth*r;cv.height=innerHeight*r;var x=cv.getContext('2d');x.scale(r,r);
 var lg=g.querySelector('.glogo').getBoundingClientRect(),cx=lg.left+lg.width/2,cy=lg.top+lg.height/2,P=[];for(var i=0;i<70;i++){var a=Math.random()*6.283,v=1.2+Math.random()*3.2;P.push({x:cx,y:cy,vx:Math.cos(a)*v,vy:Math.sin(a)*v-1.4,r:.8+Math.random()*2.2})}
 var t0=performance.now();(function f(now){var k=(now-t0)/2600;x.clearRect(0,0,innerWidth,innerHeight);P.forEach(function(p){p.x+=p.vx;p.y+=p.vy;p.vx*=.985;p.vy=p.vy*.985+.03;x.globalAlpha=Math.max(0,1-k)*.9;x.fillStyle='#E6C483';x.beginPath();x.arc(p.x,p.y,p.r,0,7);x.fill()});if(k<1)requestAnimationFrame(f);else x.clearRect(0,0,innerWidth,innerHeight)})(t0)}
document.addEventListener('DOMContentLoaded',function(){var g=document.createElement('div');g.id='gate';g.setAttribute('role','dialog');g.setAttribute('aria-modal','true');
g.innerHTML='<canvas aria-hidden="true"></canvas><div class="gin"><svg viewBox="0 0 360 520" aria-hidden="true"><path d="M10 520V215C10 120 85 52 180 10C275 52 350 120 350 215V520"/><path class="i" d="M30 520V222C30 136 96 74 180 34C264 74 330 136 330 222V520"/></svg><img class="glogo" alt="" src="'+U+'media/logo.webp"><div class="gask"><h1></h1><p class="gp"></p><form autocomplete="off"><input name="c" autocapitalize="characters" spellcheck="false" placeholder="AB12-CD34"><button type="submit"></button></form><p class="gerr" aria-live="polite"></p></div><div class="ghello" hidden><p class="gt"></p><button class="ggo" type="button"></button></div></div>';
g.querySelector('h1').textContent=T.title;g.querySelector('.gp').textContent=T.prompt;g.querySelector('form button').textContent=T.b;var go=g.querySelector('.ggo');go.textContent=T.go;
document.body.appendChild(g);var f=g.querySelector('form'),i=f.elements.c,er=g.querySelector('.gerr');i.value=pre;setTimeout(function(){i.focus({preventScroll:true})},1800);
function open(){d.classList.remove('gated');g.classList.add('out');setTimeout(function(){g.remove()},600)}
go.addEventListener('click',open);
f.addEventListener('submit',function(e){e.preventDefault();er.textContent='';var c=(i.value||'').toUpperCase().replace(/[^A-Z0-9]/g,'');
crypto.subtle.digest('SHA-256',enc.encode(S+':'+c)).then(function(b){var x=hx(b);
if(K.indexOf(x)<0){er.textContent=T.e;i.select();return}
try{localStorage.setItem(L,x)}catch(e){}
nm(c).then(function(n){if(!n){open();return}var p=g.querySelector('.gt'),k=0;[T.hi.replace('{n}',n),T.body,T.ask].forEach(function(s,li){var l=document.createElement('span');l.className='gln'+(li?'':' ghi');s.split(' ').forEach(function(w){var sp=document.createElement('span');sp.className='gwd';sp.textContent=w;sp.style.animationDelay=(.5+k++*.14).toFixed(2)+'s';l.appendChild(sp);l.appendChild(document.createTextNode(' '))});p.appendChild(l)});
go.style.animationDelay=(.8+k*.14).toFixed(2)+'s';g.querySelector('.gask').hidden=true;g.querySelector('.ghello').hidden=false;g.classList.add('glow');dust(g);bell();setTimeout(function(){go.focus({preventScroll:true})},300)})})});
if(pre)setTimeout(function(){f.requestSubmit?f.requestSubmit():f.querySelector('button').click()},1900)})})();</script>"""


def tags(lang, u):
    """Head tags for a page; u = path from the page up to the site root of this language's media."""
    if not GATE.get('on'):
        return ''
    js = JS % dict(keys=json.dumps(sorted(GATE['keys'].values())), salt=json.dumps(GATE['salt']),
                   u=json.dumps(u), t=json.dumps(dict(T[lang], lang=lang), ensure_ascii=False))
    return START + CSS + js + END


def strip_if_free(path, html):
    """Pages that must stay public lose the gate."""
    if path.endswith(FREE) and START in html:
        a, b = html.index(START), html.index(END) + len(END)
        return html[:a] + html[b:]
    return html
