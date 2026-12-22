/* وتواصوا بالحق · offline support.
   Every published file has a short fingerprint of its content (REV, written by the build). A saved copy is kept
   under its fingerprint, so:
   - a new publish downloads only the files that actually changed; unchanged files stay saved as they are;
   - copies of two publishes never get mixed: each page, style and script is served in the exact version of this publish.
   What is saved when, so the student's own pages are never slowed down:
   - on install: only the small shell (CORE): styles, scripts, the logo and the two home pages;
   - every page is saved the moment it is opened (saved copy first afterwards: instant, and works without internet);
   - a few seconds after a page has loaded, the page asks for the rest of the library in ITS language to be saved
     quietly in the background, one file at a time, paused while the student moves between pages, and skipped on
     data-saver or a 2G connection. The other language is saved only when the student opens it.
   - hadith encyclopedia data (large, versioned file names) is kept across publishes and downloaded only when the
     encyclopedia is opened.
   Videos are never saved (too large). */
const VERSION = 'c45c9d9baba7';
const REV = {
"assets/SOLAR-LICENSE.txt": "5ba0448222",
"assets/arch.svg": "b4ecf97255",
"assets/deck-ar.css": "449269d40d",
"assets/deck-tr.css": "49bdfa1750",
"assets/divider.svg": "6359d764c7",
"assets/fonts.css": "7c925c5b2c",
"assets/fonts/OFL.txt": "1833b55414",
"assets/fonts/amiri-arabic-400-normal.woff2": "9abf8a10b4",
"assets/fonts/amiri-arabic-700-normal.woff2": "c775d9f8c3",
"assets/fonts/amiri-latin-400-normal.woff2": "d600850a2b",
"assets/fonts/amiri-latin-700-normal.woff2": "f53eb332ac",
"assets/fonts/amiri-latin-ext-400-normal.woff2": "199be132b6",
"assets/fonts/amiri-latin-ext-700-normal.woff2": "caca5182eb",
"assets/fonts/amiri-quran-arabic-400-normal.woff2": "35f4f02bbd",
"assets/fonts/eb-garamond-latin-ext-wght-normal.woff2": "f8d3fa06e2",
"assets/fonts/eb-garamond-latin-wght-normal.woff2": "8860338416",
"assets/fonts/ibm-plex-sans-arabic-latin-400-normal.woff2": "9ed8dcb02e",
"assets/fonts/ibm-plex-sans-arabic-latin-600-normal.woff2": "63f4757271",
"assets/fonts/ibm-plex-sans-arabic-latin-700-normal.woff2": "ae2d59f91e",
"assets/fonts/ibm-plex-sans-arabic-latin-ext-400-normal.woff2": "1935fa1a33",
"assets/fonts/ibm-plex-sans-arabic-latin-ext-600-normal.woff2": "0f7c03bb52",
"assets/fonts/ibm-plex-sans-arabic-latin-ext-700-normal.woff2": "ab0b958427",
"assets/fonts/markazi-text-arabic-wght-normal.woff2": "5e875d6141",
"assets/fonts/markazi-text-latin-ext-wght-normal.woff2": "53ca6d45e7",
"assets/fonts/markazi-text-latin-wght-normal.woff2": "d2bf11fc30",
"assets/fonts/noto-naskh-arabic-arabic-wght-normal.woff2": "2a10d33e1f",
"assets/fonts/noto-naskh-arabic-latin-ext-wght-normal.woff2": "3d7795251b",
"assets/fonts/noto-naskh-arabic-latin-wght-normal.woff2": "2a30d48ddf",
"assets/fonts/noto-sans-arabic-arabic-wght-normal.woff2": "ce85091f02",
"assets/fonts/noto-sans-arabic-latin-ext-wght-normal.woff2": "27fe6458d5",
"assets/fonts/noto-sans-arabic-latin-wght-normal.woff2": "fed070abc9",
"assets/fonts/readex-pro-arabic-wght-normal.woff2": "b5815b71c4",
"assets/fonts/readex-pro-latin-ext-wght-normal.woff2": "5145634444",
"assets/fonts/readex-pro-latin-wght-normal.woff2": "7074eeb987",
"assets/fonts/source-serif-4-latin-ext-wght-normal.woff2": "d10ccbbd0d",
"assets/fonts/source-serif-4-latin-wght-normal.woff2": "382475f382",
"assets/frieze.svg": "91c1e6d58f",
"assets/hadith-core.js": "acf0c7f4b9",
"assets/hadith-day-ar.jpg": "5b703062b5",
"assets/hadith-day-tr.jpg": "8d68965153",
"assets/hadith-engine.js": "4304923ba5",
"assets/hadith-worker.js": "eb31d371d1",
"assets/hadith.js": "8f3c92691c",
"assets/home/cov-fiqh.jpg": "fecc2a702b",
"assets/home/cov-haqiqa.jpg": "2a88923025",
"assets/home/cov-kabair.jpg": "4e0cfa693f",
"assets/home/cov-kitab.jpg": "2eaec8fff8",
"assets/home/cov-riyad.jpg": "4688655010",
"assets/home/cov-usul.jpg": "1ff759c1ad",
"assets/home/cov-wajiz.jpg": "ea7e3cfd4f",
"assets/home/hero.jpg": "d64251bd6c",
"assets/home/task.jpg": "8e03472d15",
"assets/lessons/c-1.jpg": "2bcc9dbd64",
"assets/lessons/c-101.jpg": "2cbbcf6a95",
"assets/lessons/c-102.jpg": "d027dc6d37",
"assets/lessons/c-103.jpg": "c984cc2186",
"assets/lessons/c-104.jpg": "b1db58f0f9",
"assets/lessons/c-105.jpg": "a3754557aa",
"assets/lessons/c-106.jpg": "044dfee616",
"assets/lessons/c-107.jpg": "1b58edc70d",
"assets/lessons/c-2.jpg": "9c2af98bb5",
"assets/lessons/c-3.jpg": "3ca0545d6d",
"assets/site.css": "090d246957",
"assets/site.js": "ef7309bf98",
"assets/slides.css": "cf61976d14",
"assets/slides.js": "7ffcffdefd",
"assets/summary.css": "986564dc2b",
"cards.html": "54d217cdf0",
"credits.html": "9f9c89377e",
"data.js": "210307c2b1",
"f1/index.html": "52fff3fc75",
"f1/qa.html": "61f7683edf",
"f1/quiz.html": "c28c08788f",
"f1/sharh.html": "45943e71b7",
"f1/slides.html": "8012422176",
"f1/summary.html": "202c4a51ac",
"f1/text.html": "1c97b69d0a",
"f2/index.html": "a9a091b6d2",
"f2/qa.html": "7b0cb10afc",
"f2/quiz.html": "e70b404313",
"f2/sharh.html": "e366e933fa",
"f2/slides.html": "22bb244d2a",
"f2/summary.html": "3ebba2f501",
"f2/text.html": "c01f427f1a",
"f3/index.html": "a1287681fb",
"f3/qa.html": "6c14504f6b",
"f3/quiz.html": "4c3c22844b",
"f3/sharh.html": "6efe5ba2ca",
"f3/slides.html": "39bf9fc934",
"f3/summary.html": "c995d32cb5",
"f3/text.html": "6f06653056",
"f4/index.html": "5016b6b36b",
"f4/qa.html": "7621cfe590",
"f4/quiz.html": "665cfab4c7",
"f4/sharh.html": "81730bf0db",
"f4/slides.html": "1e5109c829",
"f4/summary.html": "397b8eef63",
"f4/text.html": "b09eef2336",
"f5/index.html": "c45508b481",
"f5/qa.html": "b53db5127a",
"f5/quiz.html": "57e1792cdd",
"f5/sharh.html": "ddaad327a8",
"f5/slides.html": "adf131339d",
"f5/summary.html": "8a305f7e14",
"f5/text.html": "2bcb1f813d",
"f6/index.html": "6cf6093f78",
"f6/qa.html": "74c460d8a6",
"f6/quiz.html": "85d808c7f8",
"f6/sharh.html": "557d73c8ea",
"f6/slides.html": "d7ae860078",
"f6/summary.html": "186591735d",
"f6/text.html": "cbb7321579",
"f7/index.html": "9bb652a8dd",
"f7/qa.html": "f98d24f91d",
"f7/quiz.html": "1804b8b1de",
"f7/sharh.html": "524522d736",
"f7/slides.html": "eb8c0689f8",
"f7/summary.html": "4573dbaee5",
"f7/text.html": "2eeba7968a",
"fiqh-muyassar.html": "b6e755af3f",
"hadith.html": "9f82235faa",
"index.html": "0c000edd52",
"l1/index.html": "52954b1013",
"l1/qa.html": "6bbe5e37c5",
"l1/quiz.html": "574a407e64",
"l1/slides.html": "fa22a8bd80",
"l1/summary.html": "7fd2ff23a4",
"l1/text.html": "e060271ba6",
"l2/index.html": "0f413e1550",
"l2/qa.html": "4636b349a8",
"l2/quiz.html": "a51f71c162",
"l2/slides.html": "4dd4f716dd",
"l2/summary.html": "2422aac92f",
"l2/text.html": "bb7a4fbc3b",
"l3/index.html": "84936b892f",
"l3/qa.html": "9089d159c0",
"l3/quiz.html": "6ed4897660",
"l3/slides.html": "21b6a087b2",
"l3/summary.html": "4ff41209c6",
"l3/text.html": "48f3cdefc8",
"la-ilaha.html": "1ae43fa34b",
"manifest.webmanifest": "25b3c56e15",
"map.html": "a65e9cea03",
"media/apple-touch-icon.png": "e6a4f4482a",
"media/icon-192.png": "d047f00db6",
"media/logo-160.webp": "8482e693e3",
"media/logo.webp": "bd0586acc2",
"media/poster-f1-tr.jpg": "ff7a2ffa53",
"media/poster-f1.jpg": "959513d582",
"media/poster-teaser.jpg": "8485d2c6b3",
"media/poster1-tr.jpg": "80522245fe",
"media/poster1.jpg": "29b769936b",
"privacy.html": "800012b34d",
"quiz-all.html": "033b616140",
"search.json": "59f3edd7b5",
"tasks.html": "88c5c9c022",
"tasks.json": "f328298cc8",
"tr/cards.html": "27f4942966",
"tr/credits.html": "8fc5be2560",
"tr/data_tr.js": "20fcf0c31f",
"tr/f1/index.html": "981cfe6915",
"tr/f1/qa.html": "e1fb20eebf",
"tr/f1/quiz.html": "78404a1574",
"tr/f1/sharh.html": "e0919054eb",
"tr/f1/slides.html": "f6ed73d8fd",
"tr/f1/summary.html": "91e4abce0d",
"tr/f1/text.html": "c74d59d47a",
"tr/f2/index.html": "650c02b0cd",
"tr/f2/qa.html": "148ed52f30",
"tr/f2/quiz.html": "533e5b8ced",
"tr/f2/sharh.html": "3c2e5c110e",
"tr/f2/slides.html": "8f5fd25daf",
"tr/f2/summary.html": "0b72a9fbe8",
"tr/f2/text.html": "1c1217ab90",
"tr/f3/index.html": "03e70445a3",
"tr/f3/qa.html": "37c88d94b1",
"tr/f3/quiz.html": "951ec1b89c",
"tr/f3/sharh.html": "00722af21a",
"tr/f3/slides.html": "114caca4f8",
"tr/f3/summary.html": "1e06711a77",
"tr/f3/text.html": "6ea3e96fab",
"tr/f4/index.html": "28d7995b07",
"tr/f4/qa.html": "8365fb0487",
"tr/f4/quiz.html": "9d896cb7bb",
"tr/f4/sharh.html": "b966d8b162",
"tr/f4/slides.html": "a353513e21",
"tr/f4/summary.html": "ee3a6a7f9f",
"tr/f4/text.html": "476b2f40a1",
"tr/f5/index.html": "3a6e27fbb0",
"tr/f5/qa.html": "71c5000c9b",
"tr/f5/quiz.html": "a7ccab013c",
"tr/f5/sharh.html": "bba86fd526",
"tr/f5/slides.html": "40a3225b41",
"tr/f5/summary.html": "88856a6c83",
"tr/f5/text.html": "540e870ee3",
"tr/f6/index.html": "d1f26968f2",
"tr/f6/qa.html": "6a5375d988",
"tr/f6/quiz.html": "583533e0f8",
"tr/f6/sharh.html": "6093d84812",
"tr/f6/slides.html": "f38f4f0ce8",
"tr/f6/summary.html": "56183f971c",
"tr/f6/text.html": "f202e59426",
"tr/f7/index.html": "e6142cde71",
"tr/f7/qa.html": "0a06cc2f47",
"tr/f7/quiz.html": "17c684477b",
"tr/f7/sharh.html": "22a2d4f608",
"tr/f7/slides.html": "b39993abfc",
"tr/f7/summary.html": "f322fcf4fd",
"tr/f7/text.html": "cdafab27a2",
"tr/fiqh-muyassar.html": "6cdd8bb337",
"tr/hadith.html": "ee3b61e274",
"tr/index.html": "d34ce568ed",
"tr/l1/index.html": "fe8c751e90",
"tr/l1/qa.html": "0cedb1ed24",
"tr/l1/quiz.html": "55cc10de0c",
"tr/l1/slides.html": "2c2e2c2883",
"tr/l1/summary.html": "999ae68f26",
"tr/l1/text.html": "9e350c82d8",
"tr/l2/index.html": "40fb4b9ae0",
"tr/l2/qa.html": "4e87fc296f",
"tr/l2/quiz.html": "0834fb1233",
"tr/l2/slides.html": "b8cdad7ef1",
"tr/l2/summary.html": "c7cbfc6d3e",
"tr/l2/text.html": "4d316830ec",
"tr/l3/index.html": "4cd8de9f8a",
"tr/l3/qa.html": "1440719e28",
"tr/l3/quiz.html": "708e141a18",
"tr/l3/slides.html": "046091f346",
"tr/l3/summary.html": "289ecdcb24",
"tr/l3/text.html": "89d073ddcd",
"tr/la-ilaha.html": "2c2805ccd1",
"tr/manifest.webmanifest": "3d5832dcb8",
"tr/map.html": "fff95037e3",
"tr/privacy.html": "f11c1d2de0",
"tr/quiz-all.html": "358bd26a74",
"tr/search.json": "e1c2db9ac7",
"tr/tasks.html": "ddd4cdf67f"
};
const CORE = ["index.html", "tr/index.html", "tasks.json", "assets/site.css", "assets/site.js", "assets/fonts.css", "media/logo-160.webp", "media/icon-192.png", "manifest.webmanifest", "tr/manifest.webmanifest"];
const DATA = ["hadith/hadith-ar-more.v1.8.0.json", "hadith/hadith-ar.v1.8.0.json", "hadith/hadith-cats.v20261209.1833.json", "hadith/hadith-tr-more.v1.71.0.json", "hadith/hadith-tr.v1.71.0.json"];
const FILES = 'wt-files', DATAC = 'wt-data';
const SCOPE = self.registration.scope, SCOPE_PATH = new URL(SCOPE).pathname;
const sleep = ms => new Promise(r => setTimeout(r, ms));
function rel(url) {
  let p = url.pathname.startsWith(SCOPE_PATH) ? url.pathname.slice(SCOPE_PATH.length) : null;
  if (p === null) return null;
  try { p = decodeURIComponent(p); } catch (e) {}
  if (p === '' || p.endsWith('/')) p += 'index.html';
  return p;
}
const key = p => SCOPE + p + '?__rev=' + REV[p];
async function fingerprint(buf) {
  const h = new Uint8Array(await crypto.subtle.digest('SHA-256', buf));
  return Array.from(h.slice(0, 5), b => b.toString(16).padStart(2, '0')).join('');
}
/* a copy is saved ONLY when its content is exactly this publish's version. A copy that differs (a CDN still
   serving the previous publish for a few minutes, or anything on the way that changes files) is shown to the
   student as the server sent it, but never saved: saved copies of two publishes are never mixed.
   Returns 'ok', 'stale' (the server still sends an earlier publish's copy), 'mismatch' (unknown content) or 'error'. */
