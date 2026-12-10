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
const VERSION = '551c80bf61bb';
const REV = {
"assets/arch.svg": "b4ecf97255",
"assets/deck-ar.css": "b4d10d4cb9",
"assets/deck-tr.css": "5d232a2788",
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
"assets/hadith.js": "a84be081f2",
"assets/home/cov-fiqh.jpg": "bef9118dcc",
"assets/home/cov-haqiqa.jpg": "ad59a1eeb4",
"assets/home/cov-kabair.jpg": "418829f938",
"assets/home/cov-kitab.jpg": "1c9d0f829d",
"assets/home/cov-riyad.jpg": "28296940a0",
"assets/home/cov-usul.jpg": "fdf1df38a4",
"assets/home/cov-wajiz.jpg": "d1eb6e0f6d",
"assets/home/hero.jpg": "8ca6c69bd5",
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
"assets/site.css": "e7b5567a43",
"assets/site.js": "5833a1651a",
"assets/slides.css": "bdec2bb192",
"assets/slides.js": "5d783656b3",
"assets/summary.css": "527c4a2f1c",
"cards.html": "c6fa110ca5",
"data.js": "1b40d652f0",
"f1/index.html": "b7dcb02b54",
"f1/qa.html": "861daafad6",
"f1/quiz.html": "6593521196",
"f1/sharh.html": "783091655d",
"f1/slides.html": "97e152168a",
"f1/summary.html": "e02eb65d7d",
"f1/text.html": "59ed4e09ef",
"f2/index.html": "79c28f1ddc",
"f2/qa.html": "bc4d6c860f",
"f2/quiz.html": "0a9f218fe3",
"f2/sharh.html": "59793abd3d",
"f2/slides.html": "f3ff6d8bac",
"f2/summary.html": "1be65aea71",
"f2/text.html": "2d775594c1",
"f3/index.html": "c7510ec0df",
"f3/qa.html": "3fcd107083",
"f3/quiz.html": "80db32c324",
"f3/sharh.html": "86333267c5",
"f3/slides.html": "03ea0ad25d",
"f3/summary.html": "e8daf36e8a",
"f3/text.html": "feab74f6f3",
"f4/index.html": "baec6cf75d",
"f4/qa.html": "9c51c31035",
"f4/quiz.html": "a958b32fd6",
"f4/sharh.html": "c0287dde36",
"f4/slides.html": "7f62c495e6",
"f4/summary.html": "e8ca3bad17",
"f4/text.html": "3933641a77",
"f5/index.html": "3bb58c9dab",
"f5/qa.html": "95b9a6b54a",
"f5/quiz.html": "46dddb2bed",
"f5/sharh.html": "f4333dc784",
"f5/slides.html": "161a0f149f",
"f5/summary.html": "87bbab820f",
"f5/text.html": "18fcddac43",
"f6/index.html": "aaabe5eac5",
"f6/qa.html": "07274929b0",
"f6/quiz.html": "c61f0cd70e",
"f6/sharh.html": "a86ff411ac",
"f6/slides.html": "c4b5765089",
"f6/summary.html": "6e64e9b312",
"f6/text.html": "16afd4d641",
"f7/index.html": "73e7db6c7b",
"f7/qa.html": "5439541d87",
"f7/quiz.html": "6dd76937c4",
"f7/sharh.html": "26aa5620f0",
"f7/slides.html": "e446fb5f39",
"f7/summary.html": "1cc732244a",
"f7/text.html": "f0da660b5d",
"fiqh-muyassar.html": "b24937b06d",
"hadith.html": "05b01aeba7",
"index.html": "82e23aab66",
"l1/index.html": "f6574d3bcd",
"l1/qa.html": "13dffa949a",
"l1/quiz.html": "ecf7fc710f",
"l1/slides.html": "7b912714e7",
"l1/summary.html": "a4c1510cc3",
"l1/text.html": "6b6cce8698",
"l2/index.html": "e0d957161f",
"l2/qa.html": "3cda1bf924",
"l2/quiz.html": "d0235928b4",
"l2/slides.html": "f2ea4debcf",
"l2/summary.html": "7105dc4457",
"l2/text.html": "dd474092ae",
"l3/index.html": "ad395273d4",
"l3/qa.html": "ff13a00edb",
"l3/quiz.html": "eaccf84d26",
"l3/slides.html": "35206cea89",
"l3/summary.html": "df39be7757",
"l3/text.html": "eb7695292b",
"la-ilaha.html": "26b21c37fb",
"manifest.webmanifest": "25b3c56e15",
"map.html": "ce00263475",
"media/apple-touch-icon.png": "e6a4f4482a",
"media/icon-192.png": "d047f00db6",
"media/logo-160.webp": "8482e693e3",
"media/logo.webp": "bd0586acc2",
"media/poster-f1-tr.jpg": "ff7a2ffa53",
"media/poster-f1.jpg": "959513d582",
"media/poster-teaser.jpg": "8485d2c6b3",
"media/poster1-tr.jpg": "80522245fe",
"media/poster1.jpg": "29b769936b",
"privacy.html": "0f6e086b67",
"quiz-all.html": "bb61fd5d6c",
"search.json": "b9c3d6397d",
"tasks.html": "51455ef9d9",
"tasks.json": "709d0b9126",
"tr/cards.html": "28342111dc",
"tr/data_tr.js": "20fcf0c31f",
"tr/f1/index.html": "322c1793ec",
"tr/f1/qa.html": "74de1ad421",
"tr/f1/quiz.html": "6759232a7b",
"tr/f1/sharh.html": "d885b00de7",
"tr/f1/slides.html": "0ff70df925",
"tr/f1/summary.html": "3440498609",
"tr/f1/text.html": "4c4d0f7af4",
"tr/f2/index.html": "d34b47eeba",
"tr/f2/qa.html": "fef3817ae7",
"tr/f2/quiz.html": "04d21ac985",
"tr/f2/sharh.html": "3c22f133fb",
"tr/f2/slides.html": "cd07e8a95d",
"tr/f2/summary.html": "71cf66096b",
"tr/f2/text.html": "bfc9934f86",
"tr/f3/index.html": "be4ea90c43",
"tr/f3/qa.html": "d1c7fe89bf",
"tr/f3/quiz.html": "3ae10da613",
"tr/f3/sharh.html": "cf4de27d34",
"tr/f3/slides.html": "5574795fb6",
"tr/f3/summary.html": "174decd0f6",
"tr/f3/text.html": "3fb566e350",
"tr/f4/index.html": "416bf3b8d2",
"tr/f4/qa.html": "15ff6bd842",
"tr/f4/quiz.html": "02b748abd8",
"tr/f4/sharh.html": "95b0618375",
"tr/f4/slides.html": "810774035a",
"tr/f4/summary.html": "608aa9b618",
"tr/f4/text.html": "41d4ddccb1",
"tr/f5/index.html": "e25176d345",
"tr/f5/qa.html": "549baa9c68",
"tr/f5/quiz.html": "82bf694c44",
"tr/f5/sharh.html": "4feb1c7ba7",
"tr/f5/slides.html": "97fe4c1595",
"tr/f5/summary.html": "45622e2c96",
"tr/f5/text.html": "49d1852f20",
"tr/f6/index.html": "6c90214ebd",
"tr/f6/qa.html": "ecbe7a4e47",
"tr/f6/quiz.html": "f7a381ba13",
"tr/f6/sharh.html": "edc718506a",
"tr/f6/slides.html": "35ec4bc303",
"tr/f6/summary.html": "771fbeb204",
"tr/f6/text.html": "e5d5f9fa49",
"tr/f7/index.html": "8b06c52565",
"tr/f7/qa.html": "b507c8699d",
"tr/f7/quiz.html": "46d4f90a8a",
"tr/f7/sharh.html": "c39a351d68",
"tr/f7/slides.html": "6e041c2d7a",
"tr/f7/summary.html": "def2a912b3",
"tr/f7/text.html": "437b2b5d27",
"tr/fiqh-muyassar.html": "390eb090d8",
"tr/hadith.html": "263405371a",
"tr/index.html": "12b9a3d9a0",
"tr/l1/index.html": "51f1b75269",
"tr/l1/qa.html": "8daaaeea30",
"tr/l1/quiz.html": "2ee916d690",
"tr/l1/slides.html": "472e348104",
"tr/l1/summary.html": "2ddff79d4b",
"tr/l1/text.html": "090eefb944",
"tr/l2/index.html": "b4ceff4ae5",
"tr/l2/qa.html": "ac42d27228",
"tr/l2/quiz.html": "c64f81cdb7",
"tr/l2/slides.html": "167ca63dc1",
"tr/l2/summary.html": "509eceaac8",
"tr/l2/text.html": "b116f65671",
"tr/l3/index.html": "243bb1ced8",
"tr/l3/qa.html": "c629ebf7eb",
"tr/l3/quiz.html": "c0f975894c",
"tr/l3/slides.html": "748ddeee08",
"tr/l3/summary.html": "c3b90993e9",
"tr/l3/text.html": "bb7dc6df75",
"tr/la-ilaha.html": "ae8428a558",
"tr/manifest.webmanifest": "3d5832dcb8",
"tr/map.html": "4b51552c72",
"tr/privacy.html": "3eb77b71af",
"tr/quiz-all.html": "1241926a83",
"tr/search.json": "e1c2db9ac7",
"tr/tasks.html": "062e4239b2"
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
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#F5F4EF;color:#4A5257;font-family:'Noto Sans Arabic','IBM Plex Sans',Tahoma,sans-serif;text-align:center}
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
