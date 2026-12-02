# -*- coding: utf-8 -*-
"""Entry gate with a personal welcome: the site (and the app, which shows the site) asks for a code.
Each code works once. The browser derives an id and a key from the code (PBKDF2), asks the server
(Supabase function claim_welcome) to claim the id, and gets back the encrypted name only on the first
claim (or again from the same browser). The site files hold no codes, no hashes and no names.

- Turn off:      set "on": false in gate.json, then build.
- New codes:     python3 src/tools/welcome_keys.py NAMES.txt PRIVATE_DIR, then run the SQL it writes.
- Reset a code:  update welcome_codes set used_at=null, device=null, device2=null, tries=0 where kid='…' (kid is in PRIVATE_DIR).
- Revoke a code: delete from welcome_codes where kid='…'.

Content pages are still public on GitHub, so the gate keeps ordinary visitors out; it is not full protection.
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(ROOT, 'gate.json')
GATE = json.load(open(_P, encoding='utf-8')) if os.path.exists(_P) else {'on': False}
FREE = ('privacy.html', '404.html')   # stay public: the store listing links to the privacy policy
START, END = '<!--gate-->', '<!--/gate-->'

T = dict(
    ar=dict(title='أهلًا بك', prompt='اكتب رقم الدخول الخاص بك.', b='دخول', e='الرقم غير صحيح. تأكد منه وأعد المحاولة.',
            u='هذا الرقم استُعمل من قبل على جهاز آخر، وهو لمرة واحدة. اطلب رقمًا جديدًا من صاحب المشروع.',
            n='تعذّر الاتصال الآن. تأكد من الإنترنت وأعد المحاولة.',
            hi='بارك الله فيك يا {n}،', body='أنت من أوائل من كُتب لهم أن يدخلوا هذا المشروع، فاحرص أن تكون ممّن يبنونه.',
            ask='مشروعٌ نرجو من الله أن يجعله صرحًا يخدم المسلمين، ويترك لنا أثرًا في الأرض تنتفع به الأجيال.', go='ابدأ', sgo='حسنًا',
            # للمؤنث (g = 'f' في بيانات صاحبة الرقم)
            hiF='بارك الله فيكِ يا {n}،', bodyF='أنتِ من أوائل من كُتب لهم أن يدخلوا هذا المشروع، فاحرصي أن تكوني ممّن يبنونه.', goF='ابدئي'),
    tr=dict(title='Hoş geldin', prompt='Sana özel giriş numaranı yaz.', b='Giriş', e='Numara geçersiz. Kontrol edip tekrar dene.',
            u='Bu numara daha önce başka bir cihazda kullanıldı; tek kullanımlıktır. Proje sahibinden yeni bir numara iste.',
            n='Şu an bağlantı kurulamadı. İnternetini kontrol edip tekrar dene.',
            hi='Allah seni mübarek kılsın, {n}.', body='Bu projeye ilk girme nasibine erenlerdensin; onu inşa edenlerden olmaya gayret et.',
            ask="Allah'ın onu Müslümanlara hizmet eden sağlam bir yapı kılmasını ve bizden geriye, nesillerin faydalanacağı bir eser bırakmasını umuyoruz.", go='Başla', sgo='Tamam'),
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

JS = r"""<script>(function(){var A=%(api)s,AK=%(anon)s,WS=%(ws)s,IT=%(it)s,U=%(u)s,TT=%(t)s,PL=%(pl)s,LW='tvh_w',LD='tvh_d',d=document.documentElement,pre='',W=null,DV='',L=PL;
try{var q=new URL(location.href);pre=(q.searchParams.get('c')||'').slice(0,20);if(pre){q.searchParams.delete('c');history.replaceState(null,'',q.pathname+q.search+q.hash)}}catch(e){}
var enc=new TextEncoder();function hx(b){return Array.prototype.map.call(new Uint8Array(b),function(x){return('0'+x.toString(16)).slice(-2)}).join('')}
function rnd(){return hx(crypto.getRandomValues(new Uint8Array(16)))}
try{W=JSON.parse(localStorage.getItem(LW)||'null')}catch(e){}
try{DV=localStorage.getItem(LD)||'';if(!DV){DV=rnd();localStorage.setItem(LD,DV)}}catch(e){DV=rnd()}
var SP=0;if(W&&W.k&&!pre)SP=1;else d.classList.add('gated');
if(!SP)try{if(PL==='ar'&&/^tr/i.test(navigator.language||''))L='tr'}catch(e){}
function b64(s){return Uint8Array.from(atob(s),function(c){return c.charCodeAt(0)})}
function der(c){return crypto.subtle.importKey('raw',enc.encode(c),'PBKDF2',false,['deriveBits']).then(function(km){return crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:enc.encode(WS+':v2'),iterations:IT},km,512)}).then(function(b){return{kid:hx(b.slice(32,48)),raw:b.slice(0,32)}})}
function claim(D){return fetch(A+'/rest/v1/rpc/claim_welcome',{method:'POST',headers:AK.indexOf('sb_')?{'apikey':AK,'Authorization':'Bearer '+AK,'Content-Type':'application/json'}:{'apikey':AK,'Content-Type':'application/json'},body:JSON.stringify({p_kid:D.kid,p_dev:DV})}).then(function(r){if(!r.ok)throw 0;return r.json()})}
function key(D){return crypto.subtle.importKey('raw',D.raw,{name:'AES-GCM'},false,['decrypt'])}
function dec(D,R){return key(D).then(function(k){return crypto.subtle.decrypt({name:'AES-GCM',iv:b64(R.iv)},k,b64(R.ct))}).then(function(p){return JSON.parse(new TextDecoder().decode(p))})}
function hd(){return AK.indexOf('sb_')?{'apikey':AK,'Authorization':'Bearer '+AK,'Content-Type':'application/json'}:{'apikey':AK,'Content-Type':'application/json'}}
var SK='tvh_sc',SS='tvh_ss';function sset(o){try{localStorage.setItem(SK,String(Date.now()-(o||0)))}catch(e){}}
function chk(){var t=0;try{t=+localStorage.getItem(SK)||0}catch(e){}if(Math.abs(Date.now()-t)<36e5)return Promise.resolve(null);
 return fetch(A+'/rest/v1/rpc/get_surprise',{method:'POST',headers:hd(),body:JSON.stringify({p_kid:W.k})}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(S){var sn='';try{sn=localStorage.getItem(SS)||''}catch(e){}if(!S||!S.id||S.id===sn||!Array.isArray(S.ar)||!S.ar.length){sset();return null}if(S.tr&&!(Array.isArray(S.tr)&&S.tr.length))S.tr=null;return S}).catch(function(){sset(3e6);return null})}