const META = () => SCOPE + '__sw_meta.json';
const WAIT_PUBLISH = 30 * 60000;
/* a small note per publish: when it was first seen, and which files did not match (so the background saving
   does not download them again and again; they are tried again after six hours) */
async function meta() {
  try {
    const r = await (await caches.open(DATAC)).match(META()), m = r ? await r.json() : null;
    if (m && m.version === VERSION) return m;
  } catch (e) {}
  return null;
}
async function saveMeta(m) {
  try { await (await caches.open(DATAC)).put(META(), new Response(JSON.stringify(m), { headers: { 'Content-Type': 'application/json' } })); return true; }
  catch (e) { return false; }
}
async function since() {
  const m = await meta(); if (m) return m.since;
  // if the note cannot be saved (storage full), the waiting is not imposed at all: no one may be held on an old version
  return (await saveMeta({ version: VERSION, since: Date.now(), miss: {} })) ? Date.now() : 0;
}
async function noteMismatch(p) {
  const m = (await meta()) || { version: VERSION, since: Date.now(), miss: {} };
  m.miss = m.miss || {}; m.miss[p] = Date.now(); await saveMeta(m);
}
async function keep(c, p, res, fromServer = true) {
  try {
    if (!res || !res.ok || res.type !== 'basic' || !REV[p]) return 'error';
    const buf = await res.clone().arrayBuffer();
    const fp = await fingerprint(buf);
    if (fp !== REV[p]) {
      // the server still sends a copy this phone already has from an earlier publish: the server is not updated yet
      if (await c.match(SCOPE + p + '?__rev=' + fp)) return 'stale';
      if (fromServer) await noteMismatch(p);     // an old saved copy that simply changed is not a server problem
      return 'mismatch';
    }
    const h = new Headers(); const ct = res.headers.get('Content-Type'); if (ct) h.set('Content-Type', ct);
    await c.put(key(p), new Response(buf, { status: 200, headers: h }));
    return 'ok';
  } catch (e) { return 'error'; }
}
async function ensure(c, p) {
  if (await c.match(key(p))) return 'ok';
  try { return await keep(c, p, await fetch(SCOPE + p, { cache: 'no-cache', priority: 'low' })); } catch (e) { return 'error'; }
}

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(FILES);
    // copies already saved by an older offline version are reused when their content has not changed
    for (const name of await caches.keys()) {
      if (!/^wt-[0-9a-f]{12}$/.test(name)) continue;
      const old = await caches.open(name);
      for (const req of await old.keys()) {
        try {
          const u = new URL(req.url), p = rel(u); if (!p) continue;
          const res = await old.match(req);
          if (p.startsWith('hadith/') && (DATA.includes(p) || p === 'hadith/manifest.json')) { await (await caches.open(DATAC)).put(SCOPE + p, res); continue; }
          if (REV[p] && !(await c.match(key(p)))) await keep(c, p, res, false);
        } catch (err) {}
      }
    }
    await since();
    const got = [];
    for (let i = 0; i < CORE.length; i += 4) got.push(...await Promise.all(CORE.slice(i, i + 4).map(p => ensure(c, p))));
    // The server still serving the previous publish (the first minutes after a publish): the install waits — it
    // fails, the browser retries at the next page opened, and the previous version keeps serving its own complete
    // set meanwhile. This waiting is limited to WAIT_PUBLISH: after it, this version takes over WITHOUT the copies that
    // never matched (nothing mismatched is ever saved); those files then come from the server until a matching copy
    // arrives, so no one is ever kept on an old version. A network or storage error never blocks the install.
    // A file the server still sends in an earlier publish's version ('stale'): this publish does not take over with it —
    // the previous version stays complete and consistent, exactly like the server itself, and the new one takes over as
    // soon as the server has the new file. tevhidim.com is served by GitHub Pages directly (no long-lived cache in
    // front), where this lasts minutes; as a last safety valve the waiting stops after 12 hours.
    if (got.includes('stale') && Date.now() - await since() < 12 * 3600000) throw new Error('the server still sends the previous publish');
    if (got.includes('mismatch') && Date.now() - await since() < WAIT_PUBLISH) throw new Error('the server still has the previous publish');
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const name of await caches.keys())
      if (name.startsWith('wt-') && ![FILES, DATAC, 'wt-settings'].includes(name)) await caches.delete(name);
    // drop copies that belong to no file of this publish (older versions of changed files, removed files)
    const c = await caches.open(FILES);
    for (const req of await c.keys()) {
      const u = new URL(req.url), p = rel(u);
      if (!p || !REV[p] || u.searchParams.get('__rev') !== REV[p]) await c.delete(req);
    }
    const d = await caches.open(DATAC);
    for (const req of await d.keys()) {
      const p = rel(new URL(req.url));
      if (p && p !== 'hadith/manifest.json' && p !== '__sw_meta.json' && !DATA.includes(p)) await d.delete(req);
    }
    // a saved encyclopedia list that names data files no longer kept is dropped (it is fetched again next time)
    try {
      const m = await d.match(SCOPE + 'hadith/manifest.json');
      if (m) { const names = (await m.text()).match(/hadith-[^"\\/]+?\.json/g) || [];
        if (names.some(n => !DATA.includes('hadith/' + n))) await d.delete(SCOPE + 'hadith/manifest.json'); }
    } catch (err) {}
    await self.clients.claim();
  })());
});

