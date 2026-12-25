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
     data-saver or a 2G connection. The other language is saved only when the student opens it. The whole library is
     saved as long as it is small (see AUTO); when it has grown beyond that, the student's own lessons come first;
   - hadith encyclopedia data (large, versioned file names) is kept across publishes and downloaded only when the
     encyclopedia is opened.
   Videos are never saved (too large). */
const VERSION = 'b29ab57d760b';
const REV = {
"assets/SOLAR-LICENSE.txt": "5ba0448222",
"assets/arch.svg": "b4ecf97255",
"assets/deck-ar.css": "fc585806e9",
"assets/deck-tr.css": "3a42d32f9a",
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
"assets/hadith-parts-worker.js": "1d50393b74",
"assets/hadith-parts.js": "e032ce1c4f",
"assets/hadith-worker.js": "eb31d371d1",
"assets/hadith.js": "feecabe7be",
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
"assets/site.css": "5dea2bafe4",
"assets/site.js": "23dbcf56b1",
"assets/slides.css": "175c8ebb63",
"assets/slides.js": "bf2d91554e",
"assets/summary.css": "1bda0e36af",
"cards.html": "e8269b53f3",
"credits.html": "3f0426fb2e",
"f1/index.html": "2682a0ab33",
"f1/map.js": "7407c5c903",
"f1/qa.html": "ddea416eaa",
"f1/quiz.html": "2106508d08",
"f1/sharh.html": "a452677c9f",
"f1/slides.html": "3356240425",
"f1/summary.html": "60b8e268a5",
"f1/text.html": "b2118df0e5",
"f2/index.html": "98cc496ae5",
"f2/map.js": "403c2f6d1d",
"f2/qa.html": "82bc3461d1",
"f2/quiz.html": "1482f7d6ed",
"f2/sharh.html": "213a434289",
"f2/slides.html": "4582c431af",
"f2/summary.html": "b5397e5d82",
"f2/text.html": "657df9078b",
"f3/index.html": "db540a160c",
"f3/map.js": "8ba83871b3",
"f3/qa.html": "c05c741185",
"f3/quiz.html": "31acaead66",
"f3/sharh.html": "3f2ad0dd34",
"f3/slides.html": "8ce6822719",
"f3/summary.html": "69d057f967",
"f3/text.html": "c4f440aa90",
"f4/index.html": "771804401c",
"f4/map.js": "5d7f98691e",
"f4/qa.html": "c155bbd555",
"f4/quiz.html": "46911160b4",
"f4/sharh.html": "aa128c673b",
"f4/slides.html": "bed66d9953",
"f4/summary.html": "e9c0ee83fa",
"f4/text.html": "7d4ff41e4e",
"f5/index.html": "08c7c5d06f",
"f5/map.js": "94c47328f4",
"f5/qa.html": "8475d527f2",
"f5/quiz.html": "f5281f598b",
"f5/sharh.html": "1e66fb5d9d",
"f5/slides.html": "3def6267c0",
"f5/summary.html": "7cbdd8ee7e",
"f5/text.html": "6f2c69e07a",
"f6/index.html": "ece1e495d3",
"f6/map.js": "c65c780f61",
"f6/qa.html": "f75932e8a0",
"f6/quiz.html": "4ad00a78a0",
"f6/sharh.html": "312ee4f656",
"f6/slides.html": "1fd43bd510",
"f6/summary.html": "b1c682cb4b",
"f6/text.html": "4fc6c62b83",
"f7/index.html": "8a9cd1a2df",
"f7/map.js": "e0382a1a7c",
"f7/qa.html": "4b7069fe97",
"f7/quiz.html": "fbed324211",
"f7/sharh.html": "c85916228e",
"f7/slides.html": "d414d05a29",
"f7/summary.html": "a2b6e34ccd",
"f7/text.html": "e975f0cc39",
"fiqh-muyassar.html": "27ae5d9b6f",
"hadith.html": "a372780f63",
"index.html": "72e4fb60df",
"l1/index.html": "431be65dd1",
"l1/map.js": "dab322e3a5",
"l1/qa.html": "a053bbbd39",
"l1/quiz.html": "25d51d0f50",
"l1/slides.html": "e1fa2781e8",
"l1/summary.html": "048eccbb35",
"l1/text.html": "55bbf5e87b",
"l2/index.html": "733275a9f7",
"l2/map.js": "863e0130c8",
"l2/qa.html": "50dbf8337c",
"l2/quiz.html": "55fe786725",
"l2/slides.html": "426b191262",
"l2/summary.html": "b2a6852629",
"l2/text.html": "bc97b98600",
"l3/index.html": "1e251fe24d",
"l3/map.js": "70b2d3f9af",
"l3/qa.html": "d5c068351c",
"l3/quiz.html": "dd366fea10",
"l3/slides.html": "6b5ca66de8",
"l3/summary.html": "dc941bb5ac",
"l3/text.html": "cd6f4cdb37",
"la-ilaha.html": "667480d390",
"manifest.webmanifest": "25b3c56e15",
"map.html": "791bcce48e",
"media/apple-touch-icon.png": "e6a4f4482a",
"media/icon-192.png": "d047f00db6",
"media/logo-160.webp": "8482e693e3",
"media/logo.webp": "bd0586acc2",
"media/poster-f1-tr.jpg": "ff7a2ffa53",
"media/poster-f1.jpg": "959513d582",
"media/poster-teaser.jpg": "8485d2c6b3",
"media/poster1-tr.jpg": "80522245fe",
"media/poster1.jpg": "29b769936b",
"privacy.html": "5670daf2ab",
"quiz-all.html": "97d64ed481",
"search.json": "02bdf6295c",
"tasks.html": "ea72dc68c6",
"tasks.json": "f328298cc8",
"tr/cards.html": "e709084b94",
"tr/credits.html": "7f1f2fe6bc",
"tr/f1/index.html": "8878fbd175",
"tr/f1/map.js": "06609cc39a",
"tr/f1/qa.html": "66d185bc11",
"tr/f1/quiz.html": "bcc6de2b6c",
"tr/f1/sharh.html": "132042919d",
"tr/f1/slides.html": "9a94be97f0",
"tr/f1/summary.html": "39a3e4ebe0",
"tr/f1/text.html": "cd1237eadb",
"tr/f2/index.html": "dfab85d27e",
"tr/f2/map.js": "119b2c0173",
"tr/f2/qa.html": "f183ce3eb8",
"tr/f2/quiz.html": "e0decf4a1e",
"tr/f2/sharh.html": "1491087728",
"tr/f2/slides.html": "71604e0427",
"tr/f2/summary.html": "109a018956",
"tr/f2/text.html": "0c83a946d0",
"tr/f3/index.html": "15995efb32",
"tr/f3/map.js": "aa7e115ad4",
"tr/f3/qa.html": "ef932575ff",
"tr/f3/quiz.html": "12904a129c",
"tr/f3/sharh.html": "8c06f0f7dc",
"tr/f3/slides.html": "0e2e284d94",
"tr/f3/summary.html": "06d16d40e8",
"tr/f3/text.html": "d46c6693f7",
"tr/f4/index.html": "b396b2ba63",
"tr/f4/map.js": "ff43328fab",
"tr/f4/qa.html": "894dfa7b48",
"tr/f4/quiz.html": "59f8bf9484",
"tr/f4/sharh.html": "6ec3f8e02a",
"tr/f4/slides.html": "46fef34c38",
"tr/f4/summary.html": "21e2e6d4ed",
"tr/f4/text.html": "64f07232b2",
"tr/f5/index.html": "5b7760d93a",
"tr/f5/map.js": "4feae8ec52",
"tr/f5/qa.html": "8341a42fce",
"tr/f5/quiz.html": "7eaf8929d6",
"tr/f5/sharh.html": "e67b87fb20",
"tr/f5/slides.html": "347ad67334",
"tr/f5/summary.html": "c0ea6245b2",
"tr/f5/text.html": "a590b8b32d",
"tr/f6/index.html": "37d3dfb707",
"tr/f6/map.js": "6948bbc180",
"tr/f6/qa.html": "4068bbf3ef",
"tr/f6/quiz.html": "2848186da0",
"tr/f6/sharh.html": "24e527497d",
"tr/f6/slides.html": "fca36f8973",
"tr/f6/summary.html": "7341679cb8",
"tr/f6/text.html": "daa3869f4a",
"tr/f7/index.html": "e74efc122f",
"tr/f7/map.js": "a997c5936a",
"tr/f7/qa.html": "3f8cccc8a3",
"tr/f7/quiz.html": "b51ef6b6e8",
"tr/f7/sharh.html": "3591fc7664",
"tr/f7/slides.html": "e75dd4e5d0",
"tr/f7/summary.html": "d997d6aa1f",
"tr/f7/text.html": "9a8385d008",
"tr/fiqh-muyassar.html": "199534e8cd",
"tr/hadith.html": "ec89b8c934",
"tr/index.html": "0b59ee95ab",
"tr/l1/index.html": "7df8d617d3",
"tr/l1/map.js": "251df9d878",
"tr/l1/qa.html": "aeb7508009",
"tr/l1/quiz.html": "e1175b517b",
"tr/l1/slides.html": "ddb434bd46",
"tr/l1/summary.html": "1e3aec8ec6",
"tr/l1/text.html": "ae556c9577",
"tr/l2/index.html": "335eeb6dd0",
"tr/l2/map.js": "fdd5224f70",
"tr/l2/qa.html": "49c0fba341",
"tr/l2/quiz.html": "6a427f87a2",
"tr/l2/slides.html": "1fe496cc81",
"tr/l2/summary.html": "79d57482bc",
"tr/l2/text.html": "14a674bb60",
"tr/l3/index.html": "2962454755",
"tr/l3/map.js": "2edf853d44",
"tr/l3/qa.html": "2d78548ac3",
"tr/l3/quiz.html": "5472d4de66",
"tr/l3/slides.html": "fdccc825e3",
"tr/l3/summary.html": "91289a09fb",
"tr/l3/text.html": "f12fa611dc",
"tr/la-ilaha.html": "2f57b726a5",
"tr/manifest.webmanifest": "3d5832dcb8",
"tr/map.html": "49ef9d286b",
"tr/privacy.html": "6d1835e6f9",
"tr/quiz-all.html": "e6409effdd",
"tr/search.json": "753aea9927",
"tr/tasks.html": "2272a05cd6"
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
   Returns 'ok', 'stale' (the server still sends an earlier publish's copy), 'mismatch' (unknown content), 'full' (no room on the phone) or 'error'. */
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
    try { await c.put(key(p), new Response(buf, { status: 200, headers: h })); } catch (e) { return 'full'; }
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
      if (p && p !== 'hadith/manifest.json' && p !== '__sw_meta.json' && !DATA.includes(p) && !PART.test(p)) await d.delete(req);
    }
    // a saved encyclopedia list from before its division into parts is of no use to this version (it is fetched again next time)
    try {
      const m = await d.match(SCOPE + LIST);
      if (m && !/"parts":/.test(await m.text())) await d.delete(SCOPE + LIST);
    } catch (err) {}
    await self.clients.claim();
  })());
});