function ack(id){try{localStorage.setItem(SS,id)}catch(e){}fetch(A+'/rest/v1/rpc/ack_surprise',{method:'POST',keepalive:true,headers:hd(),body:JSON.stringify({p_kid:W.k,p_id:id})}).then(function(r){if(r.ok)sset()}).catch(function(){})}
function mdec(f,mk){return fetch(U+'media/s/'+f).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()}).then(function(b){return crypto.subtle.importKey('raw',b64(mk),{name:'AES-GCM'},false,['decrypt']).then(function(k){return crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12))})})}
var AC=null;function ac(){if(!AC){try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}}return AC}
function voice(D,l){var a=new Uint8Array(37);a.set(new Uint8Array(D.raw));a.set(enc.encode('audio'),32);
 return crypto.subtle.digest('SHA-256',a).then(function(h){return fetch(U+'media/w/'+hx(h).slice(0,24)+'-'+l+'.bin')}).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()})
 .then(function(b){return key(D).then(function(k){return crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12))})})
 .then(function(m){var X=ac();if(!X)throw 0;return new Promise(function(ok,no){X.decodeAudioData(m,ok,no)})})}
function photo(D){var a=new Uint8Array(37);a.set(new Uint8Array(D.raw));a.set(enc.encode('audio'),32);
 return crypto.subtle.digest('SHA-256',a).then(function(h){return fetch(U+'media/w/'+hx(h).slice(0,24)+'-img.bin')}).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()})
 .then(function(b){return key(D).then(function(k){return crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12))})})
 .then(function(m){return URL.createObjectURL(new Blob([m],{type:'image/jpeg'}))})}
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
function boot(S){var g=document.createElement('div');g.id='gate';g.setAttribute('role','dialog');g.setAttribute('aria-modal','true');
g.innerHTML='<canvas aria-hidden="true"></canvas><button type="button" class="glang"></button><div class="gin"><svg viewBox="0 0 360 520" aria-hidden="true"><path d="M10 520V215C10 120 85 52 180 10C275 52 350 120 350 215V520"/><path class="i" d="M30 520V222C30 136 96 74 180 34C264 74 330 136 330 222V520"/></svg><img class="glogo" alt="" src="'+U+'media/logo.webp"><div class="gask"><h1></h1><p class="gp"></p><form autocomplete="off"><input name="c" inputmode="numeric" autocomplete="off" spellcheck="false" placeholder="12345678"><button type="submit"></button></form><p class="gerr" aria-live="polite"></p></div><div class="ghello" hidden><p class="gt"></p><button class="ggo" type="button"></button></div></div>';
document.body.appendChild(g);var f=g.querySelector('form'),i=f.elements.c,er=g.querySelector('.gerr'),bt=f.querySelector('button'),go=g.querySelector('.ggo'),busy=0,lb=g.querySelector('.glang');
function setL(l){L=l;var T=TT[l];g.lang=l;g.dir=l==='ar'?'rtl':'ltr';g.querySelector('h1').textContent=T.title;g.querySelector('.gp').textContent=T.prompt;bt.textContent=T.b;go.textContent=T.go;er.textContent='';
 var o=l==='ar'?'tr':'ar';lb.textContent=o==='tr'?'Türkçe':'العربية';lb.lang=o}
lb.addEventListener('click',function(){setL(L==='ar'?'tr':'ar')});setL(L);
i.value=pre;setTimeout(function(){(pre?bt:i).focus({preventScroll:true})},1800);
function open(){if(L!==PL){try{var root=new URL(U,location.href).pathname,p=location.pathname,rel=p.slice(root.length);location.href=L==='tr'?root+'tr/'+rel:root+rel.replace(/^tr\//,'');return}catch(e){}}
 d.classList.remove('gated');g.classList.add('out');setTimeout(function(){g.remove()},600)}
go.addEventListener('click',open);
function hello(n,buf,sx,M,I){var T=TT[L],F=sx==='f',p=g.querySelector('.gt'),W2=[],k=0;if(I){var im=document.createElement('img');im.className='gpic';im.alt='';im.src=I;p.parentNode.insertBefore(im,p)}if(L==='ar')n=n.replace(/^أبو /,'أبا ');go.textContent=(F&&T.goF)||T.go;
 (M&&M.length?M:[((F&&T.hiF)||T.hi).replace('{n}',n),(F&&T.bodyF)||T.body,T.ask]).forEach(function(s,li){var l=document.createElement('span');l.className='gln'+(li?'':' ghi');s.split(' ').forEach(function(w){var sp=document.createElement('span');sp.className='gwd';sp.textContent=w;W2.push(sp);l.appendChild(sp);l.appendChild(document.createTextNode(' '))});p.appendChild(l)});
 var st=buf?Math.max(.12,buf.duration*.9/W2.length):.14,t0=buf?.2:.5;W2.forEach(function(sp,j){sp.style.animationDelay=(t0+j*st).toFixed(2)+'s'});
 go.style.animationDelay=(t0+W2.length*st+.4).toFixed(2)+'s';g.querySelector('.gask').hidden=true;lb.hidden=true;g.querySelector('.ghello').hidden=false;g.classList.add('glow');fw(g);say(buf);setTimeout(function(){go.focus({preventScroll:true})},300)}
f.addEventListener('submit',function(e){e.preventDefault();if(busy)return;er.textContent='';var c=(i.value||'').replace(/[\u0660-\u0669]/g,function(x){return x.charCodeAt(0)-1632}).replace(/[\u06f0-\u06f9]/g,function(x){return x.charCodeAt(0)-1776}).replace(/[^0-9]/g,''),T=TT[L];
if(c.length!==8){er.textContent=T.e;i.select();return}busy=1;bt.disabled=true;var X=ac();if(X&&X.state!=='running')X.resume().catch(function(){});
der(c).then(function(D){var vp=voice(D,L).catch(function(){return null});
 var np=(W&&W.k===D.kid&&W.n)?Promise.resolve(W.n):claim(D).then(function(R){if(R&&R.ok)return dec(D,R).then(function(n){W={k:D.kid,n:n};try{localStorage.setItem(LW,JSON.stringify(W))}catch(e){}return n});throw (R&&R.used)?'u':((R&&R.busy)?0:'e')});
 var cap=function(q){return Promise.race([q,new Promise(function(r){setTimeout(function(){r(null)},5000)})])};
 return np.then(function(n){return Promise.all([cap(vp),n.p?cap(photo(D).catch(function(){return null})):null]).then(function(r){return{n:n,b:r[0],i:r[1]}})})})
.then(function(o){hello(o.n[L]||o.n.ar,o.b,o.n.g,o.n.m&&(o.n.m[L]||o.n.m.ar),o.i)},function(x){er.textContent=x==='u'?TT[L].u:(x==='e'?TT[L].e:TT[L].n);i.select()}).then(function(){busy=0;bt.disabled=false})})
function show(S){var n=(W&&W.n)||{},T=TT[L],nm=n[L]||n.ar||'',ln=(S[L]||S.ar||[]).map(String),au=S.aud&&(S.aud[L]||S.aud.ar),mk=typeof S.mk==='string'?S.mk:'';if(L==='ar')nm=nm.replace(/^أبو /,'أبا ');
 if(!S[L]){g.lang='ar';g.dir='rtl'}d.classList.add('gated');g.querySelector('.gask').hidden=true;lb.hidden=true;
 ln=ln.map(function(s){return s.replace('{n}',nm)});
 var vp=(au&&mk)?mdec(au,mk).then(function(m){var X=ac();if(!X)throw 0;return new Promise(function(ok,no){X.decodeAudioData(m,ok,no)})}).catch(function(){return null}):Promise.resolve(null);
 var ip=(S.img&&mk)?mdec(S.img,mk).then(function(m){return URL.createObjectURL(new Blob([m],{type:'image/jpeg'}))}).catch(function(){return null}):Promise.resolve(null);
 var cap=function(q){return Promise.race([q,new Promise(function(r){setTimeout(function(){r(null)},5000)})])};
 Promise.all([cap(vp),cap(ip)]).then(function(r){try{hello(nm,r[0],n.g,ln,r[1]);go.textContent=T.sgo||T.go;go.addEventListener('click',function(){ack(S.id)})}catch(e){d.classList.remove('gated');g.remove()}})}
if(S){try{show(S)}catch(e){d.classList.remove('gated');g.remove()}}}
document.addEventListener('DOMContentLoaded',function(){if(!SP){boot();return}chk().then(function(S){if(S)boot(S)})})})();</script>"""


def tags(lang, u):
    """Head tags for a page; u = path from the page up to the site root of this language's media."""
    if not GATE.get('on'):
        return ''
    js = JS % dict(api=json.dumps(GATE['api']), anon=json.dumps(GATE['anon']), ws=json.dumps(GATE['wsalt']),
                   it=json.dumps(GATE.get('iter', 60000)), u=json.dumps(u), t=json.dumps(T, ensure_ascii=False), pl=json.dumps(lang))
    return START + CSS + js + END


def strip_if_free(path, html):
    """Pages that must stay public lose the gate."""
    if path.endswith(FREE) and START in html:
        a, b = html.index(START), html.index(END) + len(END)
        return html[:a] + html[b:]
    return html