/* the rest of the library, saved quietly in the background (asked for by a page a few seconds after it loads) */
let warming = false, quietUntil = 0, busy = 0;      // busy: the student's own requests still loading
async function warm(lang) {
  if (warming) return; warming = true;
  try {
    const c = await caches.open(FILES);
    const mine = p => lang === 'tr' ? (p.startsWith('tr/') || !/\.html$/.test(p)) : !p.startsWith('tr/');
    const rank = p => /\.html$/.test(p) ? 0 : /\.woff2$/.test(p) ? 2 : 1;   // pages first, fonts last
    const list = Object.keys(REV).filter(mine).sort((a, b) => rank(a) - rank(b));
    // a newer publish waiting to take over must never be held up by this background work: stop at once
    const newer = () => !!(self.registration.installing || self.registration.waiting);
    const miss = ((await meta()) || {}).miss || {};
    for (const p of list) {
      if (newer()) return;
      if (miss[p] && Date.now() - miss[p] < 6 * 3600000) continue;   // did not match recently: not downloaded again now
      if (await c.match(key(p))) continue;
      while (Date.now() < quietUntil || busy > 0) { if (newer()) return; await sleep(800); }
      await ensure(c, p);
      await sleep(120);
    }
  } finally { warming = false; }
}
self.addEventListener('message', e => {
  const m = e.data || {};
  if (m.type === 'warm') e.waitUntil(warm(m.lang === 'tr' ? 'tr' : 'ar'));
});