/* the rest of the library, saved quietly in the background (asked for by a page a few seconds after it loads) */
let warming = false, quietUntil = 0, busy = 0;      // busy: the student's own requests still loading
/* what is saved this way: every file of the language while they are at most AUTO files (about 20 lessons, 6 MB). A larger
   library is not poured into the phone: the general pages, then whole lessons up to that number — first the ones the student
   studies (`first`, sent by the page: the last one opened, then those with progress), then the lessons after the last one
   opened, then the others in order. A page the student opens is saved in any case. */
const AUTO = 250;
const lessonOf = p => {                             // as in the student's progress: l3/… → 3, f2/… → 102; 0: a general file
  const m = /^(?:tr\/)?([lf])(\d+)\/|^assets\/lessons\/c-(\d+)\./.exec(p);
  return !m ? 0 : m[3] ? +m[3] : (m[1] === 'f' ? 100 : 0) + +m[2];
};
function wanted(lang, first) {
  const mine = p => lang === 'tr' ? (p.startsWith('tr/') || !/\.html$|^[lf]\d+\//.test(p)) : !p.startsWith('tr/');
  const list = [], lessons = new Map();
  for (const p of Object.keys(REV).filter(mine)) {
    if (p.startsWith('tasks/')) continue;             // earlier homework weeks: saved only if a page asks for one
    const n = lessonOf(p); if (!n) list.push(p); else if (lessons.has(n)) lessons.get(n).push(p); else lessons.set(n, [p]);
  }
  const all = [...lessons.keys()].sort((a, b) => a - b);
  for (const n of new Set([...first, ...all.filter(n => n > (first[0] || 0)), ...all])) {
    const files = lessons.get(n) || [];
    if (list.length + files.length > AUTO) break;
    list.push(...files);
  }
  return list;
}
async function warm(lang, first) {
  if (warming) return; warming = true;
  try {
    const c = await caches.open(FILES);
    const rank = p => /\.html$/.test(p) ? 0 : /\.woff2$/.test(p) ? 2 : 1;   // pages first, fonts last
    const list = wanted(lang, first).sort((a, b) => rank(a) - rank(b));
    // a newer publish waiting to take over must never be held up by this background work: stop at once
    const newer = () => !!(self.registration.installing || self.registration.waiting);
    const miss = ((await meta()) || {}).miss || {};
    for (const p of list) {
      if (newer()) return;
      if (miss[p] && Date.now() - miss[p] < 6 * 3600000) continue;   // did not match recently: not downloaded again now
      if (await c.match(key(p))) continue;
      while (Date.now() < quietUntil || busy > 0) { if (newer()) return; await sleep(800); }
      if (await ensure(c, p) === 'full') return;   // the next page tries again with one file, not with the whole library
      await sleep(120);
    }
  } finally { warming = false; }
}
self.addEventListener('message', e => {
  const m = e.data || {};
  if (m.type === 'warm') e.waitUntil(warm(m.lang === 'tr' ? 'tr' : 'ar', Array.isArray(m.first) ? m.first : []));
});

/* the hadith encyclopedia in small parts: hadith/parts/<language>-<kind>-<fingerprint>.json, listed in hadith/manifest.json
   - a part is saved when it is first needed, and only if its content matches the fingerprint in its name: a saved part is
     never asked for again, and after a data update only the parts that changed are downloaded;
   - after the first use, the page asks for the rest of that language (a 'hadith' message): saved quietly, one part at a time,
     stepping aside for the student, and continued on a later visit if interrupted. A language not marked "whole" in the list
     (a library many times larger) is never saved completely: only the parts the student opened stay, the last OPENED of them;
   - when all the parts of a language are here, its list is kept as well (?whole=ar). Without internet, or on a very slow
     connection, the student gets that list, so a newer list whose parts have not all arrived never leaves gaps. Only then
     are the parts of the previous version removed, and the large files from before the division. */
const PART = /^hadith\/parts\/((ar|tr)-(?:docs|words|lists|tree|more)-([0-9a-f]{10})\.json)$/, LIST = 'hadith/manifest.json', OPENED = 400;
const asJSON = body => new Response(body, { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
const coming = new Map();                           // parts on their way: the student and the background never ask for one twice
async function hadithPart(p, again) {
  const d = await caches.open(DATAC), hit = again ? null : await d.match(SCOPE + p);
  if (hit) return hit;
  let job = coming.get(p);
  if (!job || Date.now() - job.since > 20000) {     // one that hangs is not waited for: opening the page again asks for the part again
    job = { since: Date.now() }; coming.set(p, job);
    job.done = (async () => {
      const res = await fetch(SCOPE + p, again ? { cache: 'reload' } : {});
      if (!res.ok) return res;
      const buf = await res.arrayBuffer(), out = asJSON(buf);
      if (await fingerprint(buf) === PART.exec(p)[3]) await d.put(SCOPE + p, out.clone()).catch(() => {});   // storage full: shown, not saved
      return out;
    })().finally(() => { if (coming.get(p) === job) coming.delete(p); });
  }
  return (await job.done).clone();
}
async function fillHadith(lang, more) {
  const d = await caches.open(DATAC), saved = async () => (await d.keys()).map(r => rel(new URL(r.url)));
  const have = await saved(), mine = p => p.startsWith('hadith/parts/' + lang + '-') || p.startsWith('hadith/hadith-' + lang);
  if (more === undefined && !have.some(mine)) return;                       // a page outside the encyclopedia: only what was begun is continued
  if (!more) more = have.some(p => mine(p) && p.includes(lang + '-more'));  // benefits and word meanings: only for who opened them
  let text = await d.match(SCOPE + LIST).then(r => r ? r.text() : '');
  if (!text.includes('"parts":')) {                                         // saved by an earlier version of the site
    const r = await fetch(SCOPE + LIST, { cache: 'no-cache' }); text = r.ok ? await r.text() : '';
    if (!text.includes('"parts":')) return;
    await d.put(SCOPE + LIST, asJSON(text));
  }
  const names = [...new Set(text.match(/(?:ar|tr)-(?:docs|words|lists|tree|more)-[0-9a-f]{10}\.json/g))].filter(n => n.startsWith(lang + '-'));
  const drop = async test => { for (const r of await d.keys()) if (test(rel(new URL(r.url)))) await d.delete(r); };
  const outdated = p => { const m = PART.exec(p); return m ? m[2] === lang && !names.includes(m[1]) : p.startsWith('hadith/hadith-' + lang) || p.startsWith('hadith/hadith-cats'); };
  if (!JSON.parse(text).parts.langs[lang].whole) {
    await d.delete(SCOPE + LIST + '?whole=' + lang); await drop(outdated);
    const opened = (await saved()).filter(mine); await drop(p => opened.slice(0, -OPENED).includes(p));
    return;
  }
  for (const n of names) {
    const p = 'hadith/parts/' + n;
    if ((!more && n.includes('-more-')) || await d.match(SCOPE + p)) continue;
    do { if (self.registration.installing || self.registration.waiting) return; await sleep(150); } while (Date.now() < quietUntil || busy > 0);
    busy++;                                                                 // the saving of the lessons waits meanwhile
    try { await hadithPart(p); } catch (e) { return; } finally { busy--; }
    if (!(await d.match(SCOPE + p))) return;                                // a newer publish on the server, or storage full: next visit
  }
  await d.put(SCOPE + LIST + '?whole=' + lang, asJSON(text));
  await drop(outdated);
}
let filling = Promise.resolve();                    // one language at a time
self.addEventListener('message', e => {
  const m = e.data || {}, lang = m.lang === 'tr' ? 'tr' : 'ar';
  if (m.type === 'hadith' || m.type === 'warm') e.waitUntil(filling = filling.then(() => fillHadith(lang, m.type === 'warm' ? undefined : !!m.more)).catch(() => {}));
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
    // the background saving waits for the student: counted from the request, and again from its arrival (on a slow network
    // one part takes longer than that, and the search is about to ask for the next)
    const aside = () => { quietUntil = Math.max(quietUntil, Date.now() + (DATA.includes(p) ? 20000 : 3000)); }; aside();
    if (PART.test(p)) { respond(hadithPart(p, req.cache === 'reload').finally(aside)); return; }
    if (p === LIST) {
      const savedM = () => caches.open(DATAC).then(d => d.match(SCOPE + p + '?whole=' + url.searchParams.get('l')).then(hit => hit || d.match(SCOPE + p)));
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
  // A server failure (500, 503 …) for a file of this publish is treated like no connection: the saved copy, if there is one.
  // Any other answer is meant (401 asks the student to sign in, once the lessons are behind the accounts) and is shown.
  const viaNetwork = () => {
    const net = fromNetwork();
    e.waitUntil(net.catch(() => {}));
    return new Promise(resolve => {
      let done = false;
      const finish = r => { if (!done) { done = true; resolve(r); } };
      const timer = setTimeout(() => saved().then(hit => { if (hit) finish(hit); }).catch(() => {}), WAIT);
      net.then(r => { clearTimeout(timer); r.status < 500 || !known ? finish(r) : saved().catch(() => null).then(hit => finish(hit || r)); },
        () => { clearTimeout(timer); fallback().then(finish); });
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
button{font:inherit;font-size:17px;font-weight:600;background:#174538;color:#FFFFFF;border:0;border-radius:3px;padding:12px 30px;cursor:pointer}a{display:block;margin-top:18px;color:#174538;font-size:15px}</style></head>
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
    let day = tasks && (tasks.weeks || []).flatMap(w => w.days || []).find(d => d.date === today);
    if (!day && tasks && tasks.older) {                // several coming weeks published at once: this week is in its own file
      const w = tasks.older.filter(d => d <= today).pop();
      try { if (w) day = (await (await fetch(new URL('tasks/' + w + '.json', self.registration.scope).href, { cache: 'no-cache' })).json()).days.find(d => d.date === today); } catch (err) {}
    }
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

/* the browser dropped this device's push address and the student allows notifications again (this also happens after
   installing the Android app): take a new address and tell the reminder service, so the reminders do not stop silently */
self.addEventListener('pushsubscriptionchange', e => {
  e.waitUntil((async () => {
    const s = await settings(); if (!s.api || !s.id) return;            // reminders are off on this device
    const pm = self.registration.pushManager;
    let sub = e.newSubscription || await pm.getSubscription();
    if (!sub) {
      const k = (await (await fetch(s.api + '/key')).json()).key.replace(/-/g, '+').replace(/_/g, '/');
      sub = await pm.subscribe({ userVisibleOnly: true, applicationServerKey: Uint8Array.from(atob(k), c => c.charCodeAt(0)) });
    }
    await fetch(s.api + '/subscribe', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subscription: sub.toJSON(), id: s.id, tz: Intl.DateTimeFormat().resolvedOptions().timeZone, lang: s.lang }) });
  })().catch(() => {}));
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
