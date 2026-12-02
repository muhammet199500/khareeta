# -*- coding: utf-8 -*-
"""Entry gate with a personal welcome: the site (and the app, which shows the site) asks for a personal code.
Version 3 (server-checked): the code is sent to the server function `welcome`, which checks it against a keyed
hash, limits tries per source, and returns a random session token plus the person's name. Audio and photo come
as 60-second signed links from a private bucket. The browser keeps only the session token; on each visit it asks
the server whether the session is still valid, so a revoked device is shut out at its next visit.
The site files hold no codes, no hashes, no names and no secret keys (the build checks this).

- Turn off:        set "on": false in gate.json, then build.
- Issue / revoke:  through the admin function `welcome-admin` (secret token kept off the site and out of the repo).

Content pages are still public on GitHub, so the gate keeps ordinary visitors out; it is not full protection.
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(ROOT, 'gate.json')
GATE = json.load(open(_P, encoding='utf-8')) if os.path.exists(_P) else {'on': False}
FREE = ('privacy.html', '404.html')   # stay public: the store listing links to the privacy policy
START, END = '<!--gate-->', '<!--/gate-->'

T = dict(
    ar=dict(title='أهلًا بك', prompt='اكتب رمز الدخول الخاص بك.', b='دخول', e='الرمز غير صحيح. تأكد منه وأعد المحاولة.',
            u='هذا الرمز استُعمل على كل الأجهزة المسموح بها. اطلب من صاحب المشروع أن يضيف جهازك.',
            l='محاولات كثيرة في وقت قصير. انتظر بضع دقائق ثم أعد المحاولة.',
            n='تعذّر الاتصال الآن. تأكد من الإنترنت وأعد المحاولة.',
            hi='بارك الله فيك يا {n}،', body='أنت من أوائل من كُتب لهم أن يدخلوا هذا المشروع، فاحرص أن تكون ممّن يبنونه.',
            ask='مشروعٌ نرجو من الله أن يجعله صرحًا يخدم المسلمين، ويترك لنا أثرًا في الأرض تنتفع به الأجيال.', go='ابدأ',
            # للمؤنث (g = 'f' في بيانات صاحبة الرقم)
            hiF='بارك الله فيكِ يا {n}،', bodyF='أنتِ من أوائل من كُتب لهم أن يدخلوا هذا المشروع، فاحرصي أن تكوني ممّن يبنونه.', goF='ابدئي'),
    tr=dict(title='Hoş geldin', prompt='Sana özel giriş kodunu yaz.', b='Giriş', e='Kod geçersiz. Kontrol edip tekrar dene.',
            u='Bu kod izin verilen bütün cihazlarda kullanıldı. Cihazını eklemesi için proje sahibine yaz.',
            l='Kısa sürede çok fazla deneme yapıldı. Birkaç dakika bekleyip tekrar dene.',
            n='Şu an bağlantı kurulamadı. İnternetini kontrol edip tekrar dene.',
            hi='Allah seni mübarek kılsın, {n}.', body='Bu projeye ilk girme nasibine erenlerdensin; onu inşa edenlerden olmaya gayret et.',
            ask="Allah'ın onu Müslümanlara hizmet eden sağlam bir yapı kılmasını ve bizden geriye, nesillerin faydalanacağı bir eser bırakmasını umuyoruz.", go='Başla'),
)

CSS = """<style>html.gated body>*:not(#gate){display:none!important}html.gated{overflow:hidden}
#gate{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:24px;overflow-y:auto;color:#F7F3EA;background:radial-gradient(ellipse at 50% 42%,#173D38 0%,#0F2E2A 55%,#0A221F 100%);animation:gIn .5s ease both}
#gate.out{animation:gOut .6s ease both}#gate canvas{position:fixed;inset:0;width:100%;height:100%;pointer-events:none}
#gate .gin{position:relative;width:min(420px,92vw);text-align:center;display:flex;flex-direction:column;align-items:center}
#gate svg{position:absolute;top:-18px;left:50%;transform:translateX(-50%);width:min(232px,60vw);height:auto;overflow:visible;-webkit-mask-image:linear-gradient(#000 40%,transparent 63%);mask-image:linear-gradient(#000 40%,transparent 63%)}
#gate svg path{fill:none;stroke:#D9B26A;stroke-width:1.6;stroke-dasharray:1400;stroke-dashoffset:1400;animation:gDraw 1.6s .2s ease forwards}#gate svg path.i{stroke-width:1;opacity:.7;animation-delay:.45s}
#gate .glogo{position:relative;width:min(140px,36vw);margin-top:50px;opacity:0;filter:drop-shadow(0 0 18px rgba(217,178,106,.35));animation:gLogo 1s 1.1s cubic-bezier(.2,.8,.2,1) forwards;transition:filter .8s}
#gate.glow .glogo{filter:drop-shadow(0 0 34px rgba(230,196,131,.75))}
#gate .gask{position:relative;margin-top:24px;width:100%;opacity:0;animation:gW .7s 1.7s ease forwards}
#gate h1{margin:0 0 6px;font-family:var(--hf,serif);color:#D9B26A;font-size:1.7rem;font-weight:600}
#gate .gp{margin:0 0 16px;color:#F7EBD0;opacity:.9;line-height:1.8}
#gate form{display:flex;gap:8px}#gate input{flex:1;min-width:0;box-sizing:border-box;font:600 1.15rem/1 var(--uf,sans-serif);letter-spacing:.12em;text-align:center;direction:ltr;text-transform:uppercase;padding:13px;border-radius:12px;border:1px solid #D9B26A;background:#F7F3EA;color:#0F2E2A}
#gate input::placeholder{letter-spacing:.03em;font-weight:400;color:#8a8270}
#gate button{padding:12px 20px;border:0;border-radius:12px;background:#D9B26A;color:#0F2E2A;font:700 1.05rem var(--uf,sans-serif);cursor:pointer;white-space:nowrap}
#gate .glang{position:fixed;top:16px;inset-inline-end:16px;z-index:2;background:rgba(15,46,42,.6);border:1px solid rgba(217,178,106,.55);color:#F7EBD0;padding:7px 16px;font:600 .95rem var(--uf,sans-serif);border-radius:999px;opacity:0;animation:gW .7s 1.7s ease forwards}#gate .glang:hover{background:#D9B26A;color:#0F2E2A}
#gate .gerr{color:#F2B8A8;min-height:1.6em;margin:10px 0 0}
#gate .gpic{display:block;width:min(150px,38vw);aspect-ratio:1;object-fit:cover;border-radius:50%;margin:22px auto 0;border:3px solid #D9B26A;box-shadow:0 0 28px rgba(230,196,131,.45);opacity:0;animation:gLogo 1s .3s ease forwards}
#gate .gt{position:relative;margin:26px 0 0;font-family:var(--af,serif);font-size:1.12rem;line-height:1.9;color:#F7EBD0}
#gate[lang=tr] .gp{font-family:var(--uf,sans-serif)}#gate[lang=tr] h1,#gate[lang=tr] .ghi{font-family:var(--uf,sans-serif);font-weight:700}
#gate[lang=tr] .gt{font-family:var(--uf,sans-serif);font-size:1.05rem;line-height:1.7}
#gate .gln{display:block;margin-bottom:.35em}#gate .ghi{color:#D9B26A;font-family:var(--hf,serif);font-size:1.3em}
#gate .gwd{display:inline-block;opacity:0;filter:blur(6px);transform:translateY(6px);animation:gW .55s ease forwards}
#gate .ggo{margin-top:24px;min-width:150px;opacity:0;animation:gW .6s ease forwards}
@keyframes gIn{from{opacity:0}}@keyframes gOut{to{opacity:0;transform:scale(1.03)}}@keyframes gDraw{to{stroke-dashoffset:0}}
@keyframes gLogo{from{opacity:0;transform:scale(.85)}to{opacity:1;transform:none}}@keyframes gW{to{opacity:1;filter:none;transform:none}}
@media (prefers-reduced-motion:reduce){#gate,#gate *{animation-duration:.01s!important;animation-delay:0s!important}}</style>"""

JS = r"""<script>(function(){var FN=%(fn)s,U=%(u)s,TT=%(t)s,PL=%(pl)s,LT='tvh_t',d=document.documentElement,pre='',TK='',L=PL;
try{var q=new URL(location.href),hm=/(?:^#|&)c=([^&]{1,24})/.exec(q.hash);pre=hm?decodeURIComponent(hm[1]):(q.searchParams.get('c')||'').slice(0,20);if(pre){q.searchParams.delete('c');history.replaceState(null,'',q.pathname+q.search)}}catch(e){}
function post(o){return fetch(FN,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(o),cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'}).then(function(r){if(r.status>=500)throw 0;return r.json()})}
try{localStorage.removeItem('tvh_w');localStorage.removeItem('tvh_d')}catch(e){}
try{TK=localStorage.getItem(LT)||''}catch(e){}
function drop(){try{localStorage.removeItem(LT)}catch(e){}TK=''}
if(TK&&!pre){post({action:'session',token:TK}).then(function(R){if(R&&R.revoked){drop();location.reload()}}).catch(function(){});return}
d.classList.add('gated');
try{if(PL==='ar'&&/^tr/i.test(navigator.language||''))L='tr'}catch(e){}
var AC=null;function ac(){if(!AC){try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}}return AC}
function voice(url){if(!url)return Promise.resolve(null);return fetch(url,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'}).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()})
 .then(function(m){var X=ac();if(!X)throw 0;return new Promise(function(ok,no){X.decodeAudioData(m,ok,no)})})}
function say(buf){var X=ac();if(!X||!buf)return;var go=function(){var s=X.createBufferSource();s.buffer=buf;s.connect(X.destination);s.start(X.currentTime+.05)};
 if(X.state==='running'){go();return}X.resume().then(function(){if(X.state==='running')go()}).catch(function(){});
 setTimeout(function(){if(X.state!=='running'){var u=function(){document.removeEventListener('pointerdown',u,true);X.resume().then(go)};document.addEventListener('pointerdown',u,true)}},250)}
function fw(g){if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;var cv=g.querySelector('canvas'),r=Math.min(2,devicePixelRatio||1),Wd=innerWidth,Ht=innerHeight;cv.width=Wd*r;cv.height=Ht*r;var x=cv.getContext('2d');x.scale(r,r);
 var C=['#E6C483','#F6EBD2','#D9B26A','#8FD1BE','#F2D7A0'],sm=Wd<600,B=[],P=[],M=[],R=Math.random;
 var plan=[[.1,0],[.6,1],[1.1,2],[1.7,0],[2.3,3],[3.0,1],[3.5,2],[4.2,0],[4.9,3],[5.5,1],[6.3,4],[6.35,4],[6.45,4]];
 plan.forEach(function(q,i){var fin=i>=10;B.push({t:q[0],k:q[1],x:Wd*(fin?[.3,.7,.5][i-10]:.15+.7*R()),y:Ht*(fin?[.22,.22,.14][i-10]:.12+.28*R()),c:C[i*3-Math.floor(i*3/5)*5],d:0})});
 function burst(b){var n=sm?62:90,k=b.k;for(var i=0;i<n;i++){var a=k==1?i/n*6.283:R()*6.283,v=k==1?3.8:(k==2?1.2+R()*2.6:1.6+R()*3.8),c=(k==3&&i*2>n)?'#8FD1BE':(R()<.75?b.c:C[Math.floor(R()*5)]);
  P.push({x:b.x,y:b.y,px:b.x,py:b.y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,c:c,t:b.s,l:(k==2?2.6:1.5)+R()*.9,g:k==2?.025:.045,dr:k==2?.985:.972,w:k==2?1.6:2.3})}
  for(var j=0;j<(sm?8:14);j++)M.push({x:b.x+(R()-.5)*120,y:b.y+(R()-.5)*80,vy:.15+R()*.35,t:b.s,l:4+R()*3,r:.6+R()*1.2})}
 var t0=performance.now();(function f(now){var s=(now-t0)/1000;if(!g.isConnected)return;x.clearRect(0,0,Wd,Ht);x.globalCompositeOperation='lighter';
 B.forEach(function(b){var k=(s-b.t)/.6;if(k<0)return;if(k<1){var e=1-(1-k)*(1-k),yy=Ht+10-(Ht+10-b.y)*e,xx=b.x+(1-e)*18*Math.sin(b.t*7);x.globalAlpha=.9;x.fillStyle=b.c;x.beginPath();x.arc(xx,yy,1.9,0,7);x.fill();x.globalAlpha=.18;x.fillRect(xx-.9,yy,1.8,46);if(R()<.5){x.globalAlpha=.5;x.fillRect(xx+(R()-.5)*4,yy+10+R()*20,1.2,1.2)}}
  else if(!b.d){b.d=1;b.s=s;burst(b);x.globalAlpha=.35;var gr=x.createRadialGradient(b.x,b.y,0,b.x,b.y,70);gr.addColorStop(0,'rgba(246,235,210,.9)');gr.addColorStop(1,'rgba(246,235,210,0)');x.fillStyle=gr;x.fillRect(b.x-70,b.y-70,140,140)}});
 P.forEach(function(p){var age=s-p.t,al=1-age/p.l;if(al<=0)return;p.px=p.x;p.py=p.y;p.x+=p.vx;p.y+=p.vy;p.vx*=p.dr;p.vy=p.vy*p.dr+p.g;
  if(al<.35&&R()<.5)return;x.globalAlpha=Math.min(1,al*1.3);x.strokeStyle=p.c;x.lineWidth=p.w;x.beginPath();x.moveTo(p.px,p.py);x.lineTo(p.x,p.y);x.stroke();x.fillStyle=p.c;x.fillRect(p.x-1,p.y-1,2,2)});
 M.forEach(function(m){var age=s-m.t,al=Math.min(1,age*2)*(1-age/m.l);if(al<=0)return;m.y-=m.vy;x.globalAlpha=al*.55;x.fillStyle='#E6C483';x.beginPath();x.arc(m.x+Math.sin(age*1.7+m.r*9)*6,m.y,m.r,0,7);x.fill()});
 P=P.filter(function(p){return s-p.t<p.l});x.globalCompositeOperation='source-over';
 if(s<14)requestAnimationFrame(f);else x.clearRect(0,0,Wd,Ht)})(t0)}
document.addEventListener('DOMContentLoaded',function(){var g=document.createElement('div');g.id='gate';g.setAttribute('role','dialog');g.setAttribute('aria-modal','true');
g.innerHTML='<canvas aria-hidden="true"></canvas><button type="button" class="glang"></button><div class="gin"><svg viewBox="0 0 360 520" aria-hidden="true"><path d="M10 520V215C10 120 85 52 180 10C275 52 350 120 350 215V520"/><path class="i" d="M30 520V222C30 136 96 74 180 34C264 74 330 136 330 222V520"/></svg><img class="glogo" alt="" src="'+U+'media/logo.webp"><div class="gask"><h1></h1><p class="gp"></p><form autocomplete="off"><input name="c" inputmode="text" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false" maxlength="20" placeholder="XXXX-XXXX-XXXX"><button type="submit"></button></form><p class="gerr" aria-live="polite"></p></div><div class="ghello" hidden><p class="gt"></p><button class="ggo" type="button"></button></div></div>';
document.body.appendChild(g);var f=g.querySelector('form'),i=f.elements.c,er=g.querySelector('.gerr'),bt=f.querySelector('button'),go=g.querySelector('.ggo'),busy=0,lb=g.querySelector('.glang');
function setL(l){L=l;var T=TT[l];g.lang=l;g.dir=l==='ar'?'rtl':'ltr';g.querySelector('h1').textContent=T.title;g.querySelector('.gp').textContent=T.prompt;bt.textContent=T.b;go.textContent=T.go;er.textContent='';
 var o=l==='ar'?'tr':'ar';lb.textContent=o==='tr'?'Türkçe':'العربية';lb.lang=o}
lb.addEventListener('click',function(){setL(L==='ar'?'tr':'ar')});setL(L);
i.value=pre;setTimeout(function(){(pre?bt:i).focus({preventScroll:true})},1800);
function open(){if(L!==PL){try{var root=new URL(U,location.href).pathname,p=location.pathname,rel=p.slice(root.length);location.href=L==='tr'?root+'tr/'+rel:root+rel.replace(/^tr\//,'');return}catch(e){}}
 d.classList.remove('gated');g.classList.add('out');setTimeout(function(){g.remove()},600)}
go.addEventListener('click',open);
function hello(n,buf,sx,M,I){var T=TT[L],F=sx==='f',p=g.querySelector('.gt'),W2=[],k=0;if(I){var im=document.createElement('img');im.className='gpic';im.alt='';im.src=I;p.parentNode.insertBefore(im,p)}if(L==='ar')n=n.replace(/^أبو /,'أبا ');go.textContent=(F&&T.goF)||T.go;
 (typeof M==='string'&&(M=M.split(/\n+/).filter(Boolean)),M&&M.length?M:[((F&&T.hiF)||T.hi).replace('{n}',function(){return n}),(F&&T.bodyF)||T.body,T.ask]).forEach(function(s,li){var l=document.createElement('span');l.className='gln'+(li?'':' ghi');s.split(' ').forEach(function(w){var sp=document.createElement('span');sp.className='gwd';sp.textContent=w;W2.push(sp);l.appendChild(sp);l.appendChild(document.createTextNode(' '))});p.appendChild(l)});
 var st=buf?Math.max(.12,buf.duration*.9/W2.length):.14,t0=buf?.2:.5;W2.forEach(function(sp,j){sp.style.animationDelay=(t0+j*st).toFixed(2)+'s'});
 go.style.animationDelay=(t0+W2.length*st+.4).toFixed(2)+'s';g.querySelector('.gask').hidden=true;lb.hidden=true;g.querySelector('.ghello').hidden=false;g.classList.add('glow');fw(g);say(buf);setTimeout(function(){go.focus({preventScroll:true})},300)}
i.addEventListener('input',function(){var v=i.value.replace(/[^0-9A-Za-z٠-٩۰-۹]/g,'').toUpperCase().slice(0,12);i.value=v.replace(/(.{4})(?=.)/g,'$1-')});
f.addEventListener('submit',function(e){e.preventDefault();if(busy)return;er.textContent='';var c=(i.value||'').replace(/[٠-٩]/g,function(x){return x.charCodeAt(0)-1632}).replace(/[۰-۹]/g,function(x){return x.charCodeAt(0)-1776}).replace(/[^0-9A-Za-z]/g,'').toUpperCase(),T=TT[L];
if(c.length!==12){er.textContent=T.e;i.select();return}busy=1;bt.disabled=true;var X=ac();if(X&&X.state!=='running')X.resume().catch(function(){});
var cap=function(q){return Promise.race([q,new Promise(function(r){setTimeout(function(){r(null)},5000)})])};
post({action:'claim',code:c,token:TK||null}).then(function(R){if(!R||!R.ok)throw (R&&R.limited)?'l':((R&&R.full)?'u':((R&&R.busy)?0:'e'));
 TK=R.token;try{localStorage.setItem(LT,TK)}catch(e){}var P=R.p||{};
 return cap(voice(P.audio&&P.audio[L]).catch(function(){return null})).then(function(b){return{p:P,b:b}})})
.then(function(o){var P=o.p,N=P.name||{};hello(N[L]||N.ar||'',o.b,P.g,P.m&&(P.m[L]||P.m.ar),P.photo||null)},function(x){er.textContent=x==='u'?TT[L].u:(x==='l'?TT[L].l:(x==='e'?TT[L].e:TT[L].n));i.select()}).then(function(){busy=0;bt.disabled=false})})})})();</script>"""


def tags(lang, u):
    """Head tags for a page; u = path from the page up to the site root of this language's media."""
    if not GATE.get('on'):
        return ''
    fn = os.environ.get('GATE_FN') or GATE.get('fn')
    if not fn:
        raise SystemExit('gate.json needs "fn": the full address of the welcome function (the gate is on but has no server).')
    js = JS % dict(fn=json.dumps(fn), u=json.dumps(u), t=json.dumps(T, ensure_ascii=False), pl=json.dumps(lang))
    return START + CSS + js + END


def strip_if_free(path, html):
    """Pages that must stay public lose the gate."""
    if path.endswith(FREE) and START in html:
        a, b = html.index(START), html.index(END) + len(END)
        return html[:a] + html[b:]
    return html