const isMedia = url => /\.(mp4|webm|mov|m4a|mp3)$/i.test(url.pathname);

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin || isMedia(url) || req.headers.has('range')) return;
  if (/\/_[^/]*$/.test(url.pathname)) return;           // private pages (_test.html): always from the network, never saved
  const nav = req.mode === 'navigate';
  if (nav) quietUntil = Date.now() + 4000;              // the background saving steps aside while a page opens
  const p = rel(url);
  busy++; const done = () => { busy = Math.max(0, busy - 1); };
  const respond = r => { Promise.resolve(r).then(done, done); e.respondWith(r); };

  // hadith encyclopedia data: versioned file names, kept across publishes, saved copy first
  if (p && p.startsWith('hadith/')) {
    quietUntil = Math.max(quietUntil, Date.now() + 20000);   // large download for the student: the background saving waits
    if (p === 'hadith/manifest.json') {
      const savedM = () => caches.open(DATAC).then(d => d.match(SCOPE + p));
      const net = fetch(req).then(res => { if (res.ok) { const copy = res.clone(); e.waitUntil(caches.open(DATAC).then(d => d.put(SCOPE + p, copy))); } return res; });
      e.waitUntil(net.catch(() => {}));
      respond(new Promise(resolve => {
        let done = false; const finish = r => { if (!done) { done = true; resolve(r); } };
        const timer = setTimeout(() => savedM().then(hit => { if (hit) finish(hit); }).catch(() => {}), WAIT);
        net.then(r => { clearTimeout(timer); finish(r); }, () => { clearTimeout(timer); savedM().then(hit => finish(hit || Response.error()), () => finish(Response.error())); });
      }));
      return;
    }
    respond(caches.open(DATAC).then(d => d.match(SCOPE + p).then(hit => hit || fetch(req).then(res => {
      if (res.ok && res.type === 'basic' && DATA.includes(p)) { const copy = res.clone(); e.waitUntil(d.put(SCOPE + p, copy)); }
      return res;
    }))));
    return;
  }

  const known = p && REV[p];
  const saved = () => known ? caches.open(FILES).then(c => c.match(key(p))) : Promise.resolve(null);
  const fallback = () => saved().catch(() => null)
    .then(hit => hit || (nav ? offlinePage(url) : Response.error()));
  // known files are checked with the server (an ETag makes it cheap), never taken from the browser's own HTTP cache,
  // which could still hold the previous publish for up to ten minutes
  const netFetch = () => !known ? fetch(req)
    : nav ? fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' })
    : fetch(new Request(req, { cache: 'no-cache' }));
  const fromNetwork = () => netFetch().then(res => {
    if (known) { const copy = res.clone(); e.waitUntil(caches.open(FILES).then(c => keep(c, p, copy))); }   // clone now: the body goes to the page
    // a page reached through a redirect cannot be handed back as is: the browser would show an error
    if (nav && res.redirected) return res.blob().then(b => new Response(b, { status: res.status, statusText: res.statusText, headers: res.headers }));
    return res;
  });
  // Network first, but on a slow connection do not keep the student waiting:
  // after WAIT ms the saved copy is shown, and the fresh one is saved for next time.
  const viaNetwork = () => {
    const net = fromNetwork();
    e.waitUntil(net.catch(() => {}));
    return new Promise(resolve => {
      let done = false;
      const finish = r => { if (!done) { done = true; resolve(r); } };
      const timer = setTimeout(() => saved().then(hit => { if (hit) finish(hit); }).catch(() => {}), WAIT);
      net.then(r => { clearTimeout(timer); finish(r); }, () => { clearTimeout(timer); fallback().then(finish); });
    });
  };
  const fresh = req.cache === 'no-cache' || req.cache === 'no-store' || req.cache === 'reload';
  if (!known && /\.(png|jpe?g|webp|svg|ico|woff2)$/i.test(url.pathname)) {
    respond(caches.open(FILES).then(c => c.match(url.origin + url.pathname).then(hit => hit || fetch(req).then(res => {
      if (res.ok && res.type === 'basic') { const copy = res.clone(); e.waitUntil(c.put(url.origin + url.pathname, copy)); }
      return res;
    }))));
    return;
  }
  if (fresh || !known) { respond(viaNetwork()); return; }
  // the saved copy of this publish is shown at once; anything not saved yet comes from the network and is saved
  respond(saved().catch(() => null).then(hit => hit || viaNetwork()));
});
const WAIT = 2500;

