// يولّد queries.json (200 عربي + 200 تركي) بمولّد عشوائي مبذور (البذرة ثابتة) من ملفات الباحث المقسّمة.
import fs from "node:fs";
import { cfg, loadCore, loadData } from "./common.mjs";
const C = loadCore();
const D = loadData();
const ar = D.ar, tr = D.tr;
let seed=20261201; const rnd=()=>{seed=(seed*1664525+1013904223)>>>0; return seed/4294967296;};
const pick=(a)=>a[Math.floor(rnd()*a.length)];
const TASH=/[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]/g;
function build(lang, docs){
  const norm = lang==="ar"?C.normAr:C.normTr;
  const plain = (s)=>norm(s).split(/\s+/).filter(x=>x.length>1);       // تطبيع بلا تجذير
  const dtok = new Map(docs.map(d=>[d.id, plain(d.hadith_text||"")]));
  const ttok = new Map(docs.map(d=>[d.id, plain(d.title||"")]));
  const containsSeq=(arr,seq)=>{ outer: for(let i=0;i+seq.length<=arr.length;i++){ for(let j=0;j<seq.length;j++) if(arr[i+j]!==seq[j]) continue outer; return true;} return false; };
  const accept=(seq,field)=>docs.filter(d=>containsSeq((field==="title"?ttok:dtok).get(d.id),seq)).map(d=>d.id);
  const used=new Set(); const out=[];
  const rawWords=(d,f)=>(d[f]||"").split(/\s+/).filter(Boolean);
  const take=(n)=>{ let g=0; while(g++<5000){ const d=pick(docs); if(used.has(d.id)) continue; const w=rawWords(d,"hadith_text"); if(w.length>=n+3){ used.add(d.id); return [d,w]; } } throw 0; };
  const add=(cat,q,d,seq,field)=>{ const acc=new Set([d.id, ...(seq?accept(seq,field||"hadith_text"):[])]); out.push({cat,q,src:d.id,accept:[...acc]}); };
  const strip = lang==="ar"? (s=>s.replace(TASH,"")) : (s=>s);
  for(let i=0;i<60;i++){ const [d,w]=take(6); const s=1+Math.floor(rnd()*(w.length-5)); const ws=w.slice(s,s+4); add("exact4",strip(ws.join(" ")),d,plain(ws.join(" "))); }
  for(let i=0;i<20;i++){ const [d,w]=take(6); const s=1+Math.floor(rnd()*(w.length-5)); const ws=w.slice(s,s+4); const q=lang==="ar"?ws.join(" "):ws.join(" ").toLocaleUpperCase("tr"); add("exact4_"+(lang==="ar"?"tashkeel":"CAPS"),q,d,plain(ws.join(" "))); }
  for(let i=0;i<30;i++){ const [d,w]=take(6); const s=1+Math.floor(rnd()*(w.length-4)); const ws=w.slice(s,s+2); add("two_words",strip(ws.join(" ")),d,plain(ws.join(" "))); }
  for(let i=0;i<30;i++){ const [d,w]=take(8); const s=1+Math.floor(rnd()*(w.length-6)); const ws=w.slice(s,s+5); ws.splice(1+Math.floor(rnd()*3),1); add("dropped_word",strip(ws.join(" ")),d,null); }
  for(let i=0;i<20;i++){ const [d,w]=take(6); const s=1+Math.floor(rnd()*(w.length-5)); let ws=w.slice(s,s+4).map(strip);
    if(lang==="ar"){ ws[0]=ws[0].startsWith("ال")? ws[0].slice(2) : "ال"+ws[0]; ws[1]= (rnd()<.5?"و":"ف")+ws[1]; } else { ws=ws.map((x,k)=>k<2&&x.length>5?x.slice(0,x.length-2):x); }
    add("morph_variant",ws.join(" "),d,null); }
  for(let i=0;i<20;i++){ let g=0,d,tw; while(g++<5000){ d=pick(docs); tw=rawWords(d,"title"); if(!used.has("t"+d.id)&&tw.length>=4) break; } used.add("t"+d.id); const s=Math.floor(rnd()*(tw.length-2)); const ws=tw.slice(s,s+3); add("title3",strip(ws.join(" ")),d,plain(ws.join(" ")),"title"); }
  for(let i=0;i<20;i++){ const [d,w]=take(6); const s=1+Math.floor(rnd()*(w.length-5)); const ws=w.slice(s,s+4).reverse(); const seq=plain(ws.join(" ")); if(accept(seq).length){ i--; continue; } out.push({cat:"negative",q:strip(ws.join(" ")),src:null,accept:[]}); }
  return out;
}
const Q={ar:build("ar",ar), tr:build("tr",tr)};
fs.writeFileSync(cfg.queries,JSON.stringify(Q,null,1)); console.log("كُتب:",cfg.queries);
for(const k of ["ar","tr"]){ const c={}; Q[k].forEach(x=>c[x.cat]=(c[x.cat]||0)+1); console.log(k,Q[k].length,JSON.stringify(c)); }
console.log(Q.ar.filter((x,i)=>i%25==0).map(x=>x.cat+" | "+x.q).join("\n"));
console.log(Q.tr.filter((x,i)=>i%25==0).map(x=>x.cat+" | "+x.q).join("\n"));
