/* يصوّر كل صفحات موقع مبني، صورة كاملة لكل صفحة. يستدعيه run.py:
 *   [SHARD=0/2] [ONLY=تعبير] node tests/visual/shoot.mjs <مجلد الموقع> <مجلد الصور> <المنفذ> <phone|desktop|dark>
 * ليكون الفرق بين صورتين من الموقع لا من المصادفة: ساعة ثابتة، وعشوائية ثابتة، وبلا حركة، ومتصفح جديد لكل صفحة،
 * وكل صورة تُعاد حتى تتطابق مرتان متتاليتان. */
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [site, out, port, mode] = process.argv.slice(2), root = path.resolve(site), [k, n] = (process.env.SHARD || '0/1').split('/').map(Number), only = new RegExp(process.env.ONLY || '.');
const TYPE = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', svg: 'image/svg+xml', mp4: 'video/mp4', mp3: 'audio/mpeg', webmanifest: 'application/manifest+json', pdf: 'application/pdf' };
const server = http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(root, p), found = f.startsWith(root) && fs.existsSync(f) && fs.statSync(f).isFile();
  r.writeHead(found ? 200 : 404, { 'Content-Type': found ? TYPE[f.split('.').pop()] || 'application/octet-stream' : TYPE.html });
  fs.createReadStream(found ? f : path.join(root, '404.html')).pipe(r);
}).listen(+port, '127.0.0.1');
const pages = fs.readdirSync(root, { recursive: true }).filter(p => p.endsWith('.html') && !path.basename(p).startsWith('_')).sort().filter((p, i) => i % n === k && only.test(p));
const screen = { phone: { width: 390, height: 844 }, desktop: { width: 1366, height: 900 }, dark: { width: 390, height: 844 } }[mode], dark = mode === 'dark';
fs.mkdirSync(path.join(out, mode), { recursive: true });
const browser = await chromium.launch(), errors = [];
const fonts = page => page.evaluate(async () => { for (let i = 0, calm = 0; i < 60 && calm < 4; i++) { await document.fonts.ready; calm = [...document.fonts].some(f => f.status === 'loading') ? 0 : calm + 1; await new Promise(r => setTimeout(r, 50)); } });
const picture = page => page.screenshot({ fullPage: true, animations: 'disabled', caret: 'hide', timeout: 15000 });
async function lane() {
  for (let p; (p = pages.shift());) {
    const c = await browser.newContext({ viewport: screen, colorScheme: dark ? 'dark' : 'light', reducedMotion: 'reduce', serviceWorkers: 'block' });
    try {
      await c.route(u => u.hostname !== 'localhost', r => r.abort());
      await c.addInitScript(dark => {
        let s = 7; Math.random = () => (s = s * 16807 % 2147483647) / 2147483647;
        try { localStorage.setItem('tvh_w', '{"k":"test"}'); if (dark) localStorage.setItem('wt.theme', 'dark'); } catch (e) {}
      }, dark);
      const page = await c.newPage(); await page.clock.setFixedTime(new Date('2026-12-24T09:00:00Z'));
      const url = `http://localhost:${port}/${p.replace(/index\.html$/, '')}`; await page.goto(url, { waitUntil: 'load' });
      // نوافذ «الجديد» و«تنبيه الواجب» تظهر مرة واحدة: تُغلق كما يغلقها الطالب، ثم تُفتح الصفحة من جديد
      await page.waitForTimeout(700); await page.evaluate(() => { document.querySelectorAll('dialog[open]').forEach(d => { const b = d.querySelector('button'); if (b) b.click(); if (d.open) d.close(); }); }); await page.reload({ waitUntil: 'load' });
      await page.evaluate(async () => {
        document.querySelectorAll('img[loading=lazy]').forEach(i => { i.loading = 'eager'; }); document.querySelectorAll('video,audio').forEach(v => { v.preload = 'none'; });
        await Promise.all([...document.images].map(i => Promise.race([i.decode().catch(() => {}), new Promise(r => setTimeout(r, 4000))])));
      });
      await page.waitForLoadState('networkidle', { timeout: 6000 }).catch(() => {}); await fonts(page);
      if (/(tasks|hadith)\.html$/.test(p)) await page.waitForTimeout(1500);        // تُكمل محتواها بعد التحميل
      let a = await picture(page);                                                // الأولى تُظهر أسفل الصفحة، فتُطلب بقية الخطوط
      for (let i = 0; i < 5; i++) { await fonts(page); const z = await picture(page); if (z.equals(a)) break; a = z; }
      fs.writeFileSync(path.join(out, mode, p.replaceAll('/', '__') + '.png'), a);
    } catch (e) { errors.push(`${mode} ${p}: ${e.message.split('\n')[0]}`); }
    await c.close();
  }
}
await Promise.all([lane(), lane()]); await browser.close(); server.close();
for (const e of errors) console.error('  ✗', e);
process.exit(errors.length ? 1 : 0);