/* shown instead of the browser's grey error page when there is no connection and no saved copy */
function offlinePage(url) {
  const tr = /\/tr\//.test(url.pathname);
  const t = tr
    ? { lang: 'tr', dir: 'ltr', h: 'İnternet bağlantısı yok', p: 'Bu sayfa şu anda açılamadı. Bağlantınızı kontrol edip tekrar deneyin.', b: 'Tekrar dene', home: 'Ders Kütüphanesi', name: 'Ve Tevâsav bi’l-Hak' }
    : { lang: 'ar', dir: 'rtl', h: 'لا يوجد اتصال بالإنترنت', p: 'تعذّر فتح هذه الصفحة الآن. تأكّد من اتصالك ثم حاول مرة أخرى.', b: 'حاول مرة أخرى', home: 'مكتبة الدروس', name: 'وتواصوا بالحق' };
  const root = self.registration.scope + (tr ? 'tr/' : '');
  const html = `<!doctype html><html lang="${t.lang}" dir="${t.dir}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${t.name}</title>
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#F5F4EF;color:#4A5257;font-family:'Readex Pro',Tahoma,sans-serif;text-align:center}
@media (prefers-color-scheme:dark){body{background:#0F1312;color:#B9C0BC}h1{color:#ECEAE4}button{background:#7FAF94;color:#0F1312}a{color:#7FAF94}}
main{padding:32px 24px;max-width:420px}img{width:120px;height:auto;margin-bottom:12px}h1{color:#14181A;font-size:24px;margin:0 0 10px}p{font-size:17px;line-height:1.7;margin:0 0 26px}
button{font:inherit;font-size:17px;font-weight:600;background:#1E4A37;color:#FFFFFF;border:0;border-radius:3px;padding:12px 30px;cursor:pointer}a{display:block;margin-top:18px;color:#1E4A37;font-size:15px}</style></head>
<body><main><img src="${self.registration.scope}media/logo-160.webp" alt=""><h1>${t.h}</h1><p>${t.p}</p><button onclick="location.reload()">${t.b}</button><a href="${root}index.html">${t.home}</a></main></body></html>`;
  return new Response(html, { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
}

/* ---- daily-task reminders: the push carries no text; today's task is read from tasks.json ---- */
const SETTINGS_URL = new URL('__wt_settings.json', self.registration.scope).href;
async function settings() { try { const c = await caches.open('wt-settings'); const r = await c.match(SETTINGS_URL); return r ? await r.json() : {}; } catch (e) { return {}; } }
async function saveSettings(v) { try { const c = await caches.open('wt-settings'); await c.put(SETTINGS_URL, new Response(JSON.stringify(v), { headers: { 'Content-Type': 'application/json' } })); } catch (e) {} }
const pad2 = n => String(n).padStart(2, '0');
const todayISO = () => { const d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); };

self.addEventListener('push', e => {
  e.waitUntil((async () => {
    const s = await settings(), today = todayISO();
    /* a test push: the owner's test page left a fresh mark here just before asking for it */
    if (s.test && Date.now() - s.test < 60000) {
      delete s.test; await saveSettings(s);
      const tl = s.lang === 'tr';
      await self.registration.showNotification(tl ? 'Bildirim denemesi · Ve Tevâsav bi’l-Hak' : 'تجربة الإشعار · وتواصوا بالحق', {
        body: tl ? 'Bu bildirimi görüyorsanız hatırlatma bu cihazda çalışıyor.' : 'إذا ظهر لك هذا الإشعار فالتذكير يعمل على هذا الجهاز.',
        tag: 'wt-test', renotify: true, requireInteraction: true, vibrate: [400, 200, 400],
        lang: tl ? 'tr' : 'ar', dir: tl ? 'ltr' : 'rtl',
        icon: new URL('media/icon-192.png', self.registration.scope).href,
        badge: new URL('media/icon-192.png', self.registration.scope).href,
        data: { test: true },
      });
      return;
    }
    let tasks = null;
    const url = new URL('tasks.json', self.registration.scope).href;
    try { const r = await fetch(url, { cache: 'no-cache' }); if (r.ok) { tasks = await r.clone().json(); caches.open(FILES).then(c => keep(c, 'tasks.json', r)); } } catch (err) {}
    if (!tasks) { const hit = REV['tasks.json'] && await (await caches.open(FILES)).match(key('tasks.json')); if (hit) tasks = await hit.json(); }
    const day = tasks && (tasks.weeks || []).flatMap(w => w.days || []).find(d => d.date === today);
    const lang = s.lang || 'ar';
    if (day && (s.done || {})[today]) return;          // already finished on this device
    const pick = o => o ? (typeof o === 'string' ? o : (o[lang] || o.ar || '')) : '';
    const body = day ? [pick(day.segment), day[lang] || day.ar].filter(Boolean).join('\n') : (lang === 'tr' ? 'Bugünün ödevine göz atın.' : 'افتح واجب اليوم.');
    await self.registration.showNotification(s.title || 'واجب اليوم · وتواصوا بالحق', {
      body, tag: 'wt-task', renotify: true, requireInteraction: true,
      vibrate: [900, 300, 900, 300, 900], /* three long vibrations (Android; iPhone uses its own) */
      lang, dir: lang === 'ar' ? 'rtl' : 'ltr',
      icon: new URL('media/icon-192.png', self.registration.scope).href,
      badge: new URL('media/icon-192.png', self.registration.scope).href,
      data: { page: s.page || self.registration.scope, date: today },
      actions: [{ action: 'done', title: s.doneLabel || 'أنهيتُ' }],
    });
  })());
});

self.addEventListener('notificationclick', e => {
  const n = e.notification;
  n.close();
  const { page, date, test } = n.data || {};
  if (test) return;
  if (e.action === 'done') {
    e.waitUntil((async () => {
      const s = await settings(); s.done = Object.assign(s.done || {}, { [date]: 1 }); await saveSettings(s);
      if (s.api && s.id) await fetch(s.api + '/done', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: s.id, date }) }).catch(() => {});
    })());
    return;
  }
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
    for (const c of list) if (c.url.startsWith(page) && 'focus' in c) return c.focus();
    return self.clients.openWindow(page);
  }));
  /* tapping a reminder only opens the page: it stays in the notification shade (quietly, no new sound)
     until the student presses «I finished» here or on the page. Swiping it away still removes it. */
  e.waitUntil((async () => {
    const s = await settings();
    if ((s.done || {})[date] || date !== todayISO()) return;     // finished, or left over from another day
    await self.registration.showNotification(n.title, { body: n.body, tag: n.tag, renotify: false, silent: true, requireInteraction: true,
      lang: n.lang, dir: n.dir, icon: n.icon, badge: n.badge, data: n.data, actions: n.actions });
  })().catch(() => {}));
});
